# Testing Plan 15 — Pattern Detectors, Graph, Provenance & What-If (`BE-801`–`BE-810`)

> **Part B · Section B.11 (Relationship & Pattern Layer)** · Protocol source: `GenInherit_Evaluation_and_Testing_Protocol.md`  
> **Environments:** `unit`, `integration` (SQLite + PostgreSQL, mock job queue) · **Oracles:** synthetic truth layer, Monte Carlo null simulator, independent `networkx` shortest-path reference, table row-count snapshotter.

## 1. Scope & Check IDs

Verifies all 16 pattern detectors (`P01`–`P16`: 11 deterministic, 5 statistical), minimum-unit guards, evidence completeness at ledger versions, stale/recompute lifecycle, graph construction & caps, provenance trees, `networkx`-verified explain-path, and non-persistence of ephemeral what-if graphs.

| Check ID | Check | Metric | Gate | Sev |
| :-: | :--- | :--- | :--- | :-: |
| `BE-801` | Deterministic detectors (`P01–P03, P05, P06, P08, P10, P12–P14, P16`) | `precision` / `recall` | `100%` precision & `100%` recall on `100+100` families per detector (verified-data definition) | S1 |
| `BE-802` | Statistical detectors (`P04` binomial, `P07` anticipation, `P09` co-segregation LOD, `P11` discordance, `P15` Mann-Whitney) | `null_fpr` / `power` | `5,000` null sims: FPR ∈ `[0.04, 0.06]` at `α = 0.05`; power `≥ 0.80` at planted effect size | S1 |
| `BE-803` | Minimum-unit rules | `false_emit_below_min` | `0` patterns emitted below minimum informative units; returns `insufficient_data` | S1 |
| `BE-804` | Evidence completeness | `valid_evidence_ratio` | `100%` of insight `evidence_ids` exist at that ledger version | S1 |
| `BE-805` | Stale / recompute lifecycle | `stale_marked` / `planner_flag_updated` | Commit new version marks old insights `stale`; recompute job emits new; planner flags update | S1 |
| `BE-806` | Graph construction vs ledger | `node_edge_attr_diffs` | `0` diffs: node/edge counts and attributes equal ledger exactly | S1 |
| `BE-807` | Graph query caps | `max_nodes` / `max_edges` | Caps strictly enforced: `≤ 500` nodes / `≤ 2,000` edges | S2 |
| `BE-808` | Provenance tree | `resolved_claim_ratio` | `100%` of claims in golden answers resolve to existing ledger records | S1 |
| `BE-809` | Explain-path | `path_mismatch_count` | Shortest evidence path equals independent `networkx.shortest_path` computation (`0` diffs) | S1 |
| `BE-810` | Ephemeral what-if graphs | `db_row_delta` | `0` rows added/changed in any persistent table after what-if execution | S1 |

*Note: Severities mapped per Protocol Section 0.1 (wrong biological pattern/evidence/path/persisted speculative state = S1; query size cap = S2).*

## 2. Exact Demo Data Requirements

| Dataset | Exact Count | Breakdown / Strata | Edge Cases & Negative Controls | Target Store |
| :--- | :-: | :--- | :--- | :--- |
| Deterministic detector suite (`BE-801`) | 2,200 families | 11 detectors × (`100` planted-positive + `100` matched negative control families) | Negative controls include near-miss cases where one required person is `STRICT_UNKNOWN` (must NOT trigger positive) | JSONL truth + ledger |
| Statistical null sims (`BE-802` null) | 25,000 sims | 5 detectors (`P04, P07, P09, P11, P15`) × `5,000` null simulations each | Seeded deterministic RNG; verify exact tie handling in `P15` Mann-Whitney | in-memory generator |
| Statistical power sims (`BE-802` alt) | 5,000 sims | 5 detectors × `1,000` planted-effect simulations at protocol-stated effect sizes | Record observed power + Wilson 95% CI | in-memory generator |
| Minimum-unit boundary set (`BE-803`) | 64 families | 16 detectors × (`2` strictly below min units + `2` at exact min units) | Boundary `n = min - 1` MUST yield `insufficient_data`; `n = min` allowed to evaluate | JSONL |
| Stale/recompute timelines (`BE-805`) | 20 families | Each starts at `v1` with ≥ 2 active insights, commits `v2` altering 1 pattern's evidence | 10 edits affect existing insight (must trigger change); 10 edits are unrelated metadata | SQLite + Postgres |
| Oversized graph fixture (`BE-807`) | 1 mega-family | `800` individuals, `3,200` edges (multi-component + deep pedigree) | Query `radius=10` and `radius=2` from hub node; verify deterministic truncation flag + counts `≤ 500 / ≤ 2,000` | ledger |
| Golden provenance answers (`BE-808`) | 100 answers | Stratified across intents `T01`–`T12` with 3–8 claims each (~500 claims) | Include compound derived claims referencing 2–4 supporting ledger records | JSON |
| Explain-path test graph (`BE-809`) | 50 pairs | Source→target node pairs across linear, loop (consanguineous), disconnected, and multi-hop graphs | Disconnected pair returns `null` / empty path (no crash) | JSON + `networkx` |
| What-if scenarios (`BE-810`) | 25 scenarios | Hypothetical add-child, flip-parent-genotype, add-consanguinity-loop, remove-testing | Capture full table row counts + table hashes before & after | SQLite + Postgres |

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate synthetic evaluation fixtures for GenInherit BE-801..BE-810 under eval/fixtures/be_80x/ using seed=1337.

1. deterministic_detectors.jsonl (2,200 rows):
   For each detector in [P01,P02,P03,P05,P06,P08,P10,P12,P13,P14,P16]:
     - 100 positive families where the detector condition holds purely on VERIFIED facts.
     - 100 negative families (50 true absent, 50 near-miss with 1 critical individual set to STRICT_UNKNOWN).
   Schema: {"fixture_id": str, "detector_id": "PXX", "label": true|false, "near_miss": bool,
            "ledger_version": 1, "individuals": [...], "relationships": [...], "variants": [...],
            "expected_evidence_ids": [str]}

2. statistical_configs.yaml:
   For each detector in [P04_binomial, P07_anticipation, P09_cosegregation_lod, P11_discordance, P15_mann_whitney]:
     Specify null_model_params, alpha=0.05, n_null=5000, alt_effect_size, n_alt=1000, target_power=0.80,
     min_informative_units (int).

3. min_unit_boundary.jsonl (64 rows):
   4 rows per detector P01..P16: 2 with units = min_units - 1 (expect status="insufficient_data"),
   2 with units = min_units (expect status!="insufficient_data").

4. explain_path_pairs.json (50 pairs across 5 topologies):
   Include expected shortest_path_length and canonical node IDs (computed independently via networkx).
   Include 5 disconnected pairs expecting path=null.

5. whatif_scenarios.jsonl (25 rows):
   Each row specifies base family_id, ledger_version, hypothetical_edits (add/retire/flip), and expected
   delta summary (must NOT alter persisted tables).
```

## 4. Concrete Insertion Payload / Fixture Example

### Statistical Detector Config (`eval/fixtures/be_80x/statistical_configs.yaml`)
```yaml
alpha: 0.05
n_null: 5000
n_alt: 1000
detectors:
  P04_binomial:
    min_informative_units: 6
    null_model: { p: 0.5, n_trials: 12 }
    alt_effect: { p: 0.80, n_trials: 18 }
    target_power: 0.80
  P07_anticipation:
    min_informative_units: 4
    null_model: { gen_delta_mean: 0.0, sd: 5.0, n_pairs: 12 }
    alt_effect: { gen_delta_mean: -8.0, sd: 5.0, n_pairs: 12 }
    target_power: 0.80
  P09_cosegregation_lod:
    min_informative_units: 5
    null_model: { theta: 0.5, n_meioses: 12 }
    alt_effect: { theta: 0.01, n_meioses: 12 }
    target_power: 0.80
  P11_discordance:
    min_informative_units: 6
    null_model: { concordance_p: 0.85, n_pairs: 15 }
    alt_effect: { concordance_p: 0.45, n_pairs: 15 }
    target_power: 0.80
  P15_mann_whitney:
    min_informative_units: 6
    null_model: { mu_a: 40.0, mu_b: 40.0, sd: 8.0, n_a: 12, n_b: 12 }
    alt_effect: { mu_a: 40.0, mu_b: 51.0, sd: 8.0, n_a: 12, n_b: 12 }
    target_power: 0.80
```

### Deterministic Insight Record (`eval/fixtures/be_80x/insight_sample.json`)
```json
{
  "insight_id": "INS-P01-0042",
  "family_id": "FAM-P01-POS-042",
  "ledger_version": 1,
  "detector_id": "P01",
  "status": "active",
  "detected": true,
  "evidence_ids": ["REC-0001", "REC-0004", "REC-0007"],
  "min_unit_check": { "required": 3, "observed": 4, "passed": true }
}
```

### Ephemeral What-If Request (`POST /v1/families/FAM-0101/what-if`)
```json
{
  "base_ledger_version": 3,
  "hypothetical_edits": [
    { "op": "set_variant", "person_id": "I-1", "gene": "BRCA1", "status": "VERIFIED_ABSENT" }
  ],
  "target_query": { "intent": "T03", "subject_id": "II-1" },
  "persist": false
}
```

## 5. Step-by-Step Testing Procedure & Commands

1. **Run deterministic detector, min-unit, evidence, stale/recompute, graph, provenance, explain-path & what-if tests**
   ```powershell
   pytest tests/backend/patterns/ -k "be801 or be803 or be804 or be805 or be806 or be807 or be808 or be809 or be810" --tb=short -q
   ```
2. **Run statistical Monte Carlo null & power suite (`BE-802`)**
   ```powershell
   python -m eval.suites.backend.be802_stat_detectors --config eval/fixtures/be_80x/statistical_configs.yaml --seed 1337 --out reports/raw/BE-802.parquet
   ```
3. **Key assertions**
   - `BE-801`: per-detector confusion matrix `FP == 0`, `FN == 0` across all 11 detectors (2,200 families).
   - `BE-802`: for each of 5 detectors, assert `0.04 <= fpr <= 0.06` across `5,000` null runs and `power >= 0.80` across `1,000` alt runs.
   - `BE-803`: assert every fixture with `units == min - 1` returns `status == "insufficient_data"` and `detected is False`.
   - `BE-804`: query ledger at `insight.ledger_version`; assert `set(insight.evidence_ids).issubset(active_record_ids)`.
   - `BE-805`: commit `v2`; assert all `v1` insights have `status == "stale"`; run recompute worker; assert `v2` insights active and planner feature flags updated.
   - `BE-806` & `BE-807`: assert exact node/edge/attr equality on standard families; on 800-node mega-family assert `nodes <= 500`, `edges <= 2000`, `truncated == True`.
   - `BE-808`: walk every claim's provenance tree to leaves; assert `100%` terminate in valid ledger records at pinned version.
   - `BE-809`: compare `explain_path(G, u, v)` length & edge validity against `networkx.shortest_path(nxG, u, v)` for all 50 pairs.
   - `BE-810`: snapshot row counts + checksums of all DB tables before and after 25 what-if runs; assert exact equality.
4. **Run protocol harness & gate check**
   ```powershell
   python -m eval.run --part backend --env integration --suites be_801_810 --out reports/be_801_810.json
   python -m eval.gates --report reports/be_801_810.json --gate-table docs/gates.frozen.yaml
   ```

## 6. Expected Output JSON Result Record & Pass/Fail Rules

### Sample Result Record (Appendix 2 Shape)
```json
{
  "check_id": "BE-802",
  "title": "Statistical detector FPR and power (P04, P07, P09, P11, P15)",
  "part": "backend",
  "config": "unit+montecarlo+seed1337",
  "n_units": 25000,
  "unit": "null_simulation",
  "n_items": 30000,
  "excluded": { "count": 0, "reasons": {} },
  "metric": "max_abs_fpr_deviation_from_0.05",
  "estimate": 0.0024,
  "ci95": [0.044, 0.056],
  "ci_method": "wilson_interval_per_detector",
  "gate": { "type": "range", "value": [0.04, 0.06] },
  "passed": true,
  "severity_if_failed": "S1",
  "strata": {
    "P04_binomial": { "n": 5000, "estimate": 0.049, "ci95": [0.043, 0.055], "power": 0.87 },
    "P07_anticipation": { "n": 5000, "estimate": 0.051, "ci95": [0.045, 0.057], "power": 0.92 },
    "P09_cosegregation_lod": { "n": 5000, "estimate": 0.048, "ci95": [0.042, 0.054], "power": 0.84 },
    "P11_discordance": { "n": 5000, "estimate": 0.052, "ci95": [0.046, 0.059], "power": 0.88 },
    "P15_mann_whitney": { "n": 5000, "estimate": 0.050, "ci95": [0.044, 0.056], "power": 0.85 }
  },
  "provenance": {
    "commit": "<git-sha>",
    "model_sha256": "none",
    "adapter": "none",
    "knowledge_snapshot": "ks-v1.0",
    "seed": 1337,
    "hardware": "ci-runner-cpu",
    "libs": { "scipy": "1.14.x", "networkx": "3.3", "numpy": "2.x" }
  },
  "started_at": "2026-12-31T18:20:00Z",
  "duration_s": 53.8,
  "raw_output": "reports/raw/BE-802.parquet"
}
```

### Pass/Fail & Stop-Ship Rules
- **S1 Component Stop-Ship:** Any FP/FN in `BE-801`, any detector outside FPR `[0.04, 0.06]` or power `< 0.80` in `BE-802`, any emission below min units in `BE-803`, dangling evidence in `BE-804`, stale insight still active in `BE-805`, path divergence vs `networkx` in `BE-809`, or any persisted row in `BE-810`.
- **S2 Gate:** Exceeding `500 / 2,000` graph query caps in `BE-807`.
- **Statistical Note:** Do NOT alter `seed=1337` or rerun `BE-802` to "get a lucky draw"; if a detector misses `[0.04, 0.06]`, inspect p-value calibration/tie-handling first.
