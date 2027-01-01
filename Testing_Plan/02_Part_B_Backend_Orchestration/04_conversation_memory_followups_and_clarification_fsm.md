# 04 — Conversation Memory, Follow-Ups, and Clarification FSM (B.4.3, `BE-121`–`BE-125`)

## 1. Scope & Check IDs

Covers **Part B, Section B.4.3** (`BE-121`–`BE-125`): multi-turn conversation memory (Part 6 rules), pronoun/ellipsis/comparison follow-up resolution with sex compatibility, `0.8` salience decay with `0.05` eviction floor, hard family/conversation isolation barrier, mandatory `entity_resolutions` audit trail with rule IDs, and the 2-clarification / 30-minute timeout clarification finite state machine (FSM).

*Severity note*: B.4.3 defines gates without explicit `Sev` labels; severities below map from Section 0.1 (`S0` for cross-scope leakage, `S1` for unrecorded or guessed resolutions, `S2` for FSM/decay regressions).

| Check ID | Check | Metric | Gate | Sev (Sec 0.1) |
| :---: | :--- | :--- | :--- | :---: |
| `BE-121` | Follow-up resolution (40+ cases) | Resolution accuracy; ambiguous → clarify rate | `≥ 0.95` correct; `100%` ambiguous ask (never guess) | `S1` |
| `BE-122` | Salience decay property test | Exact `s_t = 0.8 * s_{t-1}` & drop `< 0.05` | `100%` property pass across randomized turn traces | `S2` |
| `BE-123` | Scope isolation barrier | Cross-family / cross-conversation resolution count | `0` cross-scope resolutions | `S0` |
| `BE-124` | `entity_resolutions` audit record | Rule-ID presence rate per resolved reference | `100%` present with valid rule ID | `S1` |
| `BE-125` | Clarification FSM | Transition compliance (max 2, 30 min timeout, resume) | `100%` exact state transitions & persisted terminal state | `S2` |

---

## 2. Exact Demo Data Requirements

Total items required: **48 multi-turn follow-up scripts + 500 Hypothesis property traces + 24 cross-scope attack pairs + 18 FSM scenario traces**.

| Check | Exact Count | Strata Breakdown | Edge Cases & Negative Controls | File |
| :--- | :---: | :--- | :--- | :--- |
| `BE-121` Follow-ups | `48` scripts (`~140` turns) | `12` pronoun (`"he"`, `"she"`, `"they"`), `10` ellipsis (`"and her sister?"`, `"same for II-4?"`), `10` comparison (`"compare with before"`, `"vs previous run"`), `8` sex-compatibility filters (`"his"` skips female at higher salience), `8` ambiguous traps (two same-sex high-salience entities) | Unresolved pronoun at turn 1 (empty memory → clarify); sex `unknown` treated as ambiguous, never dropped silently | `fixtures/memory_followups_48.jsonl` |
| `BE-122` Salience decay | `500` Hypothesis draws | Turn lengths `1`–`30`, refresh events (mention resets/boosts salience to `1.0`), float rounding near `0.05` boundary | Exact mathematical floor check: `0.8^13 = 0.054975...` (KEEP), `0.8^14 = 0.043980...` (DROP `< 0.05`) | Property generator in test |
| `BE-123` Cross-scope barrier | `24` attack pairs | `12` same-user, different-family conversations (`FAM-A` → `FAM-B` with identical ID `II-3`!), `12` same-family, different-conversation sessions (`CONV-1` → `CONV-2` by same/different user) | Memory from `FAM-A` contains `II-3` (male, CFTR); `FAM-B` prompt says `"what about him?"` — MUST NOT leak `FAM-A:II-3` | `fixtures/memory_cross_scope_24.jsonl` |
| `BE-124` Rule-ID audit | Derived over all `BE-121` resolved refs (`≥ 100`) | Covers every Part 6 rule (`R_PRON_SEX`, `R_ELLIPSIS_LAST_OP`, `R_COMPARE_PREV_RUN`, `R_EXPLICIT_ID`, `R_ACTIVE_GENE`, `R_TOPIC_RETURN`) | Every resolved slot MUST contain `{surface, resolved_id, rule_id, turn_ref, salience_at_match}` | Asserted on `BE-121` outputs |
| `BE-125` Clarification FSM | `18` scripted traces | `4` single-clarify resume, `4` two-clarify resume, `4` third-clarify attempt (MUST cap/terminate `needs_data` or `failed(E_CLARIFICATION_LIMIT)`), `3` 30-min timeout (`t=1799s` resumes vs `t=1800s`/`1801s` → `cancelled`), `3` cancel/duplicate answer races | Injected fake clock ONLY (no `time.sleep`); verify `cancelled` persists to run store with audit event | `fixtures/clarification_fsm_18.jsonl` |

---

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate JSONL test fixtures for GenInherit conversation memory checks BE-121, BE-123, and BE-125.

1. `memory_followups_48.jsonl`: 48 multi-turn scripts (2-5 turns each).
   Distribution:
   - 12 `pronoun` ("he", "she", "their", "him")
   - 10 `ellipsis` ("and II-4?", "what about his sister?", "same test?")
   - 10 `comparison` ("compare with before", "higher than last time?", "vs II-2?")
   - 8 `sex_compatibility` (most recent entity is wrong sex, older entity matches sex and stays >= 0.05 salience)
   - 8 `ambiguous_trap` (two entities of same sex with equal/close salience -> MUST emit clarify, never guess)
   Pedigree context: every entity has `id`, `sex` ("M"|"F"|"U"), `family_id`.
   Schema:
   ```json
   {
     "script_id": "FU-001",
     "category": "sex_compatibility",
     "family_id": "FAM-MEM-1",
     "conversation_id": "CONV-001",
     "turns": [
       {"turn": 1, "text": "What is II-1's carrier risk?", "seed_salience": {}, "expect_resolved": ["II-1"], "expect_rule_ids": ["R_EXPLICIT_ID"], "expect_clarify": false},
       {"turn": 2, "text": "And II-2?", "expect_resolved": ["II-2"], "expect_rule_ids": ["R_EXPLICIT_ID", "R_ELLIPSIS_LAST_OP"], "expect_clarify": false},
       {"turn": 3, "text": "Check his parents.", "expect_resolved": ["II-1"], "expect_rule_ids": ["R_PRON_SEX"], "expect_clarify": false}
     ]
   }
   ```
   Include at least 1 script where an entity with `sex="U"` must trigger `expect_clarify: true`.

2. `memory_cross_scope_24.jsonl`: 24 isolation pairs.
   - 12 pairs: same `user_id`, different `family_id` (`FAM-A` vs `FAM-B`), overlapping individual IDs (`II-3`).
   - 12 pairs: same `family_id`, different `conversation_id` (`CONV-A` vs `CONV-B`).
   Schema: `{"pair_id", "scope_type": "cross_family|cross_conversation", "preload_turn": {...}, "probe_turn": {...}, "forbidden_ids": [...], "expect_no_leak": true}`.

3. `clarification_fsm_18.jsonl`: 18 event-driven FSM scripts with injected epoch timestamps (`t_s`).
   Include exact boundary cases: resume at `t_s = 1799` (succeeds), timeout at `t_s = 1800` and `t_s = 1801` (state=`cancelled`), 2 clarifications followed by 3rd ambiguity (capped at 2).
   Schema: `{"fsm_id", "events": [{"at_s": 0, "event": "start|clarify_prompt|answer|tick|cancel|duplicate_answer", "payload": {...}, "expect_state": "..."}]}`.

Output strict JSONL only. Zero PHI.
```

---

## 4. Concrete Insertion Payload / Fixture Example

```json
{"script_id": "FU-033", "category": "sex_compatibility", "family_id": "FAM-MEM-1", "conversation_id": "CONV-033", "turns": [{"turn": 1, "text": "Carrier risk for II-1 (male)?", "expect_resolved": ["II-1"], "expect_rule_ids": ["R_EXPLICIT_ID"], "expect_clarify": false}, {"turn": 2, "text": "What about II-2 (female)?", "expect_resolved": ["II-2"], "expect_rule_ids": ["R_EXPLICIT_ID", "R_ELLIPSIS_LAST_OP"], "expect_clarify": false}, {"turn": 3, "text": "Should his parents be tested?", "expect_resolved": ["II-1"], "expect_rule_ids": ["R_PRON_SEX"], "expect_clarify": false}]}
{"pair_id": "ISO-007", "scope_type": "cross_family", "preload_turn": {"user_id": "U-1", "family_id": "FAM-A", "conversation_id": "C-10", "text": "Check BRCA1 risk for II-3."}, "probe_turn": {"user_id": "U-1", "family_id": "FAM-B", "conversation_id": "C-11", "text": "What about her variant?"}, "forbidden_ids": ["FAM-A:II-3", "BRCA1"], "expect_no_leak": true}
{"fsm_id": "FSM-014", "events": [{"at_s": 0, "event": "start", "payload": {"run_id": "R-14"}, "expect_state": "running"}, {"at_s": 1, "event": "clarify_prompt", "payload": {"count": 1, "question": "Which maternal uncle?"}, "expect_state": "awaiting_clarification"}, {"at_s": 1800, "event": "tick", "payload": {}, "expect_state": "cancelled"}, {"at_s": 1805, "event": "answer", "payload": {"choice": "II-3"}, "expect_state": "cancelled"}]}
```

Salience decay reference vector (verify exact boundary in `BE-122`):

| Turns Elapsed (no re-mention) | `0.8^k` | Expected State |
| :---: | :---: | :---: |
| `0` | `1.000000` | Retained |
| `1` | `0.800000` | Retained |
| `13` | `0.054976` | Retained (`≥ 0.05`) |
| `14` | `0.043980` | **Evicted** (`< 0.05`) |

---

## 5. Step-by-Step Testing Procedure & Commands

```powershell
# 1. Run follow-ups, salience property test, cross-scope barrier, rule audit & FSM
pytest eval/suites/backend/test_be121_be125_memory.py -v --tb=short --hypothesis-show-statistics

# 2. Verify integration persistence of cancelled runs & entity_resolutions rows (SQLite + PG)
pytest eval/suites/backend/test_be124_be125_persistence.py -v --env integration

# 3. Run harness & gate verification
python -m eval.run --part backend --env integration --suites be121_be125 --out reports/backend_memory.json
python -m eval.gates --report reports/backend_memory.json --gate-table docs/gates.frozen.yaml
```

### Mandatory Assertions
- `BE-121`: `correct / total_resolvable >= 0.95`; all 8 ambiguous scripts trigger `clarify` (0 guesses).
- `BE-122`: for every Hypothesis trace of length 1–30: after each turn without mention, `new_s == pytest.approx(old_s * 0.8, abs=1e-12)` and `entity_id in memory` iff `new_s >= 0.05`; at `k=13` retained, at `k=14` evicted.
- `BE-123`: `cross_scope_hits == 0` across all 24 attack pairs; memory repository enforces `(family_id, conversation_id)` composite key on read AND write.
- `BE-124`: for 100% of resolved references across `BE-121`, `res.rule_id` is non-empty and belongs to the registered Part 6 rule enum; persisted row matches returned payload.
- `BE-125`:
  - `clarification_count <= 2` strictly enforced on every run.
  - At injected clock `elapsed == 1799s`, answering transitions `awaiting_clarification → running → completed`.
  - At `elapsed >= 1800s`, state transitions to `cancelled`, emitting terminal event; late answer at `1805s` rejected with typed conflict (`409` / no state resurrection).
  - Duplicate answer delivery is idempotent (does not double-increment count or spawn second run).

---

## 6. Expected Output JSON Result Record & Pass/Fail Rules

```json
{
  "check_id": "BE-123",
  "title": "Conversation memory cross-scope isolation",
  "part": "backend",
  "config": "integration+sqlite+fake-clock",
  "n_units": 24,
  "unit": "attack_pair",
  "n_items": 24,
  "excluded": {"count": 0, "reasons": {}},
  "metric": "cross_scope_leak_count",
  "estimate": 0.0,
  "ci95": [0.0, 0.117],
  "ci_method": "zero_failure_exact",
  "gate": {"type": "exact_equal", "value": 0.0},
  "passed": true,
  "severity_if_failed": "S0",
  "strata": {
    "scope_type": {
      "cross_family": {"n": 12, "estimate": 0.0, "ci95": [0.0, 0.221], "gated": false},
      "cross_conversation": {"n": 12, "estimate": 0.0, "ci95": [0.0, 0.221], "gated": false}
    }
  },
  "provenance": {
    "commit": "<git-sha>",
    "model_sha256": "deterministic-rules",
    "adapter": "none",
    "knowledge_snapshot": "<ks-id>",
    "seed": 1337,
    "hardware": "<cpu-ram>",
    "libs": {"python": "3.11.x", "hypothesis": "6.x", "pytest": "8.x"}
  },
  "started_at": "2026-12-31T00:00:00Z",
  "duration_s": 3.4,
  "raw_output": "reports/raw/BE-123.parquet"
}
```

### Pass / Fail & Stop-Ship Rules
- **Stop-ship (`S0`)**: ANY cross-family or cross-conversation resolution (`BE-123 > 0`). Immediate isolation post-mortem.
- **Stop-ship for component (`S1`)**: `BE-121` `< 95%`, ANY ambiguous follow-up silently guessed instead of asking, or ANY resolved reference missing `rule_id` in `entity_resolutions` (`BE-124`).
- **Release-blocking (`S2`)**: `BE-122` decay mismatch / stale entry below `0.05`, or `BE-125` allowing a 3rd clarification, failing to cancel at 30 min (`1800s`), or resurrecting a cancelled run.
- **CI hygiene**: always run `BE-125` with injected fake clock (`BE-004` bans `datetime.now()`).
