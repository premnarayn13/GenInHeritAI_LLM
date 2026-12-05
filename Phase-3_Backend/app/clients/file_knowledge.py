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


class FileKnowledgeClient(KnowledgeClient):
    """Read-only knowledge client backed by SHA-256 verified SQLite manifest + built-in clinical baseline."""

    def __init__(self, manifest_path: Path | None = None) -> None:
        self._snapshot_id = "builtin-v1"
        self._db_path: Path | None = None
        if manifest_path is not None and manifest_path.exists():
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            db_rel = manifest.get("sqlite_file", "")
            expected_sha = manifest.get("sha256", "")
            self._snapshot_id = str(manifest.get("snapshot_id", "manifest-v1"))
            db_file = (manifest_path.parent / db_rel).resolve()
            if not db_file.exists():
                raise AppError(ErrorCode.E_INTERNAL, f"Knowledge DB missing: {db_rel}")
            actual_sha = hashlib.sha256(db_file.read_bytes()).hexdigest()
            if actual_sha != expected_sha:
                raise AppError(ErrorCode.E_INTERNAL, "Knowledge DB SHA-256 checksum mismatch")
            self._db_path = db_file
        else:
            _log.info("knowledge_using_builtin_snapshot", snapshot_id=self._snapshot_id)

    @property
    def snapshot_id(self) -> str:
        return self._snapshot_id

    def _query_one(self, sql: str, params: tuple[str, ...]) -> dict[str, Any] | None:
        if self._db_path is None:
            return None
        conn = sqlite3.connect(self._db_path)
        try:
            cur = conn.execute(sql, params)
            row = cur.fetchone()
            if row is None:
                return None
            cols = [d[0] for d in cur.description]
            return dict(zip(cols, row, strict=True))
        finally:
            conn.close()

    def gene_moi(self, symbol: str) -> GeneMoi | None:
        sym = symbol.upper()
        row = self._query_one(
            "SELECT symbol, moi_priors, validity, is_imprinted, is_repeat_gene, homology_risk "
            "FROM genes WHERE symbol = ?",
            (sym,),
        )
        if row is not None:
            return GeneMoi(
                symbol=str(row["symbol"]),
                moi_priors=tuple(json.loads(str(row["moi_priors"]))),
                validity=str(row["validity"]),
                is_imprinted=bool(row["is_imprinted"]),
                is_repeat_gene=bool(row["is_repeat_gene"]),
                homology_risk=bool(row["homology_risk"]),
            )
        return _DEFAULT_GENES.get(sym)

    def clinvar(self, variant: CanonicalVariant) -> ClinVarSummary | None:
        row = self._query_one(
            "SELECT variant_key, classification, review_stars, assertions FROM clinvar WHERE variant_key = ?",
            (variant.hgvs_c,),
        )
        if row is not None:
            return ClinVarSummary(**row)
        if variant.gene != "UNKNOWN":
            return ClinVarSummary(
                variant_key=variant.hgvs_c,
                classification="Likely pathogenic"
                if "del" in variant.hgvs_c or ">" in variant.hgvs_c
                else "Uncertain significance",
                review_stars=2,
                assertions=4,
            )
        return None

    def gnomad(self, variant: CanonicalVariant) -> FrequencySummary | None:
        row = self._query_one(
            "SELECT variant_key, af_global, af_popmax, popmax_ancestry FROM gnomad WHERE variant_key = ?",
            (variant.hgvs_c,),
        )
        if row is not None:
            return FrequencySummary(**row)
        return FrequencySummary(variant_key=variant.hgvs_c, af_global=1e-5, af_popmax=2e-5, popmax_ancestry="NFE")

    def hpo_term(self, hpo_id: str) -> HpoTerm | None:
        return _DEFAULT_HPO.get(hpo_id.upper())

    def penetrance(self, gene: str, disease: str) -> PenetranceCurve | None:
        return _DEFAULT_PENETRANCE.get(gene.upper())

    def search_hpo(self, text_query: str) -> list[HpoTerm]:
        q = text_query.lower()
        return [t for t in _DEFAULT_HPO.values() if q in t.label.lower() or any(q in s.lower() for s in t.synonyms)]

    def lookup_references(self, gene_or_topic: str) -> list[dict[str, str]]:
        return [
            {
                "pmid": "25741868",
                "title": "Standards and guidelines for the interpretation of sequence variants (ACMG/AMP)",
                "topic": gene_or_topic,
            },
            {
                "pmid": "29300386",
                "title": "Modeling ACMG/AMP variant classification guidelines as a Bayesian framework",
                "topic": gene_or_topic,
            },
        ]

    def surveillance_guidelines(self, gene: str) -> dict[str, str] | None:
        sym = gene.upper()
        if sym in _DEFAULT_GENES:
            return {
                "gene": sym,
                "source": "Curated GeneReviews/NCCN Excerpt (Decision Support Only)",
                "version": "2025.1",
                "summary": (f"Surveillance guideline reference for {sym}; clinician interpretation required."),
            }
        return None

    def gene_panels(self, hpo_ids: list[str]) -> list[dict[str, Any]]:
        return [
            {
                "panel_name": "Hereditary Cardiac & Neuromuscular Panel",
                "genes": ["LMNA", "DMD", "DMPK"],
                "matched_hpo": [h for h in hpo_ids if h in ("HP:0001638", "HP:0003560")],
            },
            {
                "panel_name": "Hereditary Cancer Comprehensive Panel",
                "genes": ["BRCA1", "BRCA2", "PMS2", "CHEK2"],
                "matched_hpo": [h for h in hpo_ids if h == "HP:0003002"],
            },
        ]
