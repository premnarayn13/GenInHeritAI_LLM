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


