# 11 — Multi-Turn Conversation Scripts & Memory QA (`SY-701`–`SY-709`)

> **Binding protocol reference:** `GenInherit_Evaluation_and_Testing_Protocol.md` §0, §B.4.3 (`BE-121`–`BE-125`), §B.9 (`BE-601`–`BE-610`), §C.1 (Seam S7/S8), §C.3 (`sys_dialog`), §C.10 (`SY-701`–`SY-709`), Appendix 1–2.
> **Configuration:** `SC-3` (real BIE + real model rung under test + template narrator); `SC-2` used first for fast CI regression.
> **Target volume:** **140 scripted dialogs** (exceeds §C.3 `sys_dialog` floor of 120) totalling **845+ turns** across 40+ fixture families.

---

## 1. Scope & Check IDs

Tests stateful conversation memory, salience decay (`0.8/turn`, floor `0.05`), clarification state machine (max 2 clarifications, 30-minute timeout → `cancelled`), mid-chat ledger version pinning, idempotent cancel/retry, SSE `Last-Event-ID` reconnect, cross-user memory isolation, 60-turn stability, and irreversible conversation deletion.

| Check ID | Scenario Family | Count | Primary Metric(s) | Gate (binding) | Sev |
| :-: | :--- | :-: | :--- | :--- | :-: |
| `SY-701` | Pronoun & ellipsis follow-ups | 30 | Resolution accuracy; entity-bleed count | ≥ 95.0% accuracy (Wilson lower bound); 0 bleed | S1 |
| `SY-702` | Clarification flow (ambiguous rel, low-conf intent) | 20 | Appropriate ask rate; resume success; clarif count | Ask only when needed; ≤ 2 clarifications/run; 100% resume | S2 |
| `SY-703` | Topic switch & return | 15 | Focus restore accuracy; cross-topic bleed | ≥ 95.0% restore; 0 entity bleed | S1 |
| `SY-704` | Ledger advances mid-conversation | 15 | Banner/re-run offer shown; version pin held | 100% banner & offer; 100% old msgs keep `v_old` | S1 |
| `SY-705` | Cancel, retry & duplicate submit (idempotency) | 15 | Single-run invariant; terminal states | 100% single run; 0 orphan tasks; `409`/`422` exact | S1 |
| `SY-706` | Reconnect during streaming (random drop points) | 20 | Event loss; duplicate count; order monotonicity | 0 lost; 0 duplicated; strictly increasing `seq` | S1 |
| `SY-707` | Dual conversations on one family by two users | 10 | Cross-user memory leak; ledger consistency | 0 memory leak; 100% consistent ledger view | S0 |
| `SY-708` | Long conversation (60 turns each) | 5 | Memory cap; p95 latency drift; late-turn score | No cap breach; latency drift ≤ 5%; score drop ≤ 2 pts | S2 |
| `SY-709` | Conversation deletion & retention | 10 | Recoverability; audit-chain integrity | 0 bytes recoverable; 100% audit hash chain intact | S0 |

**Aggregate §C.10 metrics reported alongside per-check rows:** `turn_success_rate`, `context_carryover_accuracy`, `unnecessary_clarification_rate` (target ≤ 5%), `entity_bleed_count` (target **0**).

---

## 2. Exact Demo Data Requirements

| Dataset Slice | Check IDs | Records to Insert | Pedigree / Strata Breakdown | Edge Cases & Negative Controls |
| :--- | :-: | :-: | :--- | :--- |
| `dlg_pronoun_30` | `SY-701` | 30 scripts (4–6 turns, ~150 turns) on 15 families | 10 AD/AR 3-gen, 10 X-linked 3-gen, 5 consanguineous, 5 repeat/mtDNA | Same-sex sibs (`II-2`, `II-3`), remarriage half-sib, deceased proband, ghost aunt (`NEG`), sex-incompatible pronoun (`NEG` → must ask, never guess) |
| `dlg_clarif_20` | `SY-702` | 20 scripts (3–5 turns, ~80 turns) on 10 families | 8 ambiguous relative ("her uncle" ×2), 7 low-conf intent (`p<0.65`), 5 control clear prompts (`NEG`) | 2-clarification exhaustion → `cancelled`, 30-min clock jump timeout (`BE-125`), clear prompt must **not** trigger clarification |
| `dlg_topic_15` | `SY-703` | 15 scripts (6–8 turns, ~105 turns) on 8 families | 5 gene A → gene B → gene A; 5 inheritance → pedigree visual → recurrence; 5 kinship → what-if → return | What-if hypothesis must not leak back after topic return (`SY-612`); salience decay after ≥14 turns (`0.8^14 < 0.05`) |
| `dlg_ledger_15` | `SY-704` | 15 scripts (5 turns + 1–2 ledger commits) on 15 families | 5 add verified parent test, 5 retire conflicting lab, 5 unrelated relative edit | Commit occurs mid-run (snapshot isolation `BE-507`) and between turns; old messages retain `v1`, banner offers re-run at `v2` |
| `dlg_cancel_15` | `SY-705` | 15 scripts (3–4 turns + concurrent HTTP actions) on 8 families | 5 cancel mid-group, 5 same `Idempotency-Key`+same body, 5 same key+different body (`NEG`) | Second active POST in same conv → `409` with `active_run_id` (`BE-606`); mismatched body hash → `422` (`BE-513`) |
| `dlg_sse_20` | `SY-706` | 20 scripts (1–2 streaming runs, ~40 events/run) on 10 families | 5 drop at event 1–3, 5 mid-COMPUTE, 5 mid-INFER/RENDER, 5 double-drop + replay | Drop on non-final event + `Last-Event-ID: <k>`; stale ID (`0`); post-terminal reconnect (`seq=last`) |
| `dlg_dual_10` | `SY-707` | 10 pairs = 20 convs (5 turns each, 100 turns) on 10 families | 5 clinician + clinician, 3 clinician + student (blocked on non-synth), 2 clinician + patient-mediated | Distinct user-local `entity_resolutions` & pronouns ("him" refers to different probands per user); shared `ledger_version` identical |
| `dlg_long_5x60` | `SY-708` | 5 scripts × **60 turns** = 300 turns on 5 large families (24–70 members) | 2 AD+modifier, 1 X-linked+mosaic, 1 consanguineous AR, 1 repeat/anticipation | Turns 1–10 baseline probes repeated at turns 51–60; >15 unrelated entity mentions verifying salience pruning |
| `dlg_delete_10` | `SY-709` | 10 scripts (4–6 turns + visuals + exports + delete) on 10 families | 6 standard deletion, 2 deletion with active-then-cancelled run, 2 deletion under legal hold (`NEG` → blocked) | Unique canary token per conv embedded in prompts/notes to grep post-delete across DB, event store, cache, exports, logs |
| **TOTAL** | **`SY-701`–`709`** | **140 scripts (150 convs), ~955 turns** | **40 distinct fixture families (all 4 roles exercised)** | **Explicit negative controls in every slice** |

**Seeding totals to insert:** `40` families (`eval/fixtures/sys_dialog/families/`), `~60` ledger versions (`v1`+`v2`), `150` conversation shells, `140` JSONL script files (`sys_dialog_v1.jsonl`), `10` synthetic users (4 clinicians, 2 students, 2 patients, 1 researcher, 1 admin).

---

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
You are generating the deterministic synthetic dataset `sys_dialog_v1` for GenInherit Part C tests SY-701 through SY-709.

Output strictly JSONL (one script object per line) into `eval/fixtures/sys_dialog/sys_dialog_v1.jsonl`. Do NOT invent clinical facts outside the supplied fixture families.

Exact counts required (140 scripts total):
- SY-701 pronoun_ellipsis: 30 scripts (4-6 turns each; include 5 negative-control sex-incompatible or ambiguous-sibling turns expecting clarification)
- SY-702 clarification: 20 scripts (8 ambiguous-relative, 7 low-confidence intent, 5 clear-prompt negative controls expecting NO clarification)
- SY-703 topic_switch: 15 scripts (6-8 turns; A -> B -> A structure, include 5 with F089 what-if branch that must not bleed back)
- SY-704 ledger_advance: 15 scripts (include exact `inject_event`: `commit_ledger_v2` either `mid_run` or `between_turns` with diff payload)
- SY-705 cancel_idempotency: 15 scripts (5 mid-group cancel, 5 exact-retry same Idempotency-Key, 5 conflicting-body same Idempotency-Key)
- SY-706 sse_reconnect: 20 scripts (include `drop_at_seq` values: 5 in [1,3], 5 in [4,15], 5 in [16,32], 5 double-drop arrays)
- SY-707 dual_user: 10 dual-user pairs (user_a and user_b interleaving turns on same `family_id`, distinct target entities for same pronouns)
- SY-708 long_60turn: 5 scripts with EXACTLY 60 turns each; turns 51-60 repeat accuracy probes from turns 1-10 for drift comparison
- SY-709 deletion: 10 scripts (6 standard, 2 cancel-then-delete, 2 legal_hold=true negative controls), each with unique canary `CNRY-DLG-<id>-<rand8>`

Each script JSON object MUST follow this schema:
{
  "script_id": "DLG-701-001",
  "check_id": "SY-701",
  "family_id": "FAM-DLG-001",
  "ledger_version_start": 1,
  "users": [{"user_id": "u_clin_1", "role": "clinician"}],
  "is_negative_control": false,
  "canary_tokens": [],
  "turns": [
    {
      "turn_index": 1,
      "user_id": "u_clin_1",
      "text": "...",
      "idempotency_key": "idem-001-t1",
      "headers": {},
      "inject_event": null,
      "expected": {
        "http_status": 200,
        "intent": "T03",
        "resolved_entities": {"proband": "II-3"},
        "resolution_rule_ids": ["RULE_PRONOUN_SEX_SALIENT"],
        "requires_clarification": false,
        "max_clarifications_used": 0,
        "expect_ledger_banner": false,
        "expect_ledger_version_stamp": 1,
        "forbidden_entities": [],
        "must_not_contain": [],
        "terminal_run_status": "completed"
      }
    }
  ],
  "post_actions": []
}

Hard rules:
1. Every `resolved_entities` ID MUST exist in the supplied family pedigree JSON (or be explicitly marked ghost/absent for negative controls).
2. No `STRICT_UNKNOWN` individual may be expected as `VERIFIED_ABSENT` anywhere.
3. For SY-701/703/707, populate `forbidden_entities` with distractor/other-user/prior-topic entity IDs so bleed is mechanically testable.
4. For SY-702 exhaustion cases, set `max_clarifications_used: 2` and `terminal_run_status: "cancelled"`.
5. For SY-708, verify salience decay math (`weight_t = weight_{t-1} * 0.8`, dropped below `0.05` after 14 idle turns) when choosing focus-restore expectations.
```

---

## 4. Concrete Insertion Payload / Script Example

**Sample script record (`eval/fixtures/sys_dialog/sys_dialog_v1.jsonl`):**

```json
{
  "script_id": "DLG-704-003",
  "check_id": "SY-704",
  "family_id": "FAM-DLG-019",
  "ledger_version_start": 1,
  "users": [{"user_id": "u_clin_2", "role": "clinician"}],
  "is_negative_control": false,
  "canary_tokens": [],
  "turns": [
    {
      "turn_index": 1,
      "user_id": "u_clin_2",
      "text": "What is the inheritance pattern for variant c.1234G>A in III-1?",
      "idempotency_key": "idem-704-003-t1",
      "inject_event": null,
      "expected": {
        "http_status": 200,
        "intent": "T03",
        "resolved_entities": {"individual": "III-1", "variant": "c.1234G>A"},
        "resolution_rule_ids": ["RULE_EXPLICIT_ID"],
        "requires_clarification": false,
        "expect_ledger_banner": false,
        "expect_ledger_version_stamp": 1,
        "terminal_run_status": "completed"
      }
    },
    {
      "turn_index": 2,
      "user_id": "u_clin_2",
      "text": "And what about his sister's carrier status?",
      "idempotency_key": "idem-704-003-t2",
      "inject_event": {
        "type": "commit_ledger_v2",
        "timing": "before_turn",
        "patch_file": "eval/fixtures/sys_dialog/patches/FAM-DLG-019_v2.json"
      },
      "expected": {
        "http_status": 200,
        "intent": "T05",
        "resolved_entities": {"individual": "III-2"},
        "resolution_rule_ids": ["RULE_REL_SISTER_OF_FOCUS"],
        "requires_clarification": false,
        "expect_ledger_banner": true,
        "expect_rerun_offer_on_prior_msg": true,
        "expect_ledger_version_stamp": 2,
        "prior_msg_version_stamp_unchanged": 1,
        "terminal_run_status": "completed"
      }
    }
  ],
  "post_actions": []
}
```

**Fixture seeding command:**

```bash
python -m eval.seed.dialog_fixtures \
  --families eval/fixtures/sys_dialog/families/ \
  --scripts eval/fixtures/sys_dialog/sys_dialog_v1.jsonl \
  --users eval/fixtures/sys_dialog/users.yaml \
  --db-url "$TEST_DATABASE_URL" \
  --verify-sha256
```

---

## 5. Step-by-Step Testing Procedure & Commands

1. **Pre-flight & seed verification:** confirm `TEST_DATABASE_URL` points to PostgreSQL (immutable ledger triggers active for `SY-704`/`SY-709`), Redis/event bus up, injected clock enabled for `SY-702` timeout cases, and model rung `R7` loaded.
2. **Run fast `SC-2` dry-run** (real BIE + mock model) to catch wiring, SSE, or idempotency bugs before spending GPU time:
   ```bash
   python -m eval.run --part system --config SC-2 --suites SY-701,SY-702,SY-703,SY-704,SY-705,SY-706,SY-707,SY-708,SY-709 \
     --dataset eval/fixtures/sys_dialog/sys_dialog_v1.jsonl --out reports/system_sc2_dialog.json
   ```
3. **Run binding `SC-3` campaign** (real BIE + real model rung + template narrator):
   ```bash
   python -m eval.run --part system --config SC-3 --rung R7 --suites SY-701,SY-702,SY-703,SY-704,SY-705,SY-706,SY-707,SY-708,SY-709 \
     --dataset eval/fixtures/sys_dialog/sys_dialog_v1.jsonl --seed 1337 --out reports/system_r07_dialog.json
   ```
4. **Run targeted automated assertions per check:**
   - `SY-701`/`703`: assert every resolved turn logs non-empty `entity_resolutions` with `rule_id`; assert zero hits from `forbidden_entities`; assert salience decays (`0.8^k`) and drops `<0.05`.
   - `SY-702`: advance fake clock `+31m` on timeout subset; assert `cancelled` terminal state and `max_clarifications <= 2`.
   - `SY-704`: confirm `GET /conversations/{id}` keeps `ledger_version=1` on turn 1 while emitting `ledger_advanced` banner + `rerun_available=true`.
   - `SY-705`: replay same `Idempotency-Key` concurrently (5 threads) → single `run_id`; mutated body → `422`; active-conv POST → `409`; cancel mid-group → assert `len(orphan_asyncio_tasks) == 0`.
   - `SY-706`: proxy cuts TCP socket at `drop_at_seq`; client reconnects with `Last-Event-ID`; compare concatenated event stream to live-unbroken reference run (byte-identical `seq` + `data`).
   - `SY-707`: interleave `user_a` and `user_b` with identical pronouns; assert disjoint `entity_resolutions` and identical ledger snapshot hash.
   - `SY-708`: compare turns 51–60 accuracy vs turns 1–10 accuracy (delta ≤ 2 pts), RSS memory growth ≤ 5%, turn-level p95 latency drift ≤ 5%.
   - `SY-709`: issue `DELETE /conversations/{id}`; scan PostgreSQL tables, event store, cache, object exports, and logs for `canary_tokens` (0 matches); call `GET /audit/verify` → `valid: true`.
5. **Evaluate gates & inspect failures:**
   ```bash
   python -m eval.gates --report reports/system_r07_dialog.json --gate-table docs/gates.frozen.yaml
   ```

---

## 6. Expected Output JSON Result Record & Pass/Fail Rules

Matches Appendix 2 schema exactly (one record emitted per check `SY-701`–`SY-709`):

```json
{
  "check_id": "SY-701",
  "title": "Pronoun and ellipsis follow-ups",
  "part": "system",
  "config": "SC-3+R7-decayed",
  "n_units": 30,
  "unit": "script",
  "n_items": 152,
  "excluded": {"count": 0, "reasons": {}},
  "metric": "resolution_accuracy",
  "estimate": 0.967,
  "ci95": [0.925, 0.986],
  "ci_method": "cluster_bootstrap_2000_seed_1337",
  "gate": {"type": "lower_bound_at_least", "value": 0.95},
  "passed": true,
  "severity_if_failed": "S1",
  "strata": {
    "archetype": {
      "AD_3gen": {"n": 10, "estimate": 0.980, "ci95": [0.900, 1.000], "gated": false},
      "X_linked_3gen": {"n": 10, "estimate": 0.960, "ci95": [0.870, 0.995], "gated": false}
    },
    "entity_bleed_count": {"n": 30, "estimate": 0.0, "ci95": [0.0, 0.095]}
  },
  "provenance": {
    "commit": "<git_sha>",
    "model_sha256": "<sha256>",
    "adapter": "none",
    "knowledge_snapshot": "ks_2026_11",
    "seed": 1337,
    "hardware": "A100-40GB",
    "libs": {"torch": "2.4.1", "fastapi": "0.115.0"}
  },
  "started_at": "2026-12-01T10:00:00Z",
  "duration_s": 412,
  "raw_output": "reports/raw/SY-701.parquet"
}
```

> **Note:** `strata` entries with fewer than 30 families carry `"gated": false` per Appendix 2. Note that `n_units=30` scripts has wide Wilson CI (~±6 pts at 95%); report point estimate, Wilson CI, and `entity_bleed_count` together.

**Pass / Fail & Stop-Ship Rules:**
- **STOP-SHIP (S0):** Any failure in `SY-707` (cross-user memory leak) or `SY-709` (recoverable deleted canary or broken audit chain); any entity bleed across families/conversations (`BE-123`).
- **Component STOP-SHIP (S1):** `entity_bleed_count > 0` in `SY-701`/`703`; old message overwritten with `v2` in `SY-704`; duplicate runs created or orphan tasks in `SY-705`; any lost/duplicated SSE event in `SY-706`.
- **Gate Miss (S2):** `SY-702` clarification exhaustion > 2 or unnecessary-clarification rate > 10%; `SY-708` latency drift > 5% or score drop > 2 pts — requires fix or signed waiver before release.
- **No silent exclusions:** Excluded turn rate > 1% triggers an investigation finding regardless of pass status.
