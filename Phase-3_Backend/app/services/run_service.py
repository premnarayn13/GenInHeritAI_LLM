"""Run orchestration lifecycle: understand, clarify, plan, execute DAG, visualise, compose, stream & export."""

from __future__ import annotations

import asyncio
import json
import time
from typing import Any, Literal, cast

from pydantic import JsonValue
from sqlalchemy import select

from app.clients.models import AnonymousPayload
from app.clients.protocols import NarratorClient
from app.core.errors import AppError, ConflictError, ErrorCode, ScopeError, ValidationError
from app.core.logging import get_logger
from app.core.metrics import PLAN_SIZE, RUN_DURATION_SECONDS, RUNS_TOTAL
from app.core.security import AccessLevel, AccessScope, Principal, authorize, sanitize_user_text
from app.fhir.mappers import DECISION_SUPPORT_DISCLAIMER, export_format_bytes
from app.intelligence.detectors import extract_planner_flags, run_all_detectors
from app.intelligence.graph import build_property_graph
from app.orchestrator.contracts import EventType, Role
from app.orchestrator.domain import Intent
from app.orchestrator.entities import (
    SessionEntityState,
    extract_entities,
    resolve_followup,
    update_salience,
)
from app.orchestrator.executor import Blackboard, Executor, RunContext
from app.orchestrator.narration import (
    apply_role_policy_filter,
    attach_citations,
    generate_verified_narrative,
)
from app.services.container import AppContainer
from app.store.models import ConversationRow, FamilyAccessRow, FamilyRow, MessageRow, RunRow
from app.store.repositories import (
    AuditRepository,
    ConversationRepository,
    LedgerRepository,
    RunRepository,
)
from app.viz.selector import VisualSelectionDataShapes, select_visuals

_logger = get_logger("run_service")

_ALLOWED_OPTIONS = frozenset({"deep_mode", "want_export", "want_visual", "format"})


def _ledger_repo(container: AppContainer, session: Any) -> LedgerRepository:
    return LedgerRepository(
        session,
        container.clock,
        container.ids,
        container.settings.master_key_bytes(),
        container.settings.master_data_key_id,
    )


async def _emit(
    container: AppContainer,
    scope: AccessScope,
    run_id: str,
    event_type: EventType | str,
    data: dict[str, Any],
) -> int:
    """Persist-then-publish event into DB and notify SSE listeners (Part 6.5)."""
    etype = event_type.value if isinstance(event_type, EventType) else str(event_type)
    async with container.event_lock_for(run_id), container.db.session() as session:
        row = await RunRepository(session, container.clock, container.ids).append_event(
            scope,
            run_id=run_id,
            event_type=etype,
            data=data,
        )
        await session.commit()
        seq = row.seq
    await container.notify(run_id)
    return seq


class _ServiceEventSink:
    """Bridges kernel Executor EventSink into persisted DB + Condition notifications."""

    def __init__(self, container: AppContainer, scope: AccessScope, run_id: str) -> None:
        self._container = container
        self._scope = scope
        self._run_id = run_id

    async def emit(self, type: EventType, data: dict[str, JsonValue]) -> None:
        etype = type.value
        clean_data: dict[str, Any] = dict(data)
        # Redact inputs/outputs from step events (Part 14.4)
        for forbidden_k in ("inputs", "outputs"):
            clean_data.pop(forbidden_k, None)
        async with self._container.event_lock_for(self._run_id), self._container.db.session() as session:
            repo = RunRepository(session, self._container.clock, self._container.ids)
            await repo.append_event(self._scope, run_id=self._run_id, event_type=etype, data=clean_data)
            if etype in ("step.completed", "step.failed", "step.skipped"):
                raw_dur = clean_data.get("duration_ms", 0)
                dur_ms = int(raw_dur) if isinstance(raw_dur, (int, float)) else 0
                await repo.record_step(
                    self._scope,
                    run_id=self._run_id,
                    node_id=str(clean_data.get("node_id", clean_data.get("function_id", ""))),
                    function_id=str(clean_data.get("function_id", "")),
                    status=etype.split(".", 1)[1],
                    duration_ms=dur_ms,
                    cached=bool(clean_data.get("cached", False)),
                    error_code=str(clean_data["error_code"]) if clean_data.get("error_code") else None,
                )
            await session.commit()
        await self._container.notify(self._run_id)


class _NarratorClientBridge:
    """Adapts `NarratorClient` (`AnonymousPayload, role`) to `NarratorClientLookup`."""

    def __init__(self, inner: NarratorClient, role: str) -> None:
        self._inner = inner
        self._role = role

    async def narrate(self, payload: Any) -> str:
        anon = AnonymousPayload(
            intent=str(getattr(payload, "intent", "T01")),
            role=self._role,
            headline_hint=str(getattr(payload, "headline", "")),
            claims=tuple(
                c.model_dump() if hasattr(c, "model_dump") else dict(c) for c in getattr(payload, "slot_claims", ())
            ),
            hypotheses=tuple(dict(h) for h in getattr(payload, "hypotheses", ())),
            unknowns=tuple({"resolution": r} for r in getattr(payload, "unknown_resolutions", ())),
            caveats=(),
            numbers=tuple(str(x) for x in getattr(payload, "allowed_numbers", ())),
        )
        return await self._inner.narrate(anon, self._role)


async def create_and_start_run(
    container: AppContainer,
    principal: Principal,
    conversation_id: str,
    *,
    question: str,
    idempotency_key: str,
    options: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Validate, enforce admission/idempotency/scope, persist queued run, and spawn background task."""
    if not container.accepting_runs:
        raise AppError(ErrorCode.E_INTERRUPTED, "Server shutting down; not accepting new runs")

    opts = dict(options or {})
    unknown_opts = set(opts) - _ALLOWED_OPTIONS
    if unknown_opts:
        raise ValidationError(f"Unsupported run option keys: {sorted(unknown_opts)}")

    clean_q = sanitize_user_text(question, max_length=2000)

    if container.queued_count >= container.settings.run_queue_size:
        raise AppError(ErrorCode.E_RATE, "Run queue is full", retry_after=5)
    if container.active_user_runs.get(principal.user_id, 0) >= container.settings.max_runs_per_user:
        raise AppError(ErrorCode.E_RATE, "Per-user active run limit reached", retry_after=5)

    async with container.db.session() as session:
        c_res = await session.execute(select(ConversationRow).where(ConversationRow.id == conversation_id))
        crow = c_res.scalar_one_or_none()
        if crow is None:
            raise ScopeError("Conversation not found")
        fam_res = await session.execute(select(FamilyRow).where(FamilyRow.id == crow.family_id))
        fam = fam_res.scalar_one()
        acc_res = await session.execute(
            select(FamilyAccessRow).where(
                FamilyAccessRow.family_id == fam.id,
                FamilyAccessRow.user_id == principal.user_id,
            )
        )
        acc = acc_res.scalar_one_or_none()
        released_view = True if principal.role == "ADMIN" else bool(acc and acc.released_view)

        scope = authorize(
            principal,
            family_id=crow.family_id,
            required_level=AccessLevel.READ,
            is_synthetic_family=fam.is_synthetic,
        )
        conv_repo = ConversationRepository(session, container.clock, container.ids)
        await conv_repo.get_conversation(scope, conversation_id=conversation_id)

        run_repo = RunRepository(session, container.clock, container.ids)
        run, replayed = await run_repo.create_run(
            scope,
            conversation_id=conversation_id,
            ledger_version=fam.current_version,
            idempotency_key=idempotency_key,
            request_payload={"conversation_id": conversation_id, "question": clean_q, "options": opts},
        )
        if replayed:
            await session.commit()
            return {
                "run_id": run.id,
                "status": run.status,
                "status_url": f"/v1/runs/{run.id}",
                "events_url": f"/v1/runs/{run.id}/events",
                "replayed": True,
            }

        dek = await _ledger_repo(container, session).get_dek(scope)
        await conv_repo.append_message(
            scope,
            conversation_id=conversation_id,
            author="user",
            plaintext=clean_q,
            dek=dek,
            entities={},
            run_id=run.id,
        )
        await AuditRepository(session, container.clock).append(
            {
                "actor_id": principal.user_id,
                "actor_role": principal.role,
                "family_id": fam.id,
                "action": "run.created",
                "target_id": run.id,
                "ledger_version": fam.current_version,
                "outcome": "queued",
            }
        )
        await session.commit()

    container.queued_count += 1
    container.active_user_runs[principal.user_id] = container.active_user_runs.get(principal.user_id, 0) + 1
    task = asyncio.create_task(
        _run_background_worker(
            container,
            scope,
            principal,
            run.id,
            conversation_id,
            clean_q,
            opts,
            fam.is_synthetic,
            released_view,
        ),
        name=f"run-{run.id}",
    )
    container.active_run_tasks[run.id] = task
    return {
        "run_id": run.id,
        "status": "queued",
        "status_url": f"/v1/runs/{run.id}",
        "events_url": f"/v1/runs/{run.id}/events",
        "replayed": False,
    }


async def _run_background_worker(
    container: AppContainer,
    scope: AccessScope,
    principal: Principal,
    run_id: str,
    conversation_id: str,
    question: str,
    options: dict[str, Any],
    is_synthetic: bool,
    released_view: bool,
) -> None:
    try:
        async with container.run_semaphore:
            container.queued_count = max(0, container.queued_count - 1)
            await _execute_run_lifecycle(
                container,
                scope,
                principal,
                run_id,
                conversation_id,
                question,
                options,
                is_synthetic,
                released_view,
            )
    finally:
        cur = container.active_user_runs.get(principal.user_id, 1) - 1
        if cur <= 0:
            container.active_user_runs.pop(principal.user_id, None)
        else:
            container.active_user_runs[principal.user_id] = cur
        container.active_run_tasks.pop(run_id, None)


def _assemble_core_answer(
    *,
    run_id: str,
    intent: str,
    role: str,
    plan_hash: str,
    ledger_version: int,
    question: str,
    lv: dict[str, Any],
    bb_state: dict[str, Any],
    visuals: list[dict[str, Any]],
    insights: list[dict[str, Any]],
    degraded_reasons: list[str],
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Build unfiltered CoreAnswer + claim provenance rows from Blackboard execution results."""
    hyps = list((bb_state.get("lattice") or {}).get("hypotheses") or [])
    verified: list[dict[str, Any]] = []
    claims: list[dict[str, Any]] = []
    db_claims: list[dict[str, Any]] = []
    unknowns: list[dict[str, Any]] = []
    inferred: list[dict[str, Any]] = []

    for idx, vr in enumerate(lv.get("variant_records", [])[:10]):
        st = str(vr.get("epistemic_state", "STRICT_UNKNOWN"))
        iid = str(vr.get("individual_id", ""))
        gene = str(vr.get("gene_symbol", ""))
        ev_id = str(vr.get("evidence_id") or "")
        if st in ("VERIFIED_PRESENT", "VERIFIED_ABSENT"):
            cid = f"claim_{len(claims) + 1}_{run_id.replace('-', '_')}"
            stmt = f"{iid} carries {gene} with verified state {st}"
            verified.append({"id": f"v_{idx}", "individual_id": iid, "gene": gene, "epistemic_state": st})
            claims.append(
                {
                    "claim_id": cid,
                    "individual_id": iid,
                    "gene": gene,
                    "status": st,
                    "statement": stmt,
                    "values": [float(h.get("posterior", 0.0)) for h in hyps[:1] if isinstance(h, dict)],
                    "evidence_ids": [ev_id] if ev_id else [],
                }
            )
            db_claims.append(
                {
                    "id": cid,
                    "kind": "verified",
                    "text": stmt,
                    "confidence": {"value": 1.0, "basis": "T1_verified"},
                    "evidence_links": (
                        [{"ref_type": "evidence", "ref_id": ev_id, "ledger_version": ledger_version}] if ev_id else []
                    ),
                }
            )
        else:
            unknowns.append({"id": f"u_{idx}", "individual_id": iid, "gene": gene, "resolution": "targeted testing"})

    for u in bb_state.get("untested_individuals", []) or []:
        if isinstance(u, dict):
            unknowns.append(
                {
                    "id": f"untested_{u.get('individual_id', '')}",
                    "individual_id": str(u.get("individual_id", "")),
                    "resolution": "targeted genetic testing",
                }
            )

    for h in hyps:
        if isinstance(h, dict) and h.get("status") != "IMPOSSIBLE":
            inferred.append(
                {
                    "id": f"hyp_{h.get('id', '')}",
                    "label": str(h.get("id", "")),
                    "posterior": float(h.get("posterior", 0.0)),
                }
            )

    rec_tests = list((bb_state.get("recommended_test") or {}).get("recommendations") or [])
    top_h = str((bb_state.get("lattice") or {}).get("top_hypothesis") or "")
    headline = (
        f"{intent} decision support summary: leading mode {top_h}"
        if top_h
        else f"{intent} decision support summary for ledger v{ledger_version}"
    )

    counts_by_gene: dict[str, int] = {}
    for vr in lv.get("variant_records", []):
        g = str(vr.get("gene_symbol", "UNKNOWN")).upper()
        counts_by_gene[g] = counts_by_gene.get(g, 0) + 1

    core: dict[str, Any] = {
        "run_id": run_id,
        "status": "completed_degraded" if degraded_reasons else "completed",
        "intent": intent,
        "role": role,
        "plan_hash": plan_hash,
        "ledger_version": ledger_version,
        "headline": headline,
        "question_intent": intent,
        "claims": claims,
        "verified": verified,
        "inferred": inferred,
        "unknown": unknowns,
        "hypotheses": hyps,
        "recommended_tests": rec_tests,
        "visuals": visuals,
        "insights": insights,
        "caveats": list(degraded_reasons),
        "citations": sorted({ev for c in claims for ev in c.get("evidence_ids", [])}),
        "aggregate_counts": counts_by_gene,
        "disclaimer": DECISION_SUPPORT_DISCLAIMER,
    }
    return core, db_claims


async def _execute_run_lifecycle(
    container: AppContainer,
    scope: AccessScope,
    principal: Principal,
    run_id: str,
    conversation_id: str,
    question: str,
    options: dict[str, Any],
    is_synthetic: bool,
    released_view: bool,
    *,
    clarified_intent: str | None = None,
) -> None:
    t0 = time.monotonic()
    cancel_ev = container.cancel_flag_for(run_id)
    role_enum = Role.CLINICIAN if principal.role == "ADMIN" else Role(principal.role)

    try:
        async with container.db.session() as session:
            run_repo = RunRepository(session, container.clock, container.ids)
            await run_repo.update_run_state(scope, run_id=run_id, status="planning")
            await session.commit()
        await _emit(
            container,
            scope,
            run_id,
            EventType.RUN_STARTED,
            {"role": role_enum.value, "conversation_id": conversation_id},
        )
        await _emit(container, scope, run_id, EventType.PHASE_STARTED, {"phase": "admit"})

        if role_enum == Role.PATIENT_MEDIATED and not released_view:
            unrel_bundle: dict[str, Any] = {
                "run_id": run_id,
                "status": "completed",
                "intent": "T01",
                "role": role_enum.value,
                "plan_hash": "unreleased",
                "ledger_version": 0,
                "headline": "Care team release required",
                "narrative": "Your care team has not released this result yet.",
                "claims": [],
                "verified": [],
                "inferred": [],
                "unknown": [],
                "hypotheses": [],
                "recommended_tests": [],
                "visuals": [],
                "insights": [],
                "caveats": ["unreleased_view"],
                "citations": [],
                "disclaimer": DECISION_SUPPORT_DISCLAIMER,
            }
            async with container.event_lock_for(run_id), container.db.session() as session:
                dek = await _ledger_repo(container, session).get_dek(scope)
                rr = RunRepository(session, container.clock, container.ids)
                await rr.save_answer(scope, run_id=run_id, bundle=unrel_bundle, core=unrel_bundle, claims=[], dek=dek)
                await rr.update_run_state(
                    scope,
                    run_id=run_id,
                    status="completed",
                    intent="T01",
                    intent_confidence=1.0,
                    plan_hash="unreleased",
                )
                await rr.append_event(
                    scope, run_id=run_id, event_type=EventType.ANSWER_READY.value, data={"bundle": unrel_bundle}
                )
                await rr.append_event(
                    scope, run_id=run_id, event_type=EventType.RUN_COMPLETED.value, data={"status": "completed"}
                )
                await session.commit()
            await container.notify(run_id)
            return

        # Load family ledger, session entities & prior turn intent/slots
        async with container.db.session() as session:
            fam_repo = _ledger_repo(container, session)
            fam = await fam_repo.get_family(scope)
            lv: dict[str, Any] = (
                await fam_repo.get_ledger_view(scope)
                if fam.current_version > 0
                else {
                    "family_id": fam.id,
                    "version": 0,
                    "individuals": [],
                    "genomic_edges": [],
                    "evidence_items": [],
                    "variant_records": [],
                    "phenotype_observations": [],
                }
            )
            conv_repo = ConversationRepository(session, container.clock, container.ids)
            sess_rows = await conv_repo.load_session_entities(scope, conversation_id=conversation_id)
            prev_run_res = await session.execute(
                select(RunRow)
                .where(
                    RunRow.conversation_id == conversation_id,
                    RunRow.id != run_id,
                    RunRow.status.in_(("completed", "completed_degraded")),
                )
                .order_by(RunRow.created_at.desc())
                .limit(1)
            )
            prev_run_row = prev_run_res.scalar_one_or_none()
            prev_intent = prev_run_row.intent if prev_run_row is not None else None
            prev_msg_res = await session.execute(
                select(MessageRow)
                .where(MessageRow.conversation_id == conversation_id, MessageRow.author == "assistant")
                .order_by(MessageRow.seq.desc())
                .limit(1)
            )
            prev_msg_row = prev_msg_res.scalar_one_or_none()
            prev_slots: dict[str, Any] | None = (
                json.loads(prev_msg_row.entities_json)
                if prev_msg_row is not None and prev_msg_row.entities_json
                else None
            )

        ledger_ver = int(lv.get("version", 0))
        inds: list[dict[str, Any]] = [x for x in lv.get("individuals", []) if isinstance(x, dict)]
        var_recs = list(lv.get("variant_records", []))
        phen_obs = list(lv.get("phenotype_observations", []))
        ind_sex = {str(i["id"]): str(i.get("sex", "UNKNOWN")) for i in inds if "id" in i}
        prior_salience = [
            SessionEntityState(
                slot_kind=r.slot_kind,
                entity_ref=r.entity_ref,
                last_turn_seq=r.last_turn_seq,
                salience=r.salience,
                sex=ind_sex.get(r.entity_ref, "UNKNOWN"),
            )
            for r in sess_rows
        ]
        current_turn = max((r.last_turn_seq for r in sess_rows), default=0) + 1

        # Phase: understand
        await _emit(container, scope, run_id, EventType.PHASE_STARTED, {"phase": "understand"})
        if clarified_intent is not None:
            intent_enum = Intent(clarified_intent)
            clf_conf = 1.0
            needs_clarif = False
        else:
            clf = container.classifier.classify(question)
            intent_enum = clf.primary_intent
            clf_conf = clf.confidence
            needs_clarif = clf.clarification_required

        extracted = extract_entities(question, lv)
        fu_slots, fu_resolutions, fu_clarify = resolve_followup(
            question,
            extracted,
            prior_salience,
            previous_intent=prev_intent,
            previous_slots=prev_slots,
            current_intent=intent_enum.value,
        )
        intent_override = fu_slots.get("intent_override")
        if (
            clarified_intent is None
            and isinstance(intent_override, str)
            and intent_override in {i.value for i in Intent}
        ):
            intent_enum = Intent(intent_override)
            clf_conf = max(clf_conf, 0.85)
            needs_clarif = False
        merged_individuals: list[str] = [str(x) for x in (fu_slots.get("individuals") or extracted.individuals)]
        merged_genes: list[str] = [str(x) for x in (fu_slots.get("genes") or extracted.genes)]
        merged_variants: list[str] = [str(x) for x in (fu_slots.get("variants") or extracted.variants)]
        merged_hpos: list[str] = [str(x) for x in (fu_slots.get("hpo_ids") or extracted.hpo_ids)]
        merged_entities: dict[str, Any] = {
            "individuals": merged_individuals,
            "genes": merged_genes,
            "variants": merged_variants,
            "phenotypes": merged_hpos,
            "resolutions": fu_resolutions,
        }
        await _emit(
            container,
            scope,
            run_id,
            EventType.ENTITIES_RESOLVED,
            {"entities": merged_entities, "resolutions": fu_resolutions},
        )

        # Save updated entity salience
        new_salience = update_salience(
            prior_salience,
            {
                "person": merged_individuals,
                "gene": merged_genes,
                "variant": merged_variants,
                "phenotype": merged_hpos,
            },
            turn_seq=current_turn,
            sex_by_person=ind_sex,
        )
        async with container.db.session() as session:
            await ConversationRepository(session, container.clock, container.ids).save_session_entities(
                scope,
                conversation_id=conversation_id,
                entities=[s.model_dump() for s in new_salience],
            )
            await session.commit()

        # Check ambiguous clarification gate (unless Out-of-Scope or already clarified)
        if clarified_intent is None and intent_enum != Intent.OUT_OF_SCOPE and (needs_clarif or fu_clarify):
            sent_clarif = False
            async with container.event_lock_for(run_id), container.db.session() as session:
                rr = RunRepository(session, container.clock, container.ids)
                cur_run = await rr.get_run(scope, run_id=run_id)
                if cur_run.clarification_count < 2:
                    await rr.update_run_state(
                        scope,
                        run_id=run_id,
                        status="awaiting_clarification",
                        intent=intent_enum.value,
                        intent_confidence=clf_conf,
                    )
                    await rr.append_event(
                        scope,
                        run_id=run_id,
                        event_type=EventType.CLARIFICATION_REQUESTED.value,
                        data={
                            "prompt": "Please clarify which analysis or individual you meant:",
                            "options": [
                                {"id": "T01", "label": "Recall family facts"},
                                {"id": "T03", "label": "Deduce inheritance pattern"},
                                {"id": "T05", "label": "Estimate recurrence risk"},
                            ],
                        },
                    )
                    await session.commit()
                    sent_clarif = True
            if sent_clarif:
                await container.notify(run_id)
                return

        # Handle OUT_OF_SCOPE cleanly without specialist functions
        if intent_enum == Intent.OUT_OF_SCOPE:
            oos_bundle: dict[str, Any] = {
                "run_id": run_id,
                "status": "completed",
                "intent": Intent.OUT_OF_SCOPE.value,
                "role": role_enum.value,
                "plan_hash": "out_of_scope",
                "ledger_version": ledger_ver,
                "headline": "Request outside decision-support scope",
                "narrative": (
                    "This assistant provides genetic inheritance decision support "
                    "and cannot provide clinical diagnosis or medication dosing."
                ),
                "claims": [],
                "verified": [],
                "inferred": [],
                "unknown": [],
                "hypotheses": [],
                "recommended_tests": [],
                "visuals": [],
                "insights": [],
                "caveats": ["out_of_scope"],
                "citations": [],
                "disclaimer": DECISION_SUPPORT_DISCLAIMER,
            }
            async with container.event_lock_for(run_id), container.db.session() as session:
                dek = await _ledger_repo(container, session).get_dek(scope)
                rr = RunRepository(session, container.clock, container.ids)
                await rr.save_answer(scope, run_id=run_id, bundle=oos_bundle, core=oos_bundle, claims=[], dek=dek)
                await rr.update_run_state(
                    scope,
                    run_id=run_id,
                    status="completed",
                    intent=Intent.OUT_OF_SCOPE.value,
                    intent_confidence=clf_conf,
                    plan_hash="out_of_scope",
                )
                await rr.append_event(
                    scope, run_id=run_id, event_type=EventType.ANSWER_READY.value, data={"bundle": oos_bundle}
                )
                await rr.append_event(
                    scope, run_id=run_id, event_type=EventType.RUN_COMPLETED.value, data={"status": "completed"}
                )
                await session.commit()
            await container.notify(run_id)
            return

        # Compute intelligence graph flags & insights for planner
        pg = build_property_graph(lv, knowledge=container.knowledge)
        detected_insights = run_all_detectors(pg, knowledge=container.knowledge)
        pflags = extract_planner_flags(detected_insights, lv)
        family_state: dict[str, Any] = {**pflags, "mvc_failed": not inds}

        # Phase: plan
        await _emit(container, scope, run_id, EventType.PHASE_STARTED, {"phase": "plan"})
        sel_res = container.selector.select(
            role=role_enum,
            intent=intent_enum,
            entities=merged_entities,
            family_state=family_state,
            user_flags={
                "deep_mode": bool(options.get("deep_mode", False)),
                "want_export": bool(options.get("want_export", False)),
                "want_chart": bool(options.get("want_visual", False)),
            },
            question=question,
        )
        if sel_res.plan is None:
            raise AppError(ErrorCode.E_CONTRACT, "Plan selector failed to construct an execution plan")
        plan = sel_res.plan
        PLAN_SIZE.observe(len(sel_res.selected_ids))

        async with container.db.session() as session:
            await RunRepository(session, container.clock, container.ids).update_run_state(
                scope,
                run_id=run_id,
                status="running",
                intent=intent_enum.value,
                intent_confidence=clf_conf,
                plan_hash=plan.plan_hash,
                plan_json=plan.model_dump_json(),
            )
            await session.commit()

        await _emit(
            container,
            scope,
            run_id,
            EventType.PLAN_CREATED,
            {
                "plan_hash": plan.plan_hash,
                "selected": list(sel_res.selected_ids),
                "reasons": dict(sel_res.reasons),
                "groups": [list(g) for g in plan.groups],
            },
        )

        # Phase: execute & verify
        await _emit(container, scope, run_id, EventType.PHASE_STARTED, {"phase": "execute"})
        budget = (
            container.settings.deep_run_budget_seconds
            if options.get("deep_mode")
            else container.settings.run_budget_seconds
        )
        initial_bb: dict[str, JsonValue] = {
            "principal": {
                "user_id": principal.user_id,
                "role": role_enum.value,
                "family_scopes": list(principal.family_scopes),
            },
            "question": question,
            "intent": {"label": intent_enum.value, "confidence": clf_conf},
            "entities": cast(JsonValue, merged_entities),
            "family_context": {
                "family_id": fam.id,
                "ledger_version": ledger_ver,
                "is_synthetic": is_synthetic,
                "released_view": released_view,
            },
            "ledger_view": cast(JsonValue, lv),
            "insight_flags": cast(JsonValue, pflags),
            "role_policy": {"role": role_enum.value},
            "session_context": {"conversation_id": conversation_id},
        }
        bb = Blackboard(initial=initial_bb)
        ctx = RunContext(
            run_id=run_id,
            role=role_enum,
            ledger_version=str(ledger_ver),
            services=container.client_services_map(),
        )
        sink = _ServiceEventSink(container, scope, run_id)
        outcome = await Executor(container.registry, cache=container.cache).run(
            plan, ctx, bb, sink, cancel_event=cancel_ev, budget_seconds=float(budget)
        )

        if outcome.status == "cancelled":
            async with container.event_lock_for(run_id), container.db.session() as session:
                rr = RunRepository(session, container.clock, container.ids)
                await rr.update_run_state(scope, run_id=run_id, status="cancelled")
                await rr.append_event(
                    scope, run_id=run_id, event_type=EventType.RUN_CANCELLED.value, data={"status": "cancelled"}
                )
                await session.commit()
            await container.notify(run_id)
            RUNS_TOTAL.labels(intent=intent_enum.value, role=role_enum.value, status="cancelled").inc()
            return

        if outcome.status == "failed":
            err_code = outcome.error_code or ErrorCode.E_INTERNAL.value
            async with container.event_lock_for(run_id), container.db.session() as session:
                rr = RunRepository(session, container.clock, container.ids)
                await rr.update_run_state(scope, run_id=run_id, status="failed", error_code=err_code)
                await rr.append_event(
                    scope, run_id=run_id, event_type=EventType.RUN_FAILED.value, data={"error_code": err_code}
                )
                await session.commit()
            await container.notify(run_id)
            RUNS_TOTAL.labels(intent=intent_enum.value, role=role_enum.value, status="failed").inc()
            return

        degraded = list(outcome.degraded)
        bb_keys = bb.keys()
        bb_state: dict[str, Any] = {
            k: bb.get(k)
            for k in (
                "lattice",
                "posteriors",
                "untested_individuals",
                "recommended_test",
                "recurrence",
                "km_curve",
                "kinship_matrix",
            )
            if k in bb_keys
        }

        # Phase: visualise
        await _emit(container, scope, run_id, EventType.PHASE_STARTED, {"phase": "visualise"})
        lattice_raw = bb_state.get("lattice")
        lattice_dict = lattice_raw if isinstance(lattice_raw, dict) else {}
        hyps = list(lattice_dict.get("hypotheses") or [])
        shapes = VisualSelectionDataShapes(
            individual_count=len(inds),
            non_impossible_hypotheses=sum(1 for h in hyps if isinstance(h, dict) and h.get("status") != "IMPOSSIBLE"),
            has_age_penetrance=bool(bb_state.get("km_curve")),
            variant_or_phenotype_count=len(var_recs) + len(phen_obs),
            kinship_requested=bool(bb_state.get("kinship_matrix")),
        )
        vis_plan = select_visuals(
            intent=intent_enum.value,
            role=role_enum.value,
            data_shapes=shapes,
            entities=merged_entities,
            preferences={"want_visual": bool(options.get("want_visual", False))},
            payload={"ledger": lv, "hypotheses": hyps},
        )
        vis_dicts = [v.model_dump(mode="json", by_alias=True) for v in vis_plan.visuals]
        for v in vis_dicts:
            await _emit(container, scope, run_id, EventType.VISUAL_READY, {"visual": v})

        # Phase: compose (core -> F099 -> F102 -> F100/F101 -> F103 -> DB)
        await _emit(container, scope, run_id, EventType.PHASE_STARTED, {"phase": "compose"})
        insights_out = [
            {"type": ins.type, "title": ins.title, "strength": ins.strength, "status": ins.status}
            for ins in detected_insights
            if ins.status == "active"
        ]
        core, db_claims = _assemble_core_answer(
            run_id=run_id,
            intent=intent_enum.value,
            role=role_enum.value,
            plan_hash=plan.plan_hash,
            ledger_version=ledger_ver,
            question=question,
            lv=lv,
            bb_state=bb_state,
            visuals=vis_dicts,
            insights=insights_out if role_enum not in (Role.RESEARCHER, Role.PATIENT_MEDIATED) else [],
            degraded_reasons=degraded,
        )
        filtered = apply_role_policy_filter(core, role_enum.value)
        cited = attach_citations(filtered)
        narrative_text, _ = await generate_verified_narrative(
            cited,
            narrator_client=_NarratorClientBridge(container.narrator, role_enum.value),
            enable_external_narrator=(container.settings.narrator_enabled and is_synthetic),
        )
        cited["narrative"] = narrative_text
        await _emit(container, scope, run_id, EventType.NARRATIVE_DELTA, {"text": narrative_text})

        final_status = "completed_degraded" if degraded else "completed"
        cited["status"] = final_status
        async with container.event_lock_for(run_id), container.db.session() as session:
            dek = await _ledger_repo(container, session).get_dek(scope)
            rr = RunRepository(session, container.clock, container.ids)
            await rr.save_answer(scope, run_id=run_id, bundle=cited, core=core, claims=db_claims, dek=dek)
            await ConversationRepository(session, container.clock, container.ids).append_message(
                scope,
                conversation_id=conversation_id,
                author="assistant",
                plaintext=narrative_text,
                dek=dek,
                entities=merged_entities,
                run_id=run_id,
            )
            await rr.update_run_state(scope, run_id=run_id, status=final_status)
            await AuditRepository(session, container.clock).append(
                {
                    "actor_id": principal.user_id,
                    "actor_role": role_enum.value,
                    "family_id": fam.id,
                    "action": "run.completed",
                    "target_id": run_id,
                    "plan_hash": plan.plan_hash,
                    "ledger_version": ledger_ver,
                    "outcome": final_status,
                }
            )
            await rr.append_event(scope, run_id=run_id, event_type=EventType.ANSWER_READY.value, data={"bundle": cited})
            await rr.append_event(
                scope, run_id=run_id, event_type=EventType.RUN_COMPLETED.value, data={"status": final_status}
            )
            await session.commit()

        await container.notify(run_id)
        RUNS_TOTAL.labels(intent=intent_enum.value, role=role_enum.value, status=final_status).inc()
        RUN_DURATION_SECONDS.observe(time.monotonic() - t0)
    except Exception as exc:  # noqa: BLE001 — background run boundary must persist failed state & emit event
        _logger.error("run_execution_failed", run_id=run_id, error_type=type(exc).__name__)
        async with container.event_lock_for(run_id), container.db.session() as session:
            rr = RunRepository(session, container.clock, container.ids)
            await rr.update_run_state(scope, run_id=run_id, status="failed", error_code=ErrorCode.E_INTERNAL.value)
            await rr.append_event(
                scope,
                run_id=run_id,
                event_type=EventType.RUN_FAILED.value,
                data={"error_code": ErrorCode.E_INTERNAL.value},
            )
            await session.commit()
        await container.notify(run_id)


async def get_run_status(container: AppContainer, principal: Principal, run_id: str) -> dict[str, Any]:
    async with container.db.session() as session:
        res = await session.execute(select(RunRow).where(RunRow.id == run_id))
        r = res.scalar_one_or_none()
        if r is None:
            raise ScopeError("Run not found")
        fam_res = await session.execute(select(FamilyRow).where(FamilyRow.id == r.family_id))
        fam = fam_res.scalar_one()
        scope = authorize(
            principal, family_id=r.family_id, required_level=AccessLevel.READ, is_synthetic_family=fam.is_synthetic
        )
        row = await RunRepository(session, container.clock, container.ids).get_run(scope, run_id=run_id)
        return {
            "run_id": row.id,
            "conversation_id": row.conversation_id,
            "family_id": row.family_id,
            "role": row.role,
            "intent": row.intent,
            "intent_confidence": row.intent_confidence,
            "status": row.status,
            "plan_hash": row.plan_hash,
            "ledger_version": row.ledger_version,
            "error_code": row.error_code,
            "plan": json.loads(row.plan_json) if row.plan_json else None,
        }


async def get_run_answer(container: AppContainer, principal: Principal, run_id: str) -> dict[str, Any]:
    async with container.db.session() as session:
        res = await session.execute(select(RunRow).where(RunRow.id == run_id))
        r = res.scalar_one_or_none()
        if r is None:
            raise ScopeError("Run not found")
        fam_res = await session.execute(select(FamilyRow).where(FamilyRow.id == r.family_id))
        fam = fam_res.scalar_one()
        scope = authorize(
            principal, family_id=r.family_id, required_level=AccessLevel.READ, is_synthetic_family=fam.is_synthetic
        )
        dek = await _ledger_repo(container, session).get_dek(scope)
        return await RunRepository(session, container.clock, container.ids).get_answer(scope, run_id=run_id, dek=dek)


async def clarify_run(
    container: AppContainer,
    principal: Principal,
    run_id: str,
    *,
    choice: str,
) -> dict[str, Any]:
    async with container.db.session() as session:
        res = await session.execute(select(RunRow).where(RunRow.id == run_id))
        r = res.scalar_one_or_none()
        if r is None:
            raise ScopeError("Run not found")
        fam_res = await session.execute(select(FamilyRow).where(FamilyRow.id == r.family_id))
        fam = fam_res.scalar_one()
        acc_res = await session.execute(
            select(FamilyAccessRow).where(
                FamilyAccessRow.family_id == fam.id, FamilyAccessRow.user_id == principal.user_id
            )
        )
        acc = acc_res.scalar_one_or_none()
        released_view = True if principal.role == "ADMIN" else bool(acc and acc.released_view)
        scope = authorize(
            principal, family_id=r.family_id, required_level=AccessLevel.READ, is_synthetic_family=fam.is_synthetic
        )
        rr = RunRepository(session, container.clock, container.ids)
        row = await rr.get_run(scope, run_id=run_id)
        if row.status != "awaiting_clarification":
            raise ConflictError("Run is not awaiting clarification", code=ErrorCode.E_CONFLICT)
        await rr.update_run_state(
            scope,
            run_id=run_id,
            status="planning",
            clarification_count=row.clarification_count + 1,
        )
        await session.commit()
        conv_id = row.conversation_id
        fam_synth = fam.is_synthetic

    clarified_intent = choice if choice in {i.value for i in Intent} else Intent.T01.value
    task = asyncio.create_task(
        _execute_run_lifecycle(
            container,
            scope,
            principal,
            run_id,
            conv_id,
            choice,
            {},
            fam_synth,
            released_view,
            clarified_intent=clarified_intent,
        )
    )
    container.active_run_tasks[run_id] = task
    return {"run_id": run_id, "status": "planning"}


async def cancel_run(container: AppContainer, principal: Principal, run_id: str) -> dict[str, Any]:
    async with container.db.session() as session:
        res = await session.execute(select(RunRow).where(RunRow.id == run_id))
        r = res.scalar_one_or_none()
        if r is None:
            raise ScopeError("Run not found")
        fam_res = await session.execute(select(FamilyRow).where(FamilyRow.id == r.family_id))
        fam = fam_res.scalar_one()
        scope = authorize(
            principal, family_id=r.family_id, required_level=AccessLevel.READ, is_synthetic_family=fam.is_synthetic
        )
        row = await RunRepository(session, container.clock, container.ids).get_run(scope, run_id=run_id)
        container.cancel_flag_for(run_id).set()
        if row.status in ("queued", "awaiting_clarification"):
            async with container.event_lock_for(run_id), container.db.session() as c_sess:
                c_rr = RunRepository(c_sess, container.clock, container.ids)
                await c_rr.update_run_state(scope, run_id=run_id, status="cancelled")
                await c_rr.append_event(
                    scope, run_id=run_id, event_type=EventType.RUN_CANCELLED.value, data={"status": "cancelled"}
                )
                await c_sess.commit()
            await container.notify(run_id)
            return {"run_id": run_id, "status": "cancelled"}
    return {"run_id": run_id, "status": "cancelling"}


async def export_run(
    container: AppContainer,
    principal: Principal,
    run_id: str,
    *,
    fmt: str,
) -> tuple[bytes, str]:
    if fmt not in ("json", "csv", "fhir"):
        raise ValidationError("Export format must be json, csv, or fhir")
    async with container.db.session() as session:
        res = await session.execute(select(RunRow).where(RunRow.id == run_id))
        r = res.scalar_one_or_none()
        if r is None:
            raise ScopeError("Run not found")
        fam_res = await session.execute(select(FamilyRow).where(FamilyRow.id == r.family_id))
        fam = fam_res.scalar_one()
        scope = authorize(
            principal, family_id=r.family_id, required_level=AccessLevel.READ, is_synthetic_family=fam.is_synthetic
        )
        led = _ledger_repo(container, session)
        dek = await led.get_dek(scope)
        bundle = await RunRepository(session, container.clock, container.ids).get_answer(scope, run_id=run_id, dek=dek)
        snap = await led.get_ledger_view(scope, version=r.ledger_version) if principal.role != "RESEARCHER" else None
        await AuditRepository(session, container.clock).append(
            {
                "actor_id": principal.user_id,
                "actor_role": principal.role,
                "family_id": r.family_id,
                "action": "run.exported",
                "target_id": run_id,
                "ledger_version": r.ledger_version,
                "outcome": fmt,
            }
        )
        await session.commit()
    fmt_lit = cast(Literal["json", "csv", "fhir"], fmt)
    return export_format_bytes(bundle, fmt=fmt_lit, ledger_snapshot=snap, role=cast(Any, principal.role))


async def get_claim_provenance(container: AppContainer, principal: Principal, claim_id: str) -> dict[str, Any]:
    from app.store.models import ClaimRow

    async with container.db.session() as session:
        c_res = await session.execute(select(ClaimRow).where(ClaimRow.id == claim_id))
        crow = c_res.scalar_one_or_none()
        if crow is None:
            raise ScopeError("Claim not found")
        fam_res = await session.execute(select(FamilyRow).where(FamilyRow.id == crow.family_id))
        fam = fam_res.scalar_one()
        scope = authorize(
            principal, family_id=crow.family_id, required_level=AccessLevel.READ, is_synthetic_family=fam.is_synthetic
        )
        dek = await _ledger_repo(container, session).get_dek(scope)
        return await RunRepository(session, container.clock, container.ids).get_claim_provenance(
            scope, claim_id=claim_id, dek=dek
        )
