"""SQLAlchemy 2.x async ORM models implementing all Part 5.2 tables."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    LargeBinary,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Declarative base for all GenInherit tables."""


class UserRow(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    email_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    display_name: Mapped[str] = mapped_column(String(128), nullable=False)
    role: Mapped[str] = mapped_column(String(32), nullable=False)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="active")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class RefreshTokenRow(Base):
    __tablename__ = "refresh_tokens"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[str] = mapped_column(String(64), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    jti: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class FamilyRow(Base):
    __tablename__ = "families"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    label: Mapped[str] = mapped_column(String(128), nullable=False)
    is_synthetic: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    org_id: Mapped[str] = mapped_column(String(64), nullable=False, default="org_default")
    current_version: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    legal_hold: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class FamilyAccessRow(Base):
    __tablename__ = "family_access"

    user_id: Mapped[str] = mapped_column(String(64), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    family_id: Mapped[str] = mapped_column(String(64), ForeignKey("families.id", ondelete="CASCADE"), primary_key=True)
    access_level: Mapped[str] = mapped_column(String(16), nullable=False)  # read | write | admin
    released_view: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    granted_by: Mapped[str] = mapped_column(String(64), nullable=False)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class FamilyKeyRow(Base):
    __tablename__ = "family_keys"

    family_id: Mapped[str] = mapped_column(String(64), ForeignKey("families.id", ondelete="CASCADE"), primary_key=True)
    wrapped_data_key: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    master_key_id: Mapped[str] = mapped_column(String(32), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class LedgerVersionRow(Base):
    """Immutable append-only family ledger versions."""

    __tablename__ = "ledger_versions"

    family_id: Mapped[str] = mapped_column(String(64), ForeignKey("families.id", ondelete="CASCADE"), primary_key=True)
    version: Mapped[int] = mapped_column(Integer, primary_key=True)
    parent_version: Mapped[int] = mapped_column(Integer, nullable=False)
    content_hash: Mapped[str] = mapped_column(String(128), nullable=False)
    committed_by: Mapped[str] = mapped_column(String(64), nullable=False)
    ingestion_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    payload_enc: Mapped[str] = mapped_column(Text, nullable=False)
    schema_version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class IndividualRow(Base):
    __tablename__ = "individuals"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    family_id: Mapped[str] = mapped_column(String(64), ForeignKey("families.id", ondelete="CASCADE"), nullable=False)
    pedigree_id: Mapped[str] = mapped_column(String(64), nullable=False)
    sex: Mapped[str] = mapped_column(String(16), nullable=False)
    karyotype: Mapped[str] = mapped_column(String(32), nullable=False, default="46,XX")
    affected_status: Mapped[str] = mapped_column(String(16), nullable=False, default="UNKNOWN")
    birth_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    death_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    is_proband: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_ghost: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    twin_group_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    twin_zygosity: Mapped[str | None] = mapped_column(String(16), nullable=True)
    meta_enc: Mapped[str | None] = mapped_column(Text, nullable=True)
    first_version: Mapped[int] = mapped_column(Integer, nullable=False)
    retired_version: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    __table_args__ = (Index("ix_individuals_fam_ver", "family_id", "first_version", "retired_version"),)


class GenomicEdgeRow(Base):
    __tablename__ = "genomic_edges"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    family_id: Mapped[str] = mapped_column(String(64), ForeignKey("families.id", ondelete="CASCADE"), nullable=False)
    edge_type: Mapped[str] = mapped_column(String(32), nullable=False)
    parent_id: Mapped[str] = mapped_column(String(64), nullable=False)
    child_id: Mapped[str] = mapped_column(String(64), nullable=False)
    certainty: Mapped[str] = mapped_column(String(32), nullable=False, default="STATED")
    verification_method: Mapped[str | None] = mapped_column(String(64), nullable=True)
    first_version: Mapped[int] = mapped_column(Integer, nullable=False)
    retired_version: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    __table_args__ = (Index("ix_genomic_edges_fam_ver", "family_id", "first_version", "retired_version"),)


class VariantRecordRow(Base):
    __tablename__ = "variant_records"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    family_id: Mapped[str] = mapped_column(String(64), ForeignKey("families.id", ondelete="CASCADE"), nullable=False)
    individual_id: Mapped[str] = mapped_column(String(64), nullable=False)
    locus_id: Mapped[str] = mapped_column(String(128), nullable=False)
    chromosome: Mapped[str] = mapped_column(String(16), nullable=False)
    pos_start: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    pos_end: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    hgvs_c: Mapped[str | None] = mapped_column(String(256), nullable=True)
    hgvs_p: Mapped[str | None] = mapped_column(String(256), nullable=True)
    hgvs_g: Mapped[str | None] = mapped_column(String(256), nullable=True)
    gene_symbol: Mapped[str] = mapped_column(String(64), nullable=False)
    transcript: Mapped[str | None] = mapped_column(String(64), nullable=True)
    zygosity: Mapped[str] = mapped_column(String(32), nullable=False)
    vaf: Mapped[float | None] = mapped_column(Float, nullable=True)
    epistemic_state: Mapped[str] = mapped_column(String(32), nullable=False)
    unknown_subtype: Mapped[str | None] = mapped_column(String(32), nullable=True)
    assay_scope_json: Mapped[str] = mapped_column(Text, nullable=False, default="{}")
    evidence_tier: Mapped[str] = mapped_column(String(8), nullable=False, default="T1")
    evidence_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    lifted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    homology_risk: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    first_version: Mapped[int] = mapped_column(Integer, nullable=False)
    retired_version: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    __table_args__ = (Index("ix_variants_fam_ver", "family_id", "first_version", "retired_version"),)


class PhenotypeObservationRow(Base):
    __tablename__ = "phenotype_observations"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    family_id: Mapped[str] = mapped_column(String(64), ForeignKey("families.id", ondelete="CASCADE"), nullable=False)
    individual_id: Mapped[str] = mapped_column(String(64), nullable=False)
    hpo_id: Mapped[str] = mapped_column(String(32), nullable=False)
    hpo_label: Mapped[str] = mapped_column(String(256), nullable=False)
    onset_age: Mapped[float | None] = mapped_column(Float, nullable=True)
    epistemic_state: Mapped[str] = mapped_column(String(32), nullable=False, default="VERIFIED_PRESENT")
    evidence_tier: Mapped[str] = mapped_column(String(8), nullable=False, default="T2")
    evidence_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    first_version: Mapped[int] = mapped_column(Integer, nullable=False)
    retired_version: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    __table_args__ = (Index("ix_phenotypes_fam_ver", "family_id", "first_version", "retired_version"),)


class EvidenceItemRow(Base):
    __tablename__ = "evidence_items"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    family_id: Mapped[str] = mapped_column(String(64), ForeignKey("families.id", ondelete="CASCADE"), nullable=False)
    tier: Mapped[str] = mapped_column(String(8), nullable=False)
    lab_id: Mapped[str] = mapped_column(String(64), nullable=False, default="UNKNOWN")
    clia_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    assay_type: Mapped[str] = mapped_column(String(64), nullable=False)
    assay_scope_json: Mapped[str] = mapped_column(Text, nullable=False, default="{}")
    report_date: Mapped[str | None] = mapped_column(String(32), nullable=True)
    first_version: Mapped[int] = mapped_column(Integer, nullable=False)
    retired_version: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    __table_args__ = (Index("ix_evidence_fam_ver", "family_id", "first_version", "retired_version"),)


class IngestionRow(Base):
    __tablename__ = "ingestions"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    family_id: Mapped[str] = mapped_column(String(64), ForeignKey("families.id", ondelete="CASCADE"), nullable=False)
    status: Mapped[str] = mapped_column(String(24), nullable=False)
    format: Mapped[str] = mapped_column(String(32), nullable=False)
    sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    bytes_size: Mapped[int] = mapped_column(Integer, nullable=False)
    uploaded_by: Mapped[str] = mapped_column(String(64), nullable=False)
    summary_json: Mapped[str] = mapped_column(Text, nullable=False, default="{}")
    payload_enc: Mapped[str | None] = mapped_column(Text, nullable=True)
    resulting_version: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    __table_args__ = (Index("ix_ingestions_fam_sha", "family_id", "sha256"),)


class IngestionIssueRow(Base):
    __tablename__ = "ingestion_issues"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    ingestion_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("ingestions.id", ondelete="CASCADE"), nullable=False
    )
    family_id: Mapped[str] = mapped_column(String(64), nullable=False)
    severity: Mapped[str] = mapped_column(String(16), nullable=False)
    code: Mapped[str] = mapped_column(String(64), nullable=False)
    json_path: Mapped[str] = mapped_column(String(256), nullable=False, default="$")
    message: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class ConversationRow(Base):
    __tablename__ = "conversations"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    family_id: Mapped[str] = mapped_column(String(64), ForeignKey("families.id", ondelete="CASCADE"), nullable=False)
    user_id: Mapped[str] = mapped_column(String(64), nullable=False)
    role_at_creation: Mapped[str] = mapped_column(String(32), nullable=False)
    title: Mapped[str] = mapped_column(String(256), nullable=False, default="")
    archived_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    __table_args__ = (Index("ix_conversations_fam_user", "family_id", "user_id"),)


class MessageRow(Base):
    __tablename__ = "messages"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    conversation_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False
    )
    family_id: Mapped[str] = mapped_column(String(64), nullable=False)
    seq: Mapped[int] = mapped_column(Integer, nullable=False)
    author: Mapped[str] = mapped_column(String(16), nullable=False)
    run_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    content_enc: Mapped[str] = mapped_column(Text, nullable=False)
    content_hash: Mapped[str] = mapped_column(String(128), nullable=False)
    entities_json: Mapped[str] = mapped_column(Text, nullable=False, default="{}")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    __table_args__ = (UniqueConstraint("conversation_id", "seq", name="uq_message_conv_seq"),)


class SessionEntityRow(Base):
    __tablename__ = "session_entities"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    conversation_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False
    )
    family_id: Mapped[str] = mapped_column(String(64), nullable=False)
    slot_kind: Mapped[str] = mapped_column(String(32), nullable=False)
    entity_ref: Mapped[str] = mapped_column(String(128), nullable=False)
    last_turn_seq: Mapped[int] = mapped_column(Integer, nullable=False)
    salience: Mapped[float] = mapped_column(Float, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class RunRow(Base):
    __tablename__ = "runs"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    conversation_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False
    )
    family_id: Mapped[str] = mapped_column(String(64), ForeignKey("families.id", ondelete="CASCADE"), nullable=False)
    principal_id: Mapped[str] = mapped_column(String(64), nullable=False)
    role: Mapped[str] = mapped_column(String(32), nullable=False)
    intent: Mapped[str] = mapped_column(String(32), nullable=False, default="UNKNOWN")
    intent_confidence: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="queued")
    plan_hash: Mapped[str | None] = mapped_column(String(128), nullable=True)
    plan_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    ledger_version: Mapped[int] = mapped_column(Integer, nullable=False)
    idempotency_key: Mapped[str] = mapped_column(String(128), nullable=False)
    clarification_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    error_code: Mapped[str | None] = mapped_column(String(32), nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    __table_args__ = (
        UniqueConstraint("principal_id", "idempotency_key", name="uq_run_principal_idempotency"),
        Index("ix_runs_fam_status", "family_id", "status"),
    )


class RunEventRow(Base):
    __tablename__ = "run_events"

    run_id: Mapped[str] = mapped_column(String(64), ForeignKey("runs.id", ondelete="CASCADE"), primary_key=True)
    seq: Mapped[int] = mapped_column(Integer, primary_key=True)
    type: Mapped[str] = mapped_column(String(64), nullable=False)
    data_json: Mapped[str] = mapped_column(Text, nullable=False, default="{}")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class RunStepRow(Base):
    __tablename__ = "run_steps"

    run_id: Mapped[str] = mapped_column(String(64), ForeignKey("runs.id", ondelete="CASCADE"), primary_key=True)
    node_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    function_id: Mapped[str] = mapped_column(String(16), nullable=False)
    status: Mapped[str] = mapped_column(String(24), nullable=False)
    duration_ms: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    cached: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    error_code: Mapped[str | None] = mapped_column(String(32), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class AnswerRow(Base):
    __tablename__ = "answers"

    run_id: Mapped[str] = mapped_column(String(64), ForeignKey("runs.id", ondelete="CASCADE"), primary_key=True)
    family_id: Mapped[str] = mapped_column(String(64), nullable=False)
    bundle_enc: Mapped[str] = mapped_column(Text, nullable=False)
    core_enc: Mapped[str] = mapped_column(Text, nullable=False)
    bundle_hash: Mapped[str] = mapped_column(String(128), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class ClaimRow(Base):
    __tablename__ = "claims"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    run_id: Mapped[str] = mapped_column(String(64), ForeignKey("runs.id", ondelete="CASCADE"), nullable=False)
    family_id: Mapped[str] = mapped_column(String(64), nullable=False)
    kind: Mapped[str] = mapped_column(String(16), nullable=False)
    text_enc: Mapped[str] = mapped_column(Text, nullable=False)
    confidence_value: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    confidence_basis: Mapped[str] = mapped_column(Text, nullable=False, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class ClaimEvidenceRow(Base):
    __tablename__ = "claim_evidence"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    claim_id: Mapped[str] = mapped_column(String(64), ForeignKey("claims.id", ondelete="CASCADE"), nullable=False)
    family_id: Mapped[str] = mapped_column(String(64), nullable=False)
    ref_type: Mapped[str] = mapped_column(String(32), nullable=False)
    ref_id: Mapped[str] = mapped_column(String(128), nullable=False)
    ledger_version: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class GraphNodeRow(Base):
    __tablename__ = "graph_nodes"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    family_id: Mapped[str] = mapped_column(String(64), ForeignKey("families.id", ondelete="CASCADE"), nullable=False)
    ledger_version: Mapped[int] = mapped_column(Integer, nullable=False)
    node_id: Mapped[str] = mapped_column(String(128), nullable=False)
    node_type: Mapped[str] = mapped_column(String(32), nullable=False)
    attrs_json: Mapped[str] = mapped_column(Text, nullable=False, default="{}")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    __table_args__ = (Index("ix_graph_nodes_fam_ver", "family_id", "ledger_version"),)


class GraphEdgeRow(Base):
    __tablename__ = "graph_edges"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    family_id: Mapped[str] = mapped_column(String(64), ForeignKey("families.id", ondelete="CASCADE"), nullable=False)
    ledger_version: Mapped[int] = mapped_column(Integer, nullable=False)
    src: Mapped[str] = mapped_column(String(128), nullable=False)
    dst: Mapped[str] = mapped_column(String(128), nullable=False)
    edge_type: Mapped[str] = mapped_column(String(32), nullable=False)
    attrs_json: Mapped[str] = mapped_column(Text, nullable=False, default="{}")
    evidence_ref: Mapped[str | None] = mapped_column(String(128), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    __table_args__ = (Index("ix_graph_edges_fam_ver", "family_id", "ledger_version"),)


class InsightRow(Base):
    __tablename__ = "insights"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    family_id: Mapped[str] = mapped_column(String(64), ForeignKey("families.id", ondelete="CASCADE"), nullable=False)
    ledger_version: Mapped[int] = mapped_column(Integer, nullable=False)
    type: Mapped[str] = mapped_column(String(64), nullable=False)
    strength: Mapped[float] = mapped_column(Float, nullable=False)
    entities_json: Mapped[str] = mapped_column(Text, nullable=False, default="[]")
    evidence_json: Mapped[str] = mapped_column(Text, nullable=False, default="[]")
    caveats_json: Mapped[str] = mapped_column(Text, nullable=False, default="[]")
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="active")
    detector_version: Mapped[str] = mapped_column(String(16), nullable=False, default="1.0")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    __table_args__ = (Index("ix_insights_fam_status", "family_id", "status", "ledger_version"),)


class JobRow(Base):
    __tablename__ = "jobs"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    kind: Mapped[str] = mapped_column(String(64), nullable=False)
    payload_json: Mapped[str] = mapped_column(Text, nullable=False, default="{}")
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="pending")
    attempts: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    max_attempts: Mapped[int] = mapped_column(Integer, nullable=False, default=5)
    run_after: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    locked_by: Mapped[str | None] = mapped_column(String(64), nullable=True)
    locked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_error_code: Mapped[str | None] = mapped_column(String(32), nullable=True)
    dedupe_key: Mapped[str | None] = mapped_column(String(128), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    __table_args__ = (Index("ix_jobs_status_run_after", "status", "run_after"),)


class AdapterRow(Base):
    __tablename__ = "adapters"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    family_id: Mapped[str] = mapped_column(String(64), ForeignKey("families.id", ondelete="CASCADE"), nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    path: Mapped[str] = mapped_column(Text, nullable=False)
    sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    base_model_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="ready")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class CohortRow(Base):
    __tablename__ = "cohorts"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    family_ids_json: Mapped[str] = mapped_column(Text, nullable=False, default="[]")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class AuditLogRow(Base):
    __tablename__ = "audit_log"

    seq: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    prev_hash: Mapped[str] = mapped_column(String(128), nullable=False)
    hash: Mapped[str] = mapped_column(String(128), nullable=False)
    record_json: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class IdempotencyKeyRow(Base):
    __tablename__ = "idempotency_keys"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    principal_id: Mapped[str] = mapped_column(String(64), nullable=False)
    key: Mapped[str] = mapped_column(String(128), nullable=False)
    request_hash: Mapped[str] = mapped_column(String(128), nullable=False)
    run_id: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    __table_args__ = (UniqueConstraint("principal_id", "key", name="uq_idempotency_principal_key"),)
