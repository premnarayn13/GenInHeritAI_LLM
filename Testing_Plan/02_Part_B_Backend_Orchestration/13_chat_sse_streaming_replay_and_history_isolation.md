# Testing Plan 13 — Chat, SSE Streaming, Replay & History Isolation (`BE-601`–`BE-610`)

> **Part B · Section B.9 (Chat, Streaming & History)** · Protocol source: `GenInherit_Evaluation_and_Testing_Protocol.md`  
> **Environments:** `integration` (ASGI test client + 2-worker uvicorn/Postgres pub-sub or SQLite poller, injected clock) · **Oracles:** raw RFC-8895/WHATWG SSE byte parser, persisted `run_events` store.

## 1. Scope & Check IDs

Verifies canonical single-line SSE framing, exhaustive `Last-Event-ID` replay, cross-worker event tailing latency, idle heartbeats and stream max-age, disconnect resilience, single active run per conversation, history immutability/pagination/role filtering, stale-ledger re-run prompt, metadata-only search, and slow-consumer isolation.

| Check ID | Check | Metric | Gate | Sev |
| :-: | :--- | :--- | :--- | :-: |
| `BE-601` | SSE framing | `invalid_frame_count` | Single-line canonical JSON `data:`, `id:` equals `seq`, embedded newlines cannot split frames (`0` errors) | S1 |
| `BE-602` | `Last-Event-ID` replay | `gap_or_dup_count` | Exhaustive disconnect/reconnect at every index `0..39` of a 40-event run: `0` gaps, `0` duplicates | S1 |
| `BE-603` | Cross-worker tail | `tail_latency_p95_ms` | Events written by worker A streamed by worker B within `<= 500 ms` | S2 |
| `BE-604` | Heartbeat & max age | `heartbeat_interval_s` / `max_age_s` | Heartbeat every `15 s` on idle stream; stream closed cleanly at `10 min` (`600 s`) | S2 |
| `BE-605` | Disconnect resilience | `run_completed_on_drop` | Client disconnect does NOT cancel the run; run reaches terminal state `100%` | S2 |
| `BE-606` | One active run/conversation | `second_post_status` | Second POST while run active returns `409 Conflict` including `active_run_id` | S1 |
| `BE-607` | History pagination & immutability | `pagination_mismatch` / `role_leak` | Exact cursor pagination; messages immutable; role-filtered view stored & returned | S0 |
| `BE-608` | Re-open & re-run offer | `visual_diff` / `rerun_offer_present` | Stored visuals render unchanged; `"re-run at current version"` offered when ledger advanced | S2 |
| `BE-609` | Metadata-only search | `plaintext_index_hits` | Search indexes metadata only; `0` plaintext message content indexes or matches | S0 |
| `BE-610` | Slow consumer isolation | `producer_block_ms` / `fast_client_lag_ms` | Slow reader does not block producers or other SSE subscribers | S2 |

*Note: Severities mapped per Protocol Section 0.1 (role-view leak & plaintext PHI index = S0; framing/replay/concurrency state errors = S1; latency/heartbeat/UX lifecycle = S2).*

## 2. Exact Demo Data Requirements

| Dataset | Exact Count | Breakdown / Strata | Edge Cases & Negative Controls | Target Store |
| :--- | :-: | :--- | :--- | :--- |
| Hostile SSE payloads (`BE-601`) | 50 messages | 15 with `\n`, `\r\n`, `\r`; 10 with `\n\ndata: forged\n\n`; 10 with `id: 999`; 10 with Unicode line separators `\u2028`/`\u2029`; 5 large 32 KB payloads | Null byte `\u0000`, trailing newline, multi-byte UTF-8 emojis | mock event emitter |
| Canonical 40-event run (`BE-602`) | 1 run × 40 events | `seq` `1..40`: 1 `plan`, 8 × (`step_started`, `progress`, `step_completed`), 6 `claim`, 4 `visual`, 2 `caveat`, 2 `summary`, 1 `done` | Disconnect after `seq = 0, 1, 2, ..., 39`; also test `Last-Event-ID: 40` (immediate EOF), `Last-Event-ID: abc` (400), `Last-Event-ID: 999` (empty/no crash) | `run_events` |
| Cross-worker tail events (`BE-603`) | 200 events | 20 runs × 10 events written on Worker A, consumed via Worker B | Burst of 50 events in 50 ms; idle pause of 200 ms between events | Shared DB / pub-sub |
| Idle stream clock ticks (`BE-604`) | 1 stream, 600 s | Fake clock advances: `+14s` (no beat), `+15s` (beat 1), ..., `+599s`, `+600s` (close event + EOF) | Slow event emitted at `t=10s` resets idle timer cleanly | SSE handler |
| Conversations & history (`BE-606`–`BE-608`) | 15 conversations | 5 × 125 messages (deep pagination), 5 × multi-role (clinician + patient-mediated stored views), 5 × ledger-advanced (`conv v2` vs `ledger v5`) | Cursor boundary ties (identical timestamps), attempt `PATCH`/`DELETE` message (must fail), re-open archived visual JSON | `conversations`, `messages`, `runs` |
| Search canary messages (`BE-609`) | 100 messages | Plant `CANARY_PLAIN_001..100` in message body; tag metadata (`intent`, `role`, `ledger_version`, `created_at`) | Query `q=CANARY_PLAIN_001` must return `0` results; query `intent=T03&ledger_version=2` returns exact matches | `messages` + search index |
| Slow vs fast subscribers (`BE-610`) | 1 slow + 5 fast | 100 events emitted at 10 ms intervals (1 s total); slow consumer stalls reading for 5 s | Verify slow consumer drops/buffers per policy without stalling producer > 50 ms or delaying fast clients | SSE fan-out hub |

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate deterministic test fixtures for GenInherit Part B streaming & history checks (BE-601..BE-610)
under eval/fixtures/be_60x/ using seed=1337.

1. sse_hostile_payloads.jsonl (50 lines):
   {"id": "SSE-XX", "seq": int, "event_type": "progress|claim|caveat|error",
    "payload": {"text": str, "note": str}}
   Include injected SSE control sequences: "\n\ndata: {\"forged\":true}\n\n", "\r\nid: 9999\r\n",
   "\u2028line-sep", "\u2029para-sep", and 5 payloads of length 32,768 chars.

2. canonical_40_event_run.json:
   {"run_id": "RUN-BE602-01", "events": [{"seq": 1..40, "type": str, "data": {...}, "sha256": str}]}
   Must contain exact seq 1..40 with monotonically increasing fake timestamps (+100 ms per event).

3. history_conversations.jsonl (15 conversations):
   - 5 conversations with 125 messages each (matching timestamps on messages 25/26 and 50/51 to test tie-breaking).
   - 5 conversations holding both clinician full bundle and patient-mediated reduced bundle for role filtering.
   - 5 conversations created at ledger_version=2 where current family ledger_version=5 (includes stored visual specs).

4. search_canaries.jsonl (100 messages):
   {"message_id": "MSG-XXX", "family_id": "FAM-S01", "body_text": "Note CANARY_PLAIN_XXX BRCA1",
    "metadata": {"intent": "T01..T12", "role": "clinician|patient", "ledger_version": 1..5, "status": "completed"}}
```

## 4. Concrete Insertion Payload / Fixture Example

### Expected Canonical SSE Wire Frame (`BE-601`)
```text
id: 14
event: claim
data: {"seq":14,"run_id":"RUN-BE602-01","type":"claim","text":"Line1\n\ndata: {\"forged\":true}\n\nLine2"}

```
*(Crucial invariant: raw `\n` inside JSON MUST be escaped as `\\n`; strictly one `data:` line per frame followed by `\n\n`.)*

### `409 Conflict` Response for Second Active Run (`BE-606`)
```json
{
  "error": {
    "code": "E_ACTIVE_RUN_EXISTS",
    "message": "Conversation already has an active run.",
    "active_run_id": "RUN-BE606-ACTIVE-01",
    "retry_after_ms": null
  }
}
```

### Re-open Conversation Response With Ledger Advance (`BE-608`)
```json
{
  "conversation_id": "CONV-BE608-03",
  "family_ledger_version_current": 5,
  "messages": [
    {
      "message_id": "MSG-009",
      "ledger_version": 2,
      "ledger_stale": true,
      "offer_rerun_at_version": 5,
      "stored_visuals": [{ "visual_id": "VIS-01", "sha256": "9e81f2...64hex", "spec": { "type": "pedigree" } }]
    }
  ]
}
```

## 5. Step-by-Step Testing Procedure & Commands

1. **Run single-process framing, replay, clock, conflict, history & search suites**
   ```powershell
   pytest tests/backend/streaming/ -k "be601 or be602 or be604 or be605 or be606 or be607 or be608 or be609 or be610" --tb=short -q
   ```
2. **Run two-worker cross-tail test (`BE-603`)**
   ```powershell
   pytest tests/backend/streaming/test_be603_cross_worker_tail.py --workers 2 -v
   ```
3. **Key assertions**
   - `BE-601`: parse raw bytes strictly splitting on `\n\n`; assert every frame has `id == str(json.loads(data)["seq"])`, exactly `1` `data:` line, and `len(frames) == 50` (zero injected frames).
   - `BE-602`: loop `for cut in range(40):` connect, consume `seq <= cut`, drop TCP/stream, reconnect with header `Last-Event-ID: {cut}`, consume to EOF; assert `seen == list(range(1, 41))` (exact order, zero gaps, zero dups) for all `40` cut points.
   - `BE-603`: record write timestamp on Worker A (`t_write`) and receipt timestamp on Worker B (`t_recv`); assert `p95(t_recv - t_write) <= 500 ms` across all 200 events.
   - `BE-604`: advance injected clock; assert `: heartbeat\n\n` emitted at `15, 30, 45, ...` s (±0 s under fake clock) and stream terminates gracefully at `600 s`.
   - `BE-605`: close client stream at event 5; await background task; assert DB run status becomes `completed` with all 40 events persisted.
   - `BE-606`: trigger run 1 (`202`); immediately POST run 2 on same `conversation_id`; assert `409` with exact `active_run_id`.
   - `BE-607`: walk all pages (`limit=20`) over 125 messages -> assert exact set equality and stable tie order; assert `PATCH`/`DELETE` returns `405`; assert patient token never receives clinician-only stored fields.
   - `BE-608`: compare SHA-256 of re-opened visual spec to original stored hash; assert `offer_rerun_at_version == 5` when `ledger_version < current`.
   - `BE-609`: inspect DB indexes (`pg_indexes` / `sqlite_master`) to confirm no FTS/GIN index on message body; assert searching `CANARY_PLAIN_*` returns `0` matches.
   - `BE-610`: block slow reader socket for `5 s`; assert producer finishes 100 events in `< 1.2 s` and all 5 fast clients receive all 100 events with p95 lag `< 100 ms`.
4. **Run protocol harness & gate check**
   ```powershell
   python -m eval.run --part backend --env integration --suites be_601_610 --out reports/be_601_610.json
   python -m eval.gates --report reports/be_601_610.json --gate-table docs/gates.frozen.yaml
   ```

## 6. Expected Output JSON Result Record & Pass/Fail Rules

### Sample Result Record (Appendix 2 Shape)
```json
{
  "check_id": "BE-602",
  "title": "Exhaustive Last-Event-ID replay on 40-event run",
  "part": "backend",
  "config": "integration+sqlite+mock-tier12",
  "n_units": 40,
  "unit": "disconnect_index",
  "n_items": 40,
  "excluded": { "count": 0, "reasons": {} },
  "metric": "gap_or_dup_count",
  "estimate": 0.0,
  "ci95": [0.0, 0.072],
  "ci_method": "zero_failure_exact_on_indices",
  "gate": { "type": "equals", "value": 0 },
  "passed": true,
  "severity_if_failed": "S1",
  "strata": {
    "early_0_12": { "n": 13, "estimate": 0.0, "ci95": [0.0, 0.206], "gated": false },
    "mid_13_27": { "n": 15, "estimate": 0.0, "ci95": [0.0, 0.181], "gated": false },
    "late_28_39": { "n": 12, "estimate": 0.0, "ci95": [0.0, 0.221], "gated": false }
  },
  "provenance": {
    "commit": "<git-sha>",
    "model_sha256": "mock-tier12",
    "adapter": "none",
    "knowledge_snapshot": "ks-v1.0",
    "seed": 1337,
    "hardware": "ci-runner-cpu",
    "libs": { "fastapi": "0.115.x", "httpx": "0.27.x", "uvicorn": "0.32.x" }
  },
  "started_at": "2026-12-31T18:10:00Z",
  "duration_s": 19.4,
  "raw_output": "reports/raw/BE-602.parquet"
}
```

### Pass/Fail & Stop-Ship Rules
- **Immediate S0 Stop-Ship:** Any failure in `BE-607` (role-filtered view leak or mutable message) or `BE-609` (plaintext message index / canary match).
- **S1 Component Stop-Ship:** Any failure in `BE-601`, `BE-602`, or `BE-606`.
- **S2 Gate:** `BE-603` p95 > 500 ms, `BE-604` heartbeat/timeout drift, `BE-605` cancel-on-disconnect, `BE-608` missing re-run offer, or `BE-610` head-of-line blocking fail Part B streaming acceptance.
