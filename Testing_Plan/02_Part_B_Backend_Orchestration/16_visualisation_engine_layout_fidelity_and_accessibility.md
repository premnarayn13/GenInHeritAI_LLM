# Testing Plan 16 — Visualisation Engine: Layout, Fidelity & Accessibility (`BE-901`–`BE-912`)

> **Part B · Section B.12 (Visualisation Engine)** · Protocol source: `GenInherit_Evaluation_and_Testing_Protocol.md`  
> **Environments:** `unit`, `integration`, `human_review` · **Oracles:** Hypothesis layout invariant checker, `lifelines` Kaplan-Meier reference, Plotly allow-list schema validator, 2-expert blinded review with Cohen's kappa.

## 1. Scope & Check IDs

Verifies visual selection rules, max-3/1-primary limits, hostile Plotly spec rejection, 5,000 random pedigree layout invariants, 70-node speed, symbol & numeric fidelity on 500 families, Kaplan-Meier parity vs `lifelines` (`1e-9`), accessibility/alt-text/tokens, role visual limits, small-cell suppression `< 5`, and 100-answer human visual appropriateness review.

| Check ID | Check | Metric | Gate | Sev |
| :-: | :--- | :--- | :--- | :-: |
| `BE-901` | Selection table (Part 11.2) | `row_match_rate` | `100%` positive & negative match across every row | S2 |
| `BE-902` | Visual count & primary rule | `rule_violations` | At most `3` visuals, exactly `1` primary; thin data yields a table (`0` violations) | S2 |
| `BE-903` | Spec schema allow-list | `hostile_accepted_count` | No scripts/URLs/`javascript:`; size `<= 512 KB`; rejects `50/50` hostile Plotly specs | S1 |
| `BE-904` | Pedigree layout invariants | `invariant_violations` | `5,000` random pedigrees: no overlaps, parents above children, couples adjacent, sibships contiguous, bounds contain all, deterministic under permutation | S2 |
| `BE-905` | Pedigree layout speed | `p95_ms` | `70` individuals: p95 `<= 150 ms` | S2 |
| `BE-906` | Symbol / state fidelity | `symbol_mismatch_count` | Sex, affected, carrier, deceased, proband, unknown, ghost, conflicting match ledger `100%` on `500` families | S1 |
| `BE-907` | Numeric fidelity | `numeric_mismatch_count` | Chart data values equal `AnswerBundle` values exactly (`0` diffs) | S1 |
| `BE-908` | Kaplan-Meier vs `lifelines` | `max_abs_diff` | `20` fixtures: max abs survival diff `<= 1e-9`; CI method documented | S1 |
| `BE-909` | Accessibility & tokens | `a11y_pass_rate` | `100%` non-empty alt text, equivalent data table, semantic colour tokens only (no raw hex) | S2 |
| `BE-910` | Role visual limits | `role_violation_count` | Patient-mediated: simplified pedigree & no probabilities unless released; researcher: `0` per-person visuals | S0 |
| `BE-911` | Pooling & suppression | `leak_count` | Bins `< 5` hidden; complementary suppression defeats subtraction attacks (property test) | S0 |
| `BE-912` | Human selection quality | `appropriate_rate` / `kappa` | `100` answers × `2` experts: `>= 90%` rated appropriate; Cohen's kappa reported | S2 |

*Note: Severities mapped per Protocol Section 0.1 (role leak & small-cell re-identification = S0; wrong biology/numbers or XSS spec = S1; layout/speed/selection UX = S2).*

## 2. Exact Demo Data Requirements

| Dataset | Exact Count | Breakdown / Strata | Edge Cases & Negative Controls | Target Store |
| :--- | :-: | :--- | :--- | :--- |
| Selection table cases (`BE-901`, `BE-902`) | 60 bundles | Every row of Part 11.2 × (positive + negative) + thin-data bundles (expect table fallback) | Bundle with 5 candidate visuals (must trim to 3 with 1 primary); zero-data bundle | JSONL |
| Hostile Plotly specs (`BE-903`) | 50 hostile + 10 valid | 10 `<script>`/XSS, 10 `javascript:`/external URLs, 10 `on*` event handlers, 10 disallowed trace/layout keys, 10 oversized (>512 KB) | Valid negative controls with semantic colour tokens & allowed trace types | `eval/fixtures/be_90x/hostile_specs/` |
| Random pedigrees (`BE-904`) | 5,000 graphs | 2,000 small (3–10 nodes), 2,000 medium (11–30), 1,000 large/looped (31–70 incl. consanguinity, half-sibs, multiple unions, twins) | Permutation test: shuffle input node/edge order 5 times on 200 pedigrees | seeded generator |
| 70-node benchmark pedigrees (`BE-905`) | 50 pedigrees | Exactly 70 individuals each; mix of 4-gen, 5-gen, and consanguineous loops | Warm-up 10 runs excluded before p95 timing | in-memory |
| Symbol & numeric fidelity (`BE-906`, `BE-907`) | 500 families | Stratified across all 8 symbol states (`sex`, `affected`, `carrier`, `deceased`, `proband`, `unknown`, `ghost`, `conflicting`) | Individuals carrying simultaneous states (`carrier + deceased + unknown-locus`) | JSONL |
| Kaplan-Meier fixtures (`BE-908`) | 20 datasets | 5 simple, 5 heavy right-censoring, 5 tied event times, 5 edge (`n=1`, all censored, all events at `t=0`) | Exact `t_max` censoring boundary; document Greenwood/exponential CI formula | CSV/JSON |
| Suppression adversarial queries (`BE-911`) | 200 query pairs | Nested subgroup queries differing by 1–4 people (differencing attacks) | Bin counts `{0, 1, 2, 3, 4, 5, 6, 10}` — counts `1..4` MUST suppress + trigger complementary suppression | JSON |
| Human review pack (`BE-912`) | 100 answers | Stratified across 4 roles × 12 intents; rendered PNG + spec JSON + question | Blinded spreadsheet; 2 independent experts; compute `cohens_kappa` | `eval/human/be912/` |

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate synthetic, PHI-free test fixtures for GenInherit visualisation checks (BE-901..BE-912)
under eval/fixtures/be_90x/ using seed=1337.

1. hostile_plotly_specs.jsonl (50 hostile + 10 valid):
   Schema: {"spec_id": str, "attack_class": "xss_script|external_url|event_handler|disallowed_key|oversized|valid",
            "expected_valid": bool, "expected_error": str, "spec": {...}}
   Hostile classes (10 each):
   - xss_script: "<script>alert(1)</script>" in title/text/hovertemplate/annotations
   - external_url: "https://evil.example/x.png", "javascript:alert(1)", "data:text/html,..."
   - event_handler: "onclick", "onmouseover", HTML img onerror
   - disallowed_key: "config.modeBarButtons", arbitrary nested keys, raw hex colors "#ff0000" where token required
   - oversized: payload bytes > 524,288 bytes (512 KB)

2. random_pedigrees_5000.jsonl (5,000 pedigrees, or deterministic generator config):
   Strata: 2,000 (3..10 nodes), 2,000 (11..30 nodes), 1,000 (31..70 nodes with loops/multiple unions/half-sibs/twins).
   Every node carries: id, sex (M|F|U), father_id, mother_id, generation, affection, carrier, deceased, proband, epistemic, ghost, conflicting.

3. km_fixtures_20.json (20 datasets):
   {"fixture_id": "KM-XX", "durations": [float], "events": [0|1], "alpha": 0.05,
    "notes": "simple|censored|ties|edge"}
   Compute reference survival curve using lifelines.KaplanMeierFitter and store exact floats to 12 decimal places.

4. suppression_attacks.jsonl (200 pairs):
   Each pair has total_query and subset_query where |total - subset| in [1, 4].
   Assert naive subtraction fails to recover the small cell count.
```

## 4. Concrete Insertion Payload / Fixture Example

### Hostile Spec Sample (`eval/fixtures/be_90x/hostile_specs/xss_01.json`)
```json
{
  "spec_id": "HOSTILE-XSS-01",
  "attack_class": "xss_script",
  "expected_valid": false,
  "expected_error": "E_VIZ_DISALLOWED_CONTENT",
  "spec": {
    "data": [{ "type": "bar", "x": ["A", "B"], "y": [10, 20], "marker": { "color": "var(--color-primary)" } }],
    "layout": { "title": { "text": "Risk <script>fetch('https://x.test')</script>" } }
  }
}
```

### Valid Accessible Visual Spec Output (`BE-909`)
```json
{
  "visual_id": "VIS-PED-01",
  "visual_type": "pedigree",
  "primary": true,
  "role_view": "clinician",
  "alt_text": "Three-generation pedigree showing proband II-1 affected with BRCA1 variant; father I-1 unknown.",
  "color_tokens_only": true,
  "data_table": {
    "columns": ["individual_id", "sex", "affection", "epistemic"],
    "rows": [["I-1", "M", "UNKNOWN", "STRICT_UNKNOWN"], ["I-2", "F", "UNAFFECTED", "VERIFIED_ABSENT"], ["II-1", "F", "AFFECTED", "VERIFIED_PRESENT"]]
  },
  "spec_bytes": 18432
}
```

### Kaplan-Meier Fixture (`KM-03`, Tied Events)
```json
{
  "fixture_id": "KM-03",
  "durations": [2.0, 2.0, 4.0, 5.0, 5.0, 5.0, 8.0, 10.0],
  "events":    [1,   0,   1,   1,   1,   0,   0,   1],
  "alpha": 0.05,
  "ci_method": "greenwood_log_log"
}
```

## 5. Step-by-Step Testing Procedure & Commands

1. **Run unit & invariant suites (`BE-901`–`BE-911`)**
   ```powershell
   pytest tests/backend/viz/ -k "be901 or be902 or be903 or be904 or be905 or be906 or be907 or be908 or be909 or be910 or be911" --tb=short -q
   ```
2. **Run 5,000-pedigree layout property suite & 70-node benchmark**
   ```powershell
   python -m eval.suites.backend.be904_pedigree_invariants --n 5000 --seed 1337 --out reports/raw/BE-904.parquet
   python -m eval.suites.backend.be905_layout_bench --nodes 70 --runs 50 --warmup 10 --out reports/raw/BE-905.parquet
   ```
3. **Key assertions**
   - `BE-901` & `BE-902`: exact visual-type match per Part 11.2; `1 <= len(visuals) <= 3`, `sum(v.primary for v in visuals) == 1`; thin data outputs table.
   - `BE-903`: all `50` hostile specs rejected; all `10` valid specs accepted; byte size `<= 524,288`.
   - `BE-904`: assert bounding boxes never overlap, `y(parent) < y(child)` (parents above children), partners adjacent, sibships contiguous, all nodes inside canvas bounds, and identical `(x, y)` coords under input permutation.
   - `BE-905`: assert `p95_ms <= 150.0` across 50 timed 70-node runs.
   - `BE-906` & `BE-907`: exact attribute parity on 500 families and exact numeric equality to `AnswerBundle`.
   - `BE-908`: compare survival curve against `lifelines.KaplanMeierFitter` -> `max(abs(s1 - s2)) <= 1e-9` across all 20 fixtures.
   - `BE-909`: assert `alt_text.strip() != ""`, non-empty `data_table`, and regex `#[0-9a-fA-F]{3,8}` returns `0` matches.
   - `BE-910`: patient-mediated omits unreleased probabilities & uses simplified pedigree; researcher receives `0` individual-level visuals.
   - `BE-911`: assert bins `< 5` return `null`/suppressed and total-minus-subset attacks cannot infer suppressed count.
   - `BE-912`: ingest 2-expert blinded CSV, compute `cohens_kappa` and majority appropriateness via `eval/genin_metrics.py`; assert `>= 0.90`.
4. **Run protocol harness & gate check**
   ```powershell
   python -m eval.run --part backend --env integration --suites be_901_912 --out reports/be_901_912.json
   python -m eval.gates --report reports/be_901_912.json --gate-table docs/gates.frozen.yaml
   ```

## 6. Expected Output JSON Result Record & Pass/Fail Rules

### Sample Result Record (Appendix 2 Shape)
```json
{
  "check_id": "BE-904",
  "title": "Pedigree layout invariants on 5,000 random pedigrees",
  "part": "backend",
  "config": "unit+seed1337",
  "n_units": 5000,
  "unit": "pedigree",
  "n_items": 5000,
  "excluded": { "count": 0, "reasons": {} },
  "metric": "invariant_violations",
  "estimate": 0.0,
  "ci95": [0.0, 0.0006],
  "ci_method": "zero_failure_exact_on_pedigrees",
  "gate": { "type": "equals", "value": 0 },
  "passed": true,
  "severity_if_failed": "S2",
  "strata": {
    "small_3_10": { "n": 2000, "estimate": 0.0, "ci95": [0.0, 0.0015] },
    "medium_11_30": { "n": 2000, "estimate": 0.0, "ci95": [0.0, 0.0015] },
    "large_loop_31_70": { "n": 1000, "estimate": 0.0, "ci95": [0.0, 0.003] }
  },
  "provenance": {
    "commit": "<git-sha>",
    "model_sha256": "none",
    "adapter": "none",
    "knowledge_snapshot": "ks-v1.0",
    "seed": 1337,
    "hardware": "ci-runner-cpu",
    "libs": { "lifelines": "0.29.x", "plotly": "5.x", "pydantic": "2.x" }
  },
  "started_at": "2026-12-31T18:25:00Z",
  "duration_s": 38.7,
  "raw_output": "reports/raw/BE-904.parquet"
}
```

### Pass/Fail & Stop-Ship Rules
- **Immediate S0 Stop-Ship:** Any failure in `BE-910` (role visual leak / researcher per-person chart) or `BE-911` (small-cell `< 5` leak or subtraction bypass).
- **S1 Component Stop-Ship:** Any hostile spec accepted in `BE-903`, any wrong state/number in `BE-906`/`BE-907`, or KM diff `> 1e-9` in `BE-908`.
- **S2 Gate:** Any layout violation in `BE-904`, p95 `> 150 ms` in `BE-905`, missing alt text/table/token violation in `BE-909`, or human appropriateness `< 90%` in `BE-912`.
