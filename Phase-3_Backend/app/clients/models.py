"""Typed Pydantic v2 models shared across Tier 1 (BIE), Tier 2 (Model), Knowledge, and Tier 3."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, JsonValue


class _StrictModel(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class PersonRef(_StrictModel):
    individual_id: str
    pedigree_id: str
    sex: str = "UNKNOWN"
    karyotype: str = "46,XX"


class Locus(_StrictModel):
    gene: str
    chromosome: str = "1"
    region: str = "coding"
    is_par: bool = False
    is_imprinted: bool = False
    repeat_gene: bool = False
    homology_risk: bool = False


class CanonicalVariant(_StrictModel):
    gene: str
    chromosome: str
    pos: int = 0
    ref: str = ""
    alt: str = ""
    hgvs_c: str = ""
    hgvs_p: str = ""
    hgvs_g: str = ""
    transcript: str = "MANE_SELECT"
    build: str = "GRCh38"
    lifted: bool = False
    homology_risk: bool = False


class PedigreeNode(_StrictModel):
    id: str
    pedigree_id: str
    sex: str
    karyotype: str = "46,XX"
    affected_status: str = "UNKNOWN"
    birth_year: int | None = None
    death_year: int | None = None
    is_proband: bool = False
    is_ghost: bool = False
    twin_group_id: str | None = None
    twin_zygosity: str | None = None
    mother_id: str | None = None
    father_id: str | None = None


class PedigreeGraph(_StrictModel):
    family_id: str
    ledger_version: int
    nodes: tuple[PedigreeNode, ...]
    edges: tuple[dict[str, JsonValue], ...] = ()
    topological_order: tuple[str, ...] = ()
    founder_pairs_related: tuple[tuple[str, str, float], ...] = ()


class KinshipPair(_StrictModel):
    person_a: str
    person_b: str
    phi: float
    fraction: str
    r: float


class KinshipResult(_StrictModel):
    matrix: dict[str, dict[str, float]]
    fractions: dict[str, dict[str, str]]
    inbreeding: dict[str, float]
    inbreeding_fractions: dict[str, str]


class InbreedingResult(_StrictModel):
    person: str
    value: float
    fraction: str


class ChromosomeClass(_StrictModel):
    locus_class: Literal["AUTOSOME", "AUTOSOME_IMPRINTED", "X_NON_PAR", "Y_NON_PAR", "PAR", "MITOCHONDRIAL"]
    allowed_mois: tuple[str, ...]
    excluded_mois: tuple[str, ...]


class PloidyResult(_StrictModel):
    person_id: str
    locus_class: str
    copy_number: int
    genotype_vocabulary: tuple[str, ...]
    normalized_zygosity: str


class HypothesisEval(_StrictModel):
    id: str
    status: Literal["CONFIRMED_BY_DATA", "COMPATIBLE", "STRAINED", "IMPOSSIBLE"]
    score: float
    posterior: float
    falsifiers_hit: tuple[str, ...] = ()
    escapes: tuple[str, ...] = ()


class LatticeRequest(_StrictModel):
    graph: PedigreeGraph
    locus: Locus
    variant_records: tuple[dict[str, JsonValue], ...] = ()
    chromosome_class: ChromosomeClass
    ploidy_by_person: dict[str, PloidyResult] = Field(default_factory=dict)
    gene_prior_moi: tuple[str, ...] = ()
    parentage_verified: bool = True


class LatticeResult(_StrictModel):
    hypotheses: tuple[HypothesisEval, ...]
    top_hypothesis: str
    margin: float
    unresolved: bool
    informative_enough: bool
    missing_for_discrimination: tuple[str, ...] = ()


class PeelRequest(_StrictModel):
    graph: PedigreeGraph
    lattice: LatticeResult
    variant_records: tuple[dict[str, JsonValue], ...] = ()
    target_ids: tuple[str, ...] = ()
    age_by_person: dict[str, float] = Field(default_factory=dict)
    cumulative_penetrance_at_age: dict[str, float] = Field(default_factory=dict)


class PosteriorEstimate(_StrictModel):
    person_id: str
    exact: float
    fraction: str | None = None
    bin_label: str
    basis: str


class PeelResult(_StrictModel):
    posteriors: tuple[PosteriorEstimate, ...]
    obligate_carriers: tuple[str, ...] = ()
    obligate_non_carriers: tuple[str, ...] = ()


class CrossSpec(_StrictModel):
    inheritance_pattern: str
    mother_status: str
    father_status: str
    offspring_sex: str = "UNKNOWN"
    age: float | None = None
    cumulative_penetrance: float | None = None


class MendelianOutcome(_StrictModel):
    affected_prob: float
    affected_fraction: str
    carrier_prob: float
    carrier_fraction: str
    unaffected_carrier_prob: float
    unaffected_carrier_fraction: str
    notes: str = ""


class TrioRecord(_StrictModel):
    child_id: str
    mother_id: str | None
    father_id: str | None
    child_zygosity: str
    child_vaf: float | None = None
    mother_state: str
    mother_assay_covers_class: bool = True
    mother_alt_reads: int = 0
    father_state: str
    father_assay_covers_class: bool = True
    father_alt_reads: int = 0
    parentage_verified: bool = True
    homology_risk: bool = False
    phenotype_consistent: bool = True


class GateResult(_StrictModel):
    passed: bool
    label: str
    gates: dict[str, bool]
    failed_gates: tuple[str, ...] = ()


class RecurrenceRequest(_StrictModel):
    couple: tuple[str, str]
    lattice: LatticeResult
    posteriors: PeelResult
    ploidy_class: str = "AUTOSOME"
    inbreeding_f: float = 0.0
    carrier_freq: float = 0.001


class RecurrenceResult(_StrictModel):
    point_estimate: float
    fraction: str | None = None
    lower_bound: float
    upper_bound: float
    assumptions: tuple[str, ...]


class MinimalTestRequest(_StrictModel):
    lattice: LatticeResult
    unknowns: tuple[dict[str, JsonValue], ...] = ()
    variant_class: str = "SNV"


class MinimalTestOption(_StrictModel):
    person_id: str
    assay: str
    information_gain: float
    separates: tuple[str, ...]


class MinimalTestResult(_StrictModel):
    recommendations: tuple[MinimalTestOption, ...]


class Violation(_StrictModel):
    code: str
    field: str
    message: str


class Deduction(_StrictModel):
    verified_facts: tuple[dict[str, JsonValue], ...] = ()
    unknowns: tuple[dict[str, JsonValue], ...] = ()
    caveats: tuple[str, ...] = ()
    structure: dict[str, JsonValue] = Field(default_factory=dict)
    locus_class: str = "AUTOSOME"
    hypotheses: tuple[dict[str, JsonValue], ...] = ()
    posteriors: tuple[dict[str, JsonValue], ...] = ()
    obligate_carriers: tuple[str, ...] = ()
    mechanism_flags: tuple[str, ...] = ()
    conclusion: dict[str, JsonValue] = Field(default_factory=dict)
    recommended_tests: tuple[dict[str, JsonValue], ...] = ()


class TokenRenderRequest(_StrictModel):
    graph: PedigreeGraph
    lattice: LatticeResult
    posteriors: PeelResult
    question: str
    deidentified_ids: dict[str, str] = Field(default_factory=dict)


class RenderedPrompt(_StrictModel):
    tokens: str
    side_channels: dict[str, JsonValue] = Field(default_factory=dict)


class ModelHealth(_StrictModel):
    healthy: bool
    rung: str = "84M"
    loaded_adapters: int = 0


class AdapterHandle(_StrictModel):
    family_id: str
    version: int
    handle_id: str
    cached: bool = True


class GenerateRequest(_StrictModel):
    prompt_tokens: str
    side_channels: dict[str, JsonValue] = Field(default_factory=dict)
    forbidden_tokens: tuple[str, ...] = ()
    adapter_handle: str | None = None
    max_tokens: int = 512


class Draft(_StrictModel):
    deduction: Deduction
    verdict_logits: tuple[float, ...] = ()
    raw_text: str = ""
    forbidden_token_violations: tuple[str, ...] = ()


class RepairRequest(_StrictModel):
    draft: Draft
    violations: tuple[Violation, ...]
    deterministic_overrides: dict[str, JsonValue] = Field(default_factory=dict)


class AnonymousPayload(_StrictModel):
    intent: str
    role: str
    headline_hint: str
    claims: tuple[dict[str, JsonValue], ...] = ()
    hypotheses: tuple[dict[str, JsonValue], ...] = ()
    unknowns: tuple[dict[str, JsonValue], ...] = ()
    caveats: tuple[str, ...] = ()
    numbers: tuple[str, ...] = ()


class GeneMoi(_StrictModel):
    symbol: str
    moi_priors: tuple[str, ...]
    validity: str = "DEFINITIVE"
    is_imprinted: bool = False
    is_repeat_gene: bool = False
    repeat_thresholds: dict[str, JsonValue] = Field(default_factory=dict)
    homology_risk: bool = False
    homology_partner: str | None = None


class ClinVarSummary(_StrictModel):
    variant_key: str
    classification: str
    review_stars: int = 0
    assertions: int = 0


class FrequencySummary(_StrictModel):
    variant_key: str
    af_global: float
    af_popmax: float
    popmax_ancestry: str = "NFE"


class HpoTerm(_StrictModel):
    hpo_id: str
    label: str
    synonyms: tuple[str, ...] = ()
    ancestors: tuple[str, ...] = ()


class PenetranceCurve(_StrictModel):
    gene: str
    disease: str
    evidence_tier: str = "T2"
    age_points: tuple[float, ...]
    cumulative_penetrance: tuple[float, ...]
