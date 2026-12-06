"""M3 Client tests: Pillar 1 reference tables, Hypothesis kinship, HTTP clients, pool teardown, SHA-256."""

from __future__ import annotations

import hashlib
import json
import pathlib
import sqlite3

import httpx
import pytest
import respx
from hypothesis import given
from hypothesis import strategies as st

from app.clients.file_knowledge import FileKnowledgeClient
from app.clients.inprocess_bie import InProcessBieClient
from app.clients.mock_bie import MockBieClient
from app.clients.mock_model import MockModelClient
from app.clients.mock_narrator import MockNarratorClient
from app.clients.models import (
    AnonymousPayload,
    CrossSpec,
    Deduction,
    GenerateRequest,
    LatticeRequest,
    Locus,
    PedigreeGraph,
    PedigreeNode,
    PeelRequest,
    PersonRef,
    RepairRequest,
    TrioRecord,
)
from app.core.errors import AppError, ErrorCode, ValidationError
from app.core.resilience import BreakerState


def _first_cousin_offspring_graph() -> PedigreeGraph:
    # Founders gp_m, gp_f -> sibs p_a, p_b (with unrelated spouses s_a, s_b) -> cousins c_a, c_b -> child
    nodes = (
        PedigreeNode(id="gp_m", pedigree_id="I-1", sex="FEMALE"),
        PedigreeNode(id="gp_f", pedigree_id="I-2", sex="MALE"),
        PedigreeNode(id="p_a", pedigree_id="II-1", sex="MALE", mother_id="gp_m", father_id="gp_f"),
        PedigreeNode(id="s_a", pedigree_id="II-2", sex="FEMALE"),
        PedigreeNode(id="p_b", pedigree_id="II-3", sex="FEMALE", mother_id="gp_m", father_id="gp_f"),
        PedigreeNode(id="s_b", pedigree_id="II-4", sex="MALE"),
        PedigreeNode(id="c_a", pedigree_id="III-1", sex="MALE", mother_id="s_a", father_id="p_a"),
        PedigreeNode(id="c_b", pedigree_id="III-2", sex="FEMALE", mother_id="p_b", father_id="s_b"),
        PedigreeNode(id="child", pedigree_id="IV-1", sex="MALE", mother_id="c_b", father_id="c_a"),
    )
    return PedigreeGraph(family_id="fam_fc", ledger_version=1, nodes=nodes)


async def test_bie_kinship_pillar1_section_7_3_reference_values() -> None:
    bie = MockBieClient()
    fc = _first_cousin_offspring_graph()
    k = await bie.kinship(fc)
    assert k.fractions["c_a"]["c_b"] == "1/16"
    assert k.inbreeding_fractions["child"] == "1/16"
    assert k.inbreeding["child"] == pytest.approx(0.0625)
    assert k.fractions["p_a"]["p_b"] == "1/4"
    assert k.fractions["gp_m"]["c_a"] == "1/8"

    # Double first cousins -> phi(df1, df2) = 1/8
    dfc_nodes = (
        PedigreeNode(id="g1m", pedigree_id="I-1", sex="FEMALE"),
        PedigreeNode(id="g1f", pedigree_id="I-2", sex="MALE"),
        PedigreeNode(id="g2m", pedigree_id="I-3", sex="FEMALE"),
        PedigreeNode(id="g2f", pedigree_id="I-4", sex="MALE"),
        PedigreeNode(id="a1", pedigree_id="II-1", sex="MALE", mother_id="g1m", father_id="g1f"),
        PedigreeNode(id="a2", pedigree_id="II-2", sex="FEMALE", mother_id="g1m", father_id="g1f"),
        PedigreeNode(id="b1", pedigree_id="II-3", sex="FEMALE", mother_id="g2m", father_id="g2f"),
        PedigreeNode(id="b2", pedigree_id="II-4", sex="MALE", mother_id="g2m", father_id="g2f"),
        PedigreeNode(id="dc1", pedigree_id="III-1", sex="MALE", mother_id="b1", father_id="a1"),
        PedigreeNode(id="dc2", pedigree_id="III-2", sex="FEMALE", mother_id="a2", father_id="b2"),
        PedigreeNode(id="off", pedigree_id="IV-1", sex="FEMALE", mother_id="dc2", father_id="dc1"),
    )
    inb = await bie.inbreeding(PedigreeGraph(family_id="fam_dfc", ledger_version=1, nodes=dfc_nodes), "off")
    assert inb.fraction == "1/8"
    assert inb.value == pytest.approx(0.125)

    # Half-siblings -> phi = 1/8; uncle-niece -> phi = 1/8; MZ twins -> phi = 1/2
    special_nodes = (
        PedigreeNode(id="m", pedigree_id="I-1", sex="FEMALE"),
        PedigreeNode(id="f1", pedigree_id="I-2", sex="MALE"),
        PedigreeNode(id="f2", pedigree_id="I-3", sex="MALE"),
        PedigreeNode(id="hs1", pedigree_id="II-1", sex="MALE", mother_id="m", father_id="f1"),
        PedigreeNode(id="hs2", pedigree_id="II-2", sex="FEMALE", mother_id="m", father_id="f2"),
        PedigreeNode(
            id="mz1",
            pedigree_id="II-3",
            sex="FEMALE",
            mother_id="m",
            father_id="f1",
            twin_group_id="tw1",
            twin_zygosity="MZ",
        ),
        PedigreeNode(
            id="mz2",
            pedigree_id="II-4",
            sex="FEMALE",
            mother_id="m",
            father_id="f1",
            twin_group_id="tw1",
            twin_zygosity="MZ",
        ),
        PedigreeNode(id="sp", pedigree_id="II-5", sex="MALE"),
        PedigreeNode(id="niece", pedigree_id="III-1", sex="FEMALE", mother_id="hs2", father_id="sp"),
    )
    ks = await bie.kinship(PedigreeGraph(family_id="fam_sp", ledger_version=1, nodes=special_nodes))
    assert ks.fractions["hs1"]["hs2"] == "1/8"
    assert ks.fractions["mz1"]["mz2"] == "1/2"
    assert ks.fractions["hs1"]["niece"] == "1/16"

    # Full-sibling-of-parent uncle-niece check (m, f1 -> full sibs fs1, fs2 -> niece)
    un_nodes = (
        PedigreeNode(id="m", pedigree_id="I-1", sex="FEMALE"),
        PedigreeNode(id="f", pedigree_id="I-2", sex="MALE"),
        PedigreeNode(id="uncle", pedigree_id="II-1", sex="MALE", mother_id="m", father_id="f"),
        PedigreeNode(id="mom", pedigree_id="II-2", sex="FEMALE", mother_id="m", father_id="f"),
        PedigreeNode(id="dad", pedigree_id="II-3", sex="MALE"),
        PedigreeNode(id="niece", pedigree_id="III-1", sex="FEMALE", mother_id="mom", father_id="dad"),
    )
    kun = await bie.kinship(PedigreeGraph(family_id="fam_un", ledger_version=1, nodes=un_nodes))
    assert kun.fractions["uncle"]["niece"] == "1/8"


@given(n_extra=st.integers(min_value=1, max_value=4))
async def test_kinship_symmetry_and_bounds_property(n_extra: int) -> None:
    bie = MockBieClient()
    nodes = list(_first_cousin_offspring_graph().nodes)
    for idx in range(n_extra):
        nodes.append(PedigreeNode(id=f"extra_{idx}", pedigree_id=f"V-{idx}", sex="FEMALE"))
    res = await bie.kinship(PedigreeGraph(family_id="fam_prop", ledger_version=1, nodes=tuple(nodes)))
    ids = list(res.matrix)
    for a in ids:
        for b in ids:
            assert res.matrix[a][b] == res.matrix[b][a]
            assert 0.0 <= res.matrix[a][b] <= 1.0


async def test_bie_ploidy_mendelian_lattice_peeling_and_gates() -> None:
    bie = MockBieClient()

    # Ploidy on X non-PAR: male is hemizygous
    x_locus = Locus(gene="DMD", chromosome="X", is_par=False)
    male_ploidy = await bie.ploidy(PersonRef(individual_id="II-1", pedigree_id="II-1", sex="MALE"), x_locus, "46,XY")
    assert male_ploidy.copy_number == 1 and male_ploidy.normalized_zygosity == "hemizygous"

    # Mendelian outcomes (Pillar 1 Section 8.1)
    ar_out = await bie.mendelian(CrossSpec(inheritance_pattern="AR", mother_status="carrier", father_status="carrier"))
    assert ar_out.affected_fraction == "1/4" and ar_out.unaffected_carrier_fraction == "2/3"
    xlr_out = await bie.mendelian(
        CrossSpec(
            inheritance_pattern="XLR", mother_status="unaffected", father_status="affected", offspring_sex="FEMALE"
        )
    )
    assert xlr_out.carrier_fraction == "1"

    # Lattice falsifier FX1 (male-to-male on X_NON_PAR -> XLR/XLD IMPOSSIBLE)
    xl_nodes = (
        PedigreeNode(id="dad", pedigree_id="I-1", sex="MALE", affected_status="AFFECTED"),
        PedigreeNode(id="mom", pedigree_id="I-2", sex="FEMALE", affected_status="UNAFFECTED"),
        PedigreeNode(
            id="son", pedigree_id="II-1", sex="MALE", affected_status="AFFECTED", mother_id="mom", father_id="dad"
        ),
        PedigreeNode(
            id="dau", pedigree_id="II-2", sex="FEMALE", affected_status="UNAFFECTED", mother_id="mom", father_id="dad"
        ),
    )
    x_cc = await bie.chromosome_class(x_locus)
    lat = await bie.lattice(
        LatticeRequest(
            graph=PedigreeGraph(family_id="fam_xl", ledger_version=1, nodes=xl_nodes),
            locus=x_locus,
            chromosome_class=x_cc,
        )
    )
    by_id = {h.id: h for h in lat.hypotheses}
    assert by_id["XLR"].status == "IMPOSSIBLE" and "FX1" in by_id["XLR"].falsifiers_hit

    # Tiny 2-person pedigree returns UNRESOLVED (Error Type 1 closure)
    tiny_nodes = (
        PedigreeNode(id="mom", pedigree_id="I-1", sex="FEMALE", affected_status="AFFECTED"),
        PedigreeNode(id="son", pedigree_id="II-1", sex="MALE", affected_status="AFFECTED", mother_id="mom"),
    )
    auto_cc = await bie.chromosome_class(Locus(gene="LMNA", chromosome="1"))
    lat_tiny = await bie.lattice(
        LatticeRequest(
            graph=PedigreeGraph(family_id="fam_tiny", ledger_version=1, nodes=tiny_nodes),
            locus=Locus(gene="LMNA", chromosome="1"),
            chromosome_class=auto_cc,
        )
    )
    assert lat_tiny.unresolved is True

    # Age-conditioned peeling worked example (Section 10.3: pi=0.5, P(a)=0.6 -> 0.285714)
    ad_nodes = (
        PedigreeNode(id="dad", pedigree_id="I-1", sex="MALE", affected_status="AFFECTED"),
        PedigreeNode(id="mom", pedigree_id="I-2", sex="FEMALE", affected_status="UNAFFECTED"),
        PedigreeNode(
            id="child", pedigree_id="II-1", sex="FEMALE", affected_status="UNAFFECTED", mother_id="mom", father_id="dad"
        ),
        PedigreeNode(
            id="sib", pedigree_id="II-2", sex="MALE", affected_status="AFFECTED", mother_id="mom", father_id="dad"
        ),
    )
    ad_graph = PedigreeGraph(family_id="fam_ad", ledger_version=1, nodes=ad_nodes)
    ad_lat = await bie.lattice(
        LatticeRequest(
            graph=ad_graph, locus=Locus(gene="BRCA1", chromosome="17"), chromosome_class=auto_cc, gene_prior_moi=("AD",)
        )
    )
    peel = await bie.peel(
        PeelRequest(
            graph=ad_graph,
            lattice=ad_lat,
            target_ids=("child",),
            cumulative_penetrance_at_age={"child": 0.6},
        )
    )
    assert peel.posteriors[0].exact == pytest.approx(0.285714, abs=1e-4)

    # De novo gates G1-G5
    pass_trio = TrioRecord(
        child_id="II-1",
        mother_id="I-2",
        father_id="I-1",
        child_zygosity="0/1",
        mother_state="VERIFIED_ABSENT",
        father_state="VERIFIED_ABSENT",
        parentage_verified=True,
    )
    assert (await bie.de_novo_gates(pass_trio)).passed is True
    hom_fail = TrioRecord(
        child_id="II-1",
        mother_id="I-2",
        father_id="I-1",
        child_zygosity="0/1",
        mother_state="VERIFIED_ABSENT",
        father_state="VERIFIED_ABSENT",
        homology_risk=True,
    )
    assert "G4" in (await bie.de_novo_gates(hom_fail)).failed_gates

    # Validate_output catches STRICT_UNKNOWN treated as VERIFIED_ABSENT
    violations = await bie.validate_output(
        Deduction(verified_facts=({"person": "mother", "state": "VERIFIED_ABSENT"},)),
        {"variant_records": [{"individual_id": "mother", "epistemic_state": "STRICT_UNKNOWN"}]},
    )
    assert violations and violations[0].code == "E_EPISTEMIC_UNKNOWN_AS_ABSENT"


async def test_inprocess_bie_pool_and_shutdown() -> None:
    bie = InProcessBieClient(max_workers=1)
    try:
        res = await bie.kinship(_first_cousin_offspring_graph())
        assert res.inbreeding_fractions["child"] == "1/16"
    finally:
        bie.shutdown()


@respx.mock
async def test_http_model_and_narrator_clients_and_circuit_breakers() -> None:
    from app.clients.mock_model import HttpModelClient
    from app.clients.mock_narrator import HttpNarratorClient

    respx.get("http://model.local/health").mock(
        return_value=httpx.Response(200, json={"healthy": True, "rung": "84M", "loaded_adapters": 0})
    )
    respx.post("http://model.local/generate").mock(return_value=httpx.Response(500))

    mc = HttpModelClient("http://model.local")
    try:
        h = await mc.health()
        assert h.healthy is True
        req = GenerateRequest(prompt_tokens="[H:AD:COMPATIBLE]")
        for _ in range(5):
            with pytest.raises(AppError) as exc:
                await mc.generate_structured(req)
            assert exc.value.code == ErrorCode.E_TIER2
        assert mc.breaker.state == BreakerState.OPEN
    finally:
        await mc.aclose()

    # SSRF validation blocks non-allowlisted host
    with pytest.raises(ValidationError):
        HttpNarratorClient(
            base_url="https://untrusted.example/v1",
            model="m",
            api_key="k",
            allowed_hosts=("api.groq.com",),
        )

    respx.post("https://api.groq.com/openai/v1/chat/completions").mock(
        return_value=httpx.Response(429, json={"error": "rate limit"})
    )
    nc = HttpNarratorClient(
        base_url="https://api.groq.com/openai/v1",
        model="llama",
        api_key="k",
        allowed_hosts=("api.groq.com",),
    )
    try:
        with pytest.raises(AppError) as err:
            await nc.narrate(AnonymousPayload(intent="T03", role="CLINICIAN", headline_hint="Test"), "CLINICIAN")
        assert err.value.code == ErrorCode.E_LLM
    finally:
        await nc.aclose()

    # Mock fault injection switches
    mm = MockModelClient(inject_unknown_as_absent=True)
    draft = await mm.generate_structured(GenerateRequest(prompt_tokens="x", side_channels={"top_hypothesis": "AD"}))
    assert draft.deduction.conclusion["verdict"] == "UNKNOWN_TREATED_AS_ABSENT"
    repaired = await mm.repair(
        RepairRequest(draft=draft, violations=(), deterministic_overrides={"verdict": "UNRESOLVED"})
    )
    assert repaired.deduction.conclusion["verdict"] == "UNRESOLVED"

    mn = MockNarratorClient(inject_banned_phrase=True)
    assert "definitely" in await mn.narrate(
        AnonymousPayload(intent="T01", role="CLINICIAN", headline_hint="h"), "CLINICIAN"
    )


def test_file_knowledge_client_checksum_verification(tmp_path: pathlib.Path) -> None:
    db_file = tmp_path / "k.sqlite"
    conn = sqlite3.connect(db_file)
    conn.execute(
        "CREATE TABLE genes (symbol TEXT, moi_priors TEXT, validity TEXT, "
        "is_imprinted INT, is_repeat_gene INT, homology_risk INT)"
    )
    conn.execute("INSERT INTO genes VALUES ('BRCA1', '[\"AD\"]', 'DEFINITIVE', 0, 0, 0)")
    conn.execute("CREATE TABLE clinvar (variant_key TEXT, classification TEXT, review_stars INT, assertions INT)")
    conn.execute("CREATE TABLE gnomad (variant_key TEXT, af_global REAL, af_popmax REAL, popmax_ancestry TEXT)")
    conn.commit()
    conn.close()

    digest = hashlib.sha256(db_file.read_bytes()).hexdigest()
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps({"snapshot_id": "test-snap-1", "sqlite_file": "k.sqlite", "sha256": digest}),
        encoding="utf-8",
    )
    kc = FileKnowledgeClient(manifest)
    assert kc.snapshot_id == "test-snap-1"
    gm = kc.gene_moi("BRCA1")
    assert gm is not None and gm.moi_priors == ("AD",)

    manifest.write_text(
        json.dumps({"snapshot_id": "bad", "sqlite_file": "k.sqlite", "sha256": "0" * 64}),
        encoding="utf-8",
    )
    with pytest.raises(AppError, match="SHA-256"):
        FileKnowledgeClient(manifest)
