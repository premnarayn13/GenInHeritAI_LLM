# 01 — Test Environments, Mock Oracle Fidelity, and Static Gates (B.1–B.3)

## 1. Scope & Check IDs

Covers **Part B, Sections B.1–B.3** (`BE-001`–`BE-010`): execution tiers (`unit`, `integration`, `contract`, `staging`), mock Tier 1 biology-oracle fidelity against Pillar 1 reference values, and every-commit static/structural CI gates.

| Check ID | Check | Metric | Gate | Sev |
| :---: | :--- | :--- | :--- | :---: |
| `BE-001` | Mock-oracle fidelity | Reference-value exact match rate | `100%` (all Pillar 1 reference values exact) | `S1` |
| `BE-002` | Types | `mypy --strict app` error count | `0` errors | `S2` |
| `BE-003` | Lint and format | `ruff check` + `ruff format --check` violations | `0` violations (clean) | `S3` |
| `BE-004` | Banned patterns | Grep match count across `app/` | `0` hits | `S2` |
| `BE-005` | Architecture rules | `import-linter` contract failures | `0` failures (downward layers only; `orchestrator` never imports `api`) | `S2` |
| `BE-006` | Registry integrity | 105-fn structural & doc parity suite | Pass all invariants (details below) | `S1` |
| `BE-007` | OpenAPI snapshot | Schema diff vs committed snapshot | `0` unapproved diffs (intentional change requires version note) | `S2` |
| `BE-008` | Security scans | `bandit` + `pip-audit` high/critical findings | `0` high findings | `S1` |
| `BE-009` | Coverage | Line/branch coverage via `pytest --cov` | `≥ 90%` overall; `100%` on 8 critical modules | `S2` |
| `BE-010` | Dependency policy | Lockfile SHA-256 & package allow-list check | Exact lockfile hash match; `0` unapproved packages | `S2` |

### Environment Tiers (Section B.2)

| Environment | Purpose | Active Components | DB / Clock / IDs |
| :--- | :--- | :--- | :--- |
| `unit` | Fast deterministic logic | In-memory cache, in-memory repositories, mock Tier 1/2 | Fake clock, fake ID generator |
| `integration` | API + persistence + orchestration | ASGI test client, mock Tier 1/2 | SQLite + CI PostgreSQL container |
| `contract` | Interface fidelity | Mock vs real Tier 1/2 checked against shared JSON Schema | Fixture payloads only |
| `staging` | System realism | Real BIE in-process, real model service, narrator off by default | Isolated staging DB, read-only knowledge |

### Exact `BE-006` Registry Invariants
- Total functions: **105**, contiguous IDs `F001`–`F105`, unique canonical names.
- Exact per-operation counts: `READ=13`, `COMPUTE=50`, `INFER=2`, `VERIFY=18`, `SEARCH=9`, `RENDER=8`, `COMPOSE=5` (`13+50+2+18+9+8+5=105`), plus `14` envelope functions tagged consistently.
- Provider DAG acyclic; every `requires` artifact key is either an initial envelope key or produced by an upstream function.
- Every function has a non-empty allowed role set.
- Regenerated `docs/REGISTRY.md` is byte-identical to committed file.

### Exact `BE-004` Banned Patterns & `BE-009` 100%-Coverage Modules
- Banned regex targets in `app/`: `print\(`, `except:`, `TODO`, `FIXME`, `\beval\(`, `pickle\.load`, `shell=True`, `datetime\.now\(`, `uuid4\(`, `random\.`.
- `100%` coverage required on: `planner`, `executor`, `audit`, `canon`, `events`, `security`, `pooling`, `ingestion/validators`.

---

## 2. Exact Demo Data Requirements

Total fixture records required for B.1–B.3: **31 reference records + 10 banned-pattern negative controls + 6 schema-contract pairs**.

| Category | Count | Strata / Breakdown | Edge Cases & Negative Controls | Target File |
| :--- | :---: | :--- | :--- | :--- |
| Kinship / Inbreeding ($F$, $\phi$) | 5 | First-cousin (`F=1/16`), double first-cousin (`F=1/8`), uncle-niece (`F=1/8`), unrelated (`F=0`), parent-child (`phi=1/4`) | Exact rational string (`"1/16"`) AND float tolerance `1e-12`; never round to decimal for exact field | `fixtures/mock_oracle_refs.json` |
| Carrier Posterior | 3 | AR-sibling unaffected carrier (`2/3`), age-conditioned carrier example (`0.286`), obligate carrier (`1`) | Boundary untested sibling with zero age data (`strict_unknown` penetrance caveat) | `fixtures/mock_oracle_refs.json` |
| Mendelian Cross Table | 11 | All 11 Pillar 1 Section 8.1 cross types (`AA×AA`, `AA×Aa`, `Aa×Aa`, `Aa×aa`, `aa×aa`, X-linked `XAY×XAXA`, `XAY×XAXa`, `XaY×XAXA`, `XaY×XAXa`, `XAY×XaXa`, `XaY×XaXa`) | Probability sums must equal exact `Fraction(1, 1)`; zero-probability states explicitly present | `fixtures/mock_oracle_refs.json` |
| Contract Schema Pairs | 6 | 3 valid Tier 1 + 3 valid Tier 2 responses (one nominal, one degraded/empty, one boundary) | 6 mutated invalid responses (missing key, float for fraction, extra field, wrong enum, NaN, bad type) | `fixtures/tier_contract_pairs.json` |
| Banned-Pattern Canaries | 10 | 1 snippet per banned token listed in `BE-004` inside temp fixture dir | Must trigger 10/10 hits in lint-selftest; exclude comments only if explicitly allowed | `tests/static/test_banned_patterns.py` |
| Registry Mutation Controls | 6 | Gap ID (`F106`), duplicate name, wrong op total (`READ=12`), cyclic `requires`, orphan `requires`, empty `roles` | Each must make `BE-006` fail loudly with typed reason code | `tests/static/test_registry_invariants.py` |

Note: insert **0 rows** into production/staging DBs for B.1–B.3; all fixtures are versioned JSON files under `eval/suites/backend/fixtures/`.

---

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate a strictly valid JSON file `mock_oracle_refs.json` for GenInherit backend check BE-001 (mock Tier 1 oracle fidelity) and `tier_contract_pairs.json` for environment tier contract testing.

Schema rules for `mock_oracle_refs.json`:
- Top-level keys: `schema_version` ("1.0"), `kinship_refs` (array of 5), `posterior_refs` (array of 3), `mendelian_table` (array of 11).
- Each `kinship_refs` item: `id` (string), `relationship` (string), `pedigree_nodes` (array of `{id, sex, father, mother, affected}`), `proband_id` (string), `expected_F_exact` (canonical fraction string like "1/16"), `expected_phi_parents_exact` (fraction string), `expected_F_float` (number to 12 decimals).
- Mandatory `kinship_refs` values:
  1. First-cousin offspring: expected_F_exact="1/16", expected_phi_parents_exact="1/16"
  2. Double first cousins offspring: expected_F_exact="1/8", expected_phi_parents_exact="1/8"
  3. Uncle-niece offspring: expected_F_exact="1/8", expected_phi_parents_exact="1/8"
  4. Unrelated parents offspring: expected_F_exact="0", expected_phi_parents_exact="0"
  5. Parent-child offspring: expected_F_exact="1/4", expected_phi_parents_exact="1/4"
- Each `posterior_refs` item: `id`, `case_type`, `inputs` (object), `expected_exact` (fraction string or null), `expected_float` (number), `tolerance` (float).
  Mandatory cases:
  1. Unaffected sibling in AR cross (`Aa x Aa`), tested=false -> expected_exact="2/3", expected_float=0.666666666667, tolerance=1e-9
  2. Age-conditioned AD/AR carrier reference example -> expected_exact=null, expected_float=0.286, tolerance=0.0005
  3. Obligate carrier parent of affected AR child (untested) -> expected_exact="1", expected_float=1.0, tolerance=1e-12
- Each `mendelian_table` item: `cross_id` ("M01".."M11"), `inheritance` ("autosomal"|"x_linked"), `parent1_geno`, `parent2_geno`, `outcomes` (map of genotype string -> exact fraction string whose sum equals 1).
- For `tier_contract_pairs.json`, output 6 valid (3 Tier 1, 3 Tier 2) and 6 invalid mutated payloads (`missing_required_key`, `float_instead_of_fraction`, `extra_unexpected_key`, `invalid_status_enum`, `non_finite_number`, `wrong_field_type`) with `expected_valid` boolean and `expected_error_code`.
- Do NOT invent clinical diagnoses or patient names; use synthetic IDs `I-1`, `II-1`, `III-1` only.
- Output raw JSON only, no markdown commentary.
```

---

## 4. Concrete Insertion Payload / Fixture Example

Save as `eval/suites/backend/fixtures/mock_oracle_refs.json` (excerpt showing exact structure):

```json
{
  "schema_version": "1.0",
  "kinship_refs": [
    {
      "id": "KIN-01",
      "relationship": "first_cousin_offspring",
      "pedigree_nodes": [
        {"id": "I-1", "sex": "M", "father": null, "mother": null, "affected": false},
        {"id": "I-2", "sex": "F", "father": null, "mother": null, "affected": false},
        {"id": "II-1", "sex": "M", "father": "I-1", "mother": "I-2", "affected": false},
        {"id": "II-2", "sex": "F", "father": null, "mother": null, "affected": false},
        {"id": "II-3", "sex": "F", "father": "I-1", "mother": "I-2", "affected": false},
        {"id": "II-4", "sex": "M", "father": null, "mother": null, "affected": false},
        {"id": "III-1", "sex": "M", "father": "II-1", "mother": "II-2", "affected": false},
        {"id": "III-2", "sex": "F", "father": "II-4", "mother": "II-3", "affected": false},
        {"id": "IV-1", "sex": "F", "father": "III-1", "mother": "III-2", "affected": false}
      ],
      "proband_id": "IV-1",
      "expected_F_exact": "1/16",
      "expected_phi_parents_exact": "1/16",
      "expected_F_float": 0.0625
    },
    {
      "id": "KIN-02",
      "relationship": "double_first_cousin_offspring",
      "proband_id": "IV-1",
      "expected_F_exact": "1/8",
      "expected_phi_parents_exact": "1/8",
      "expected_F_float": 0.125
    },
    {
      "id": "KIN-03",
      "relationship": "uncle_niece_offspring",
      "proband_id": "IV-1",
      "expected_F_exact": "1/8",
      "expected_phi_parents_exact": "1/8",
      "expected_F_float": 0.125
    }
  ],
  "posterior_refs": [
    {
      "id": "POST-01",
      "case_type": "ar_unaffected_sibling_carrier",
      "inputs": {"inheritance": "AR", "parent1": "Aa", "parent2": "Aa", "subject_phenotype": "unaffected"},
      "expected_exact": "2/3",
      "expected_float": 0.666666666667,
      "tolerance": 1e-9
    },
    {
      "id": "POST-02",
      "case_type": "age_conditioned_carrier_example",
      "inputs": {"prior": "1/2", "penetrance_by_age": 0.6, "phenocopy": 0.0},
      "expected_exact": null,
      "expected_float": 0.286,
      "tolerance": 0.0005
    }
  ],
  "mendelian_table": [
    {
      "cross_id": "M03",
      "inheritance": "autosomal",
      "parent1_geno": "Aa",
      "parent2_geno": "Aa",
      "outcomes": {"AA": "1/4", "Aa": "1/2", "aa": "1/4"}
    }
  ]
}
```

---

## 5. Step-by-Step Testing Procedure & Commands

Run from repo root inside CI / local virtualenv with pinned lockfile (`BE-010`):

```powershell
# BE-001: Mock-oracle fidelity & contract schema parity
pytest eval/suites/backend/test_be001_mock_oracle.py -v --tb=short
pytest eval/suites/backend/test_tier_contracts.py -v --tb=short

# BE-002 & BE-003: Strict typing, lint, format
mypy --strict app
ruff check app eval tests
ruff format --check app eval tests

# BE-004: Banned-pattern static scan (must return 0 hits)
python -m eval.suites.backend.check_banned_patterns --root app --fail-on-hit
pytest tests/static/test_banned_patterns.py -v

# BE-005: Architecture import-linter rules
lint-imports --config .importlinter

# BE-006: 105-function registry & docs/REGISTRY.md byte parity
pytest tests/static/test_registry_invariants.py -v
python -m app.registry.export_docs --out docs/REGISTRY.md.tmp
git diff --no-index --exit-code docs/REGISTRY.md docs/REGISTRY.md.tmp

# BE-007: OpenAPI snapshot equality
python -m app.api.export_openapi --out reports/openapi.generated.json
git diff --no-index --exit-code docs/openapi.snapshot.json reports/openapi.generated.json

# BE-008 & BE-010: Security & dependency policy scans
bandit -r app -ll -f json -o reports/bandit.json
pip-audit -r requirements.lock --strict
python -m eval.suites.backend.check_lockfile --lock requirements.lock --allowlist docs/deps_allowlist.json

# BE-009: Coverage gate (>=90% overall, 100% critical modules)
pytest tests/ eval/suites/backend/ --cov=app --cov-branch --cov-report=json:reports/coverage.json --cov-fail-under=90
python -m eval.suites.backend.check_critical_coverage --coverage reports/coverage.json --require-100 planner executor audit canon events security pooling ingestion/validators

# Aggregate runner & frozen gate evaluator
python -m eval.run --part backend --env unit --suites be001_be010 --out reports/backend_static.json
python -m eval.gates --report reports/backend_static.json --gate-table docs/gates.frozen.yaml
```

### Mandatory Assertions
- `BE-001`: `Fraction(actual["F"]) == Fraction(ref["expected_F_exact"])` for all 5 kinship cases; posterior exact match for `2/3` and `1`; `abs(actual - 0.286) <= 0.0005`; all 11 Mendelian cross outcome sums equal `Fraction(1, 1)`.
- `BE-006`: `len(registry) == 105`, `[f.id for f in registry] == [f"F{i:03d}" for i in range(1, 106)]`, `Counter(f.op for f in registry) == {"READ": 13, "COMPUTE": 50, "INFER": 2, "VERIFY": 18, "SEARCH": 9, "RENDER": 8, "COMPOSE": 5}`, `nx.is_directed_acyclic_graph(provider_graph)`.
- `BE-008`: zero findings with `issue_severity == "HIGH"` in `reports/bandit.json`; zero unwaived CVEs in `pip-audit`.
- `BE-009`: `line_rate == 1.0` and `branch_rate == 1.0` on all 8 critical modules; overall `≥ 0.90`.

---

## 6. Expected Output JSON Result Record & Pass/Fail Rules

Emit one Appendix 2 JSON object per check (`BE-001`–`BE-010`) into `reports/backend_static.json`:

```json
{
  "check_id": "BE-001",
  "title": "Mock-oracle fidelity",
  "part": "backend",
  "config": "unit+mock-tier1-v1",
  "n_units": 19,
  "unit": "reference_case",
  "n_items": 19,
  "excluded": {"count": 0, "reasons": {}},
  "metric": "exact_reference_match_rate",
  "estimate": 1.0,
  "ci95": [0.8318, 1.0],
  "ci_method": "wilson_interval",
  "gate": {"type": "exact_equal", "value": 1.0},
  "passed": true,
  "severity_if_failed": "S1",
  "strata": {
    "oracle_group": {
      "kinship": {"n": 5, "estimate": 1.0, "ci95": [0.5655, 1.0], "gated": false},
      "posterior": {"n": 3, "estimate": 1.0, "ci95": [0.4385, 1.0], "gated": false},
      "mendelian": {"n": 11, "estimate": 1.0, "ci95": [0.7412, 1.0], "gated": false}
    }
  },
  "provenance": {
    "commit": "<git-sha>",
    "model_sha256": "mock-none",
    "adapter": "none",
    "knowledge_snapshot": "<ks-id>",
    "seed": 1337,
    "hardware": "<cpu-ram>",
    "libs": {"python": "3.11.x", "mypy": "1.x", "ruff": "0.x", "pytest": "8.x"}
  },
  "started_at": "2026-12-31T00:00:00Z",
  "duration_s": 4.2,
  "raw_output": "reports/raw/BE-001.parquet"
}
```

### Pass / Fail & Stop-Ship Rules
- **Stop-ship (`S1`)**: any failure in `BE-001` (broken mock invalidates all downstream Part B results), `BE-006` (corrupt 105-fn registry breaks planner/policy), or `BE-008` (high security finding / known exploited dependency). Do **not** proceed to B.4–B.17 until resolved.
- **Release-blocking (`S2`)**: `BE-002`, `BE-004`, `BE-005`, `BE-007` (without version note), `BE-009` (below 90% overall or <100% on any of the 8 critical modules), `BE-010` (unapproved package or lockfile mismatch).
- **CI hygiene (`S3`)**: `BE-003` formatting/lint violation must be fixed before merge; may not be waived silently.
- **Evidence integrity**: missing field in JSON result record fails schema validation; `passed` is computed exclusively by `eval.gates`, never hardcoded by the test suite.
