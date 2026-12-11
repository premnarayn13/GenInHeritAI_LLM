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


def extract_entities(
    question: str,
    pedigree: dict[str, Any] | None = None,
) -> ExtractedEntities:
    """Deterministically extract and ground clinical genomic entities (Part 8.3)."""
    norm = unicodedata.normalize("NFKC", question)
    lower = norm.lower()

    # 1. Pedigree IDs (e.g. I-1, II-3, IV-12)
    ped_ids: list[str] = []
    valid_nodes = {str(n.get("pedigree_id", n.get("id"))): n for n in (pedigree or {}).get("individuals", [])}
    ambiguous: list[str] = []
    resolutions: list[dict[str, str]] = []

    for m in _INDIVIDUAL_RE.finditer(norm):
        roman = m.group(1)
        if roman in _ROMAN_NUMERALS:
            pid = f"{roman}-{m.group(2)}"
            if valid_nodes and pid not in valid_nodes:
                ambiguous.append(pid)
            else:
                if pid not in ped_ids:
                    ped_ids.append(pid)

    # 2. Relationship phrases resolved against pedigree if provided
    rel_phrases: list[str] = []
    for phrase in _RELATION_TERMS:
        if re.search(rf"\b{re.escape(phrase)}\b", lower):
            rel_phrases.append(phrase)
            if (pedigree and phrase not in ("mother", "father")) or (
                pedigree and phrase in ("mother", "father", "proband")
            ):
                resolved = _resolve_relation_phrase(phrase, pedigree)
                if resolved is None and len(valid_nodes) > 0:
                    ambiguous.append(phrase)
                elif resolved is not None:
                    if resolved not in ped_ids:
                        ped_ids.append(resolved)
                    resolutions.append({"phrase": phrase, "resolved_to": resolved, "rule": "pedigree_grammar"})

    # 3. Genes (uppercase exact match against HGNC symbols + aliases)
    genes: list[str] = []
    for tok in re.findall(r"\b[A-Za-z0-9-]+\b", norm):
        up = tok.upper()
        canon_gene = GENE_ALIASES.get(up, up)
        if canon_gene in KNOWN_GENES and canon_gene not in genes:
            genes.append(canon_gene)

    # 4. Variants (HGVS c./p./g./m. and rsIDs)
    variants: list[str] = []
    for m in _HGVS_RE.finditer(norm):
        v = m.group(0)
        if v not in variants:
            variants.append(v)
    for m in _RSID_RE.finditer(norm):
        v = m.group(0).lower()
        if v not in variants:
            variants.append(v)

    # 5. Phenotypes (explicit HP: IDs + longest-match synonym dictionary)
    hpo_ids: list[str] = []
    for m in _HPO_ID_RE.finditer(norm):
        hid = m.group(0).upper()
        if hid not in hpo_ids:
            hpo_ids.append(hid)
    matched_spans: list[tuple[int, int]] = []
    for syn in sorted(HPO_SYNONYM_MAP, key=len, reverse=True):
        for m in re.finditer(rf"\b{re.escape(syn)}\b", lower):
            s0, s1 = m.span()
            if any(not (s1 <= a or s0 >= b) for a, b in matched_spans):
                continue
            matched_spans.append((s0, s1))
            hid = HPO_SYNONYM_MAP[syn][0]
            if hid not in hpo_ids:
                hpo_ids.append(hid)

    # 6. Ages
    ages: list[int] = []
    for m in _AGE_RE.finditer(norm):
        val_s = m.group(1) or m.group(2)
        if val_s:
            ages.append(int(val_s))

    # 7. Output preferences
    prefs: list[str] = []
    for kw, label in (
        ("graph", "graph"),
        ("plot", "chart"),
        ("chart", "chart"),
        ("table", "table"),
        ("export", "export"),
        ("fhir", "export_fhir"),
        ("csv", "export_csv"),
        ("pedigree", "pedigree"),
    ):
        if re.search(rf"\b{kw}\b", lower) and label not in prefs:
            prefs.append(label)

    return ExtractedEntities(
        individuals=tuple(ped_ids),
        relationship_phrases=tuple(rel_phrases),
        genes=tuple(genes),
        variants=tuple(variants),
        hpo_ids=tuple(hpo_ids),
        ages=tuple(ages),
        output_preferences=tuple(prefs),
        ambiguous_references=tuple(sorted(set(ambiguous))),
        resolutions=tuple(resolutions),
    )


def _resolve_relation_phrase(phrase: str, pedigree: dict[str, Any]) -> str | None:
    inds = pedigree.get("individuals", [])
    edges = pedigree.get("genomic_edges", [])
    by_id = {str(i["id"]): i for i in inds}
    proband = next((i for i in inds if i.get("is_proband")), inds[0] if inds else None)
    if proband is None:
        return None
    if phrase == "proband":
        return str(proband.get("pedigree_id", proband["id"]))

    mothers: dict[str, str] = {}
    fathers: dict[str, str] = {}
    for e in edges:
        if e.get("edge_type") == "NUCLEAR_MOTHER":
            mothers[str(e["child_id"])] = str(e["parent_id"])
        elif e.get("edge_type") == "NUCLEAR_FATHER":
            fathers[str(e["child_id"])] = str(e["parent_id"])

    pid = str(proband["id"])
    if phrase in ("mother", "mom") and pid in mothers and mothers[pid] in by_id:
        m = by_id[mothers[pid]]
        return str(m.get("pedigree_id", m["id"]))
    if phrase in ("father", "dad") and pid in fathers and fathers[pid] in by_id:
        f = by_id[fathers[pid]]
        return str(f.get("pedigree_id", f["id"]))

    def _siblings(person_id: str, sex: str) -> list[str]:
        m_id = mothers.get(person_id)
        f_id = fathers.get(person_id)
        if not m_id and not f_id:
            return []
        out: list[str] = []
        for other in inds:
            oid = str(other["id"])
            if oid == person_id or other.get("sex") != sex:
                continue
            if (m_id and mothers.get(oid) == m_id) or (f_id and fathers.get(oid) == f_id):
                out.append(str(other.get("pedigree_id", oid)))
        return out

    if phrase == "maternal uncle" and pid in mothers:
        matches = _siblings(mothers[pid], "MALE")
        return matches[0] if len(matches) == 1 else None
    if phrase == "paternal grandfather" and pid in fathers and fathers[pid] in fathers:
        gf = by_id.get(fathers[fathers[pid]])
        return str(gf.get("pedigree_id", gf["id"])) if gf else None
    if phrase == "brother":
        matches = _siblings(pid, "MALE")
        return matches[0] if len(matches) == 1 else None
    if phrase == "sister":
        matches = _siblings(pid, "FEMALE")
        return matches[0] if len(matches) == 1 else None
    return None


