"""Prometheus metrics registry (Part 17)."""

from __future__ import annotations

from prometheus_client import Counter, Gauge, Histogram, generate_latest

RUNS_TOTAL = Counter("runs_total", "Total completed or failed runs", ["intent", "role", "status"])
RUN_DURATION_SECONDS = Histogram("run_duration_seconds", "End-to-end run duration in seconds")
STEP_DURATION_SECONDS = Histogram("step_duration_seconds", "Step execution duration", ["function_id", "op"])
STEP_FAILURES_TOTAL = Counter("step_failures_total", "Step failure counts", ["function_id", "error_code"])
CACHE_HITS_TOTAL = Counter("cache_hits_total", "Total cache hits across runs")
BREAKER_STATE = Gauge("breaker_state", "Circuit breaker state (0=CLOSED,1=HALF_OPEN,2=OPEN)", ["client"])
SSE_CONNECTIONS = Gauge("sse_connections", "Active SSE stream connections")
JOBS_TOTAL = Counter("jobs_total", "Background jobs processed", ["kind", "status"])
DB_POOL_IN_USE = Gauge("db_pool_in_use", "SQLAlchemy connection pool connections checked out")
PLAN_SIZE = Histogram("plan_size", "Selected non-prerequisite steps per plan", buckets=(1, 3, 5, 6, 7, 8, 10, 12))
NARRATOR_REJECTIONS_TOTAL = Counter("narrator_rejections_total", "Narrator validation rejections")


def render_prometheus_metrics() -> bytes:
    """Return latest Prometheus text exposition payload."""
    data: bytes = generate_latest()
    return data
