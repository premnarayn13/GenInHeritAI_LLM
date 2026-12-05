"""Static knowledge client: manifest SHA-256 verification + SQLite/built-in curated reference tables."""

from __future__ import annotations

import hashlib
import json
import sqlite3
from pathlib import Path
from typing import Any

from app.clients.models import (
    CanonicalVariant,
    ClinVarSummary,
    FrequencySummary,
    GeneMoi,
    HpoTerm,
    PenetranceCurve,
)
from app.clients.protocols import KnowledgeClient
from app.core.errors import AppError, ErrorCode
from app.core.logging import get_logger

_log = get_logger("knowledge_client")

_DEFAULT_GENES: dict[str, GeneMoi] = {
    "BRCA1": GeneMoi(symbol="BRCA1", moi_priors=("AD",), validity="DEFINITIVE"),
    "BRCA2": GeneMoi(symbol="BRCA2", moi_priors=("AD",), validity="DEFINITIVE"),
    "LMNA": GeneMoi(symbol="LMNA", moi_priors=("AD", "AR"), validity="DEFINITIVE"),
    "CFTR": GeneMoi(symbol="CFTR", moi_priors=("AR",), validity="DEFINITIVE"),
    "DMD": GeneMoi(symbol="DMD", moi_priors=("XLR",), validity="DEFINITIVE"),
    "HTT": GeneMoi(
        symbol="HTT",
        moi_priors=("AD",),
        validity="DEFINITIVE",
        is_repeat_gene=True,
        repeat_thresholds={"normal_max": 26, "intermediate_max": 35, "reduced_max": 39, "full_min": 40},
    ),
    "FMR1": GeneMoi(
        symbol="FMR1",
        moi_priors=("XLD", "XLR"),
        validity="DEFINITIVE",
        is_repeat_gene=True,
        repeat_thresholds={"normal_max": 44, "intermediate_max": 54, "premutation_max": 200, "full_min": 201},
    ),
    "DMPK": GeneMoi(
        symbol="DMPK",
        moi_priors=("AD",),
        validity="DEFINITIVE",
        is_repeat_gene=True,
        repeat_thresholds={"normal_max": 34, "borderline_max": 49, "affected_min": 50},
    ),
    "PMS2": GeneMoi(
        symbol="PMS2", moi_priors=("AD", "AR"), validity="DEFINITIVE", homology_risk=True, homology_partner="PMS2CL"
    ),
    "SMN1": GeneMoi(
        symbol="SMN1", moi_priors=("AR",), validity="DEFINITIVE", homology_risk=True, homology_partner="SMN2"
    ),
    "SNRPN": GeneMoi(
        symbol="SNRPN", moi_priors=("IMPRINTING_PARENT_OF_ORIGIN", "UPD"), validity="DEFINITIVE", is_imprinted=True
    ),
    "UBE3A": GeneMoi(
        symbol="UBE3A", moi_priors=("IMPRINTING_PARENT_OF_ORIGIN", "UPD"), validity="DEFINITIVE", is_imprinted=True
    ),
    "MT-ND4": GeneMoi(symbol="MT-ND4", moi_priors=("MT",), validity="DEFINITIVE"),
    "VUSGENE": GeneMoi(symbol="VUSGENE", moi_priors=(), validity="LIMITED"),
}

_DEFAULT_HPO: dict[str, HpoTerm] = {
    "HP:0001250": HpoTerm(
        hpo_id="HP:0001250", label="Seizure", synonyms=("seizures", "epilepsy"), ancestors=("HP:0012638",)
    ),
    "HP:0001638": HpoTerm(
        hpo_id="HP:0001638", label="Cardiomyopathy", synonyms=("heart failure", "dilated cardiomyopathy")
    ),
    "HP:0003002": HpoTerm(hpo_id="HP:0003002", label="Breast carcinoma", synonyms=("breast cancer",)),
    "HP:0001263": HpoTerm(hpo_id="HP:0001263", label="Global developmental delay", synonyms=("developmental delay",)),
    "HP:0003560": HpoTerm(hpo_id="HP:0003560", label="Muscular dystrophy", synonyms=("muscle weakness",)),
}

_DEFAULT_PENETRANCE: dict[str, PenetranceCurve] = {
    "BRCA1": PenetranceCurve(
        gene="BRCA1",
        disease="Hereditary breast cancer",
        age_points=(20.0, 30.0, 40.0, 50.0, 60.0, 70.0, 80.0),
        cumulative_penetrance=(0.01, 0.08, 0.24, 0.44, 0.58, 0.68, 0.72),
    ),
    "LMNA": PenetranceCurve(
        gene="LMNA",
        disease="Dilated cardiomyopathy",
        age_points=(20.0, 30.0, 40.0, 50.0, 60.0, 70.0),
        cumulative_penetrance=(0.05, 0.20, 0.45, 0.65, 0.80, 0.90),
    ),
}


