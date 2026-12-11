"""Deterministic entity extraction (F004) and follow-up resolution (Part 6.2 & 8.3)."""

from __future__ import annotations

import re
import unicodedata
from typing import Any

from pydantic import BaseModel, ConfigDict

from app.clients.mock_bie import HOMOLOGY_RISK_GENES

_ROMAN_NUMERALS = frozenset(
    {
        "I",
        "II",
        "III",
        "IV",
        "V",
        "VI",
        "VII",
        "VIII",
        "IX",
        "X",
    }
)
_INDIVIDUAL_RE = re.compile(r"\b([IVX]+)-(\d+)\b")
_HGVS_RE = re.compile(r"\b(?:N[MCPR]_\d+\.\d+:)?[cpgmr]\.[A-Za-z0-9_+*>-]+\b")
_RSID_RE = re.compile(r"\brs\d+\b", re.I)
_HPO_ID_RE = re.compile(r"\bHP:\d{7}\b", re.I)
_AGE_RE = re.compile(r"\b(?:age|aged)\s+(\d{1,3})\b|\b(\d{1,3})\s*(?:years?\s+old|yrs)\b", re.I)

KNOWN_GENES: frozenset[str] = HOMOLOGY_RISK_GENES | frozenset(
    {
        "BRCA1",
        "BRCA2",
        "LMNA",
        "CFTR",
        "DMD",
        "HTT",
        "FMR1",
        "DMPK",
        "SNRPN",
        "UBE3A",
        "MT-ND4",
        "TP53",
        "SCN1A",
        "FBN1",
        "MECP2",
        "PAH",
        "HBB",
        "HEXA",
        "APC",
        "MLH1",
        "MSH2",
        "MSH6",
        "PALB2",
        "ATM",
        "PTEN",
        "VHL",
        "RET",
        "COL1A1",
        "RB1",
        "NF1",
        "TSC1",
        "TSC2",
    }
)

GENE_ALIASES: dict[str, str] = {
    "FANCD1": "BRCA2",
    "DYSTROPHIN": "DMD",
    "LAMIN": "LMNA",
    "HUNTINGTIN": "HTT",
    "FMRP": "FMR1",
    "MYOTONIN": "DMPK",
    "NEMO": "IKBKG",
}

HPO_SYNONYM_MAP: dict[str, tuple[str, str]] = {
    "global developmental delay": ("HP:0001263", "Global developmental delay"),
    "dilated cardiomyopathy": ("HP:0001638", "Cardiomyopathy"),
    "developmental delay": ("HP:0001263", "Global developmental delay"),
    "breast carcinoma": ("HP:0003002", "Breast carcinoma"),
    "breast cancer": ("HP:0003002", "Breast carcinoma"),
    "muscle weakness": ("HP:0003560", "Muscular dystrophy"),
    "muscular dystrophy": ("HP:0003560", "Muscular dystrophy"),
    "cardiomyopathy": ("HP:0001638", "Cardiomyopathy"),
    "heart failure": ("HP:0001638", "Cardiomyopathy"),
    "seizures": ("HP:0001250", "Seizure"),
    "seizure": ("HP:0001250", "Seizure"),
    "epilepsy": ("HP:0001250", "Seizure"),
}

_RELATION_TERMS: tuple[str, ...] = (
    "maternal uncle",
    "paternal uncle",
    "maternal aunt",
    "paternal aunt",
    "maternal grandmother",
    "paternal grandmother",
    "maternal grandfather",
    "paternal grandfather",
    "mother",
    "father",
    "mom",
    "dad",
    "son",
    "daughter",
    "brother",
    "sister",
    "proband",
)


class ExtractedEntities(BaseModel):
    model_config = ConfigDict(frozen=True)

    individuals: tuple[str, ...] = ()
    relationship_phrases: tuple[str, ...] = ()
    genes: tuple[str, ...] = ()
    variants: tuple[str, ...] = ()
    hpo_ids: tuple[str, ...] = ()
    ages: tuple[int, ...] = ()
    output_preferences: tuple[str, ...] = ()
    ambiguous_references: tuple[str, ...] = ()
    resolutions: tuple[dict[str, str], ...] = ()


