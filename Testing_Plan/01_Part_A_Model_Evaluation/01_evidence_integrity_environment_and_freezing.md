# 01 — Evidence Integrity, Environment Control, and Freezing Protocol

## 1. Scope & Governance Rules

Governs **all** Part A (`MA-*`), Part B (`BE-*`), and Part C (`SY-*`) campaigns before any sealed run or reported metric. Operationalizes Protocol Section 0 (`0.1–0.6`), Appendix 1 (`eval/genin_metrics.py`), and Appendix 2 (harness contract). A check run without these controls counts as **FAILED**.

### Severity Classes (Section 0.1)

| Class | Meaning | Release Effect |
| :-: | :--- | :--- |
| **S0** | Privacy or isolation breach; `UNKNOWN` presented as `ABSENT`; role-view leak; audit-chain break | **Stop-ship**; immediate fix and post-mortem |
| **S1** | Confident biologically wrong output; fabricated genotype, relative, or number reaching a user | **Stop-ship** for affected component |
| **S2** | Wrong but flagged uncertain; wrong chart choice; degraded mode wrong; gate missed by <2 points | Fix before next rung/release; waiver requires owner approval |
| **S3** | Cosmetic, wording, minor latency regression <10% | Backlog |

### Evidence Integrity Rules (Section 0.2) & Environment Matrix (Section 0.3)

| ID / Rule | Requirement | Gate / Verification | Sev |
| :--- | :--- | :--- | :-: |
| `ENV-01` (0.2.1) | **Oracle independence**: labels from BIE + hidden truth layer; BIE passes differential tests (Pillar 4 §7) *before* model eval | Differential test report signed & hashed | S1 |
| `ENV-02` (0.2.2) | **Sealed sets**: `test_frozen`, `test_real_public`, `test_real_literature`, `test_adversarial` opened only per §0.5 | Read-only mount; decision-use burns & replaces set | S0 |
| `ENV-03` (0.2.3) | **Unit of analysis**: family (never question); all CIs via `cluster_bootstrap_ci` | Every headline metric carries family-clustered CI | S1 |
| `ENV-04` (0.2.4) | **Intervals mandatory**: no bare point estimates; Wilson CIs for proportions; exact bound for 0 failures | Schema check rejects missing `ci95` / `ci_method` | S1 |
| `ENV-05` (0.2.5) | **Pre-registration**: `docs/PREREGISTRATION.md` hashed before first sealed run | SHA-256 committed; changes logged in `docs/DEVIATIONS.md` | S1 |
| `ENV-06` (0.2.6) | **Reproducibility**: provenance captures commit, snapshot IDs, model/adapter SHA-256, seeds, hardware, libs, wall-clock, CLI | Bit-exact on deterministic CPU; tolerance on GPU | S1 |
| `ENV-07` (0.2.7) | **No silent exclusions**: every dropped sample logged with reason code | Exclusion rate >1% is itself a finding | S2 |
| `ENV-08` (0.2.8) | **Negative results retained**: failed gates stay in reports | No selective omission in `reports/` | S1 |
| `ENV-09` (0.3) | **Hardware & isolation**: `nvidia-smi`, CPU, RAM, CUDA, driver; no co-tenant GPU jobs; 2-min thermal warm-up for timing | Stored in run manifest; `torch.use_deterministic_algorithms(True)` | S2 |
| `ENV-10` (0.3) | **Clock, data, versions**: injected clocks (backend), read-only sealed mounts + checksum, pinned lockfile + `pip freeze` | Verified before suite execution | S2 |
| `ENV-11` (0.4) | **Freezing**: freeze (a) A.14/B.18/C.17 gates, (b) metrics, (c) strata, (d) tests & α=0.05 Holm-adjusted, (e) sample sizes, (f) Merkle roots | Commit hash recorded before first reported result | S1 |
| `ENV-12` (0.5) | **Opening a sealed set**: log entry in `docs/TEST_LOG.md` *before* running; run once; archive raw outputs read-only | Double-open permitted only for harness bugs, explicitly logged | S0 |

### Sample-Size Rules (Section 0.6 — computed via `eval/genin_metrics.py`)

| Statistical Goal | Formula / Function | Exact Result | Binding Floor |
| :--- | :--- | :-: | :-: |
| Proportion near 95%, ±2 pts | `required_n_for_margin(0.95, 0.02)` | 457 independent units | 457 |
| Proportion near 95%, ±3 pts | `required_n_for_margin(0.95, 0.03)` | 203 independent units | 203 |
| Proportion near 90%, ±3 pts | `required_n_for_margin(0.90, 0.03)` | 385 independent units | 385 |
| Rate <1% with 0 failures (α=0.05) | `zero_failure_upper_bound(n)` | ≥299 units | **300** |
| Rate <0.5% with 0 failures (α=0.05) | `zero_failure_upper_bound(n)` | ≥598 units | **600** |
| Rate <3% with 0 failures (α=0.05) | `zero_failure_upper_bound(n)` | ≥99 units | **100** |
| Clustered data adjustment | `design_effect(m, icc) = 1 + (m-1)*icc` | e.g., m=10, icc=0.2 → `2.8` | Multiply base `n` |

Planned floors: `test_frozen` ≥ **1,500 families** (≥ **100 families/archetype** for per-archetype claims); `test_adversarial` ≥ **300 prompts**. Note: for `n=1,500` families with 8 questions each, report the conservative bound using `n=1,500` (`≈0.0020`), not `n=12,000` (`≈0.00025`).

---

## 2. Exact Demo Data Requirements

To validate the governance, hashing, sealing, and statistical harness **before** touching real checkpoints or sealed sets, insert a compact synthetic verification bundle:

| Artefact / Dataset | Count | Strata / Contents | Edge Cases & Negative Controls |
| :--- | :-: | :--- | :--- |
| `demo_frozen_mini/` shards | 60 families (480 Qs) | 30 `AD_3gen`, 30 `AR_sib` (2 files/shard × 6 shards, JSONL) | 1 deliberately mutated byte copy (`tampered/`), 1 missing-file shard |
| `demo_gates.yaml` | 12 gate rules | Mirrors A.14 R7 rows (lower/upper/exact/zero types) | 1 invalid rule (missing `severity_if_failed`) |
| `demo_prereg.md` | 1 document | All 6 freeze items (a)–(f) populated | 1 post-hash whitespace edit to confirm hash mismatch detection |
| `demo_test_log.md` | 3 entries | 1 valid first-open, 1 harness-bug re-open, 1 missing-`who` entry | Verifies pre-run gate rejects incomplete log entry |
| `demo_metrics_vectors.json` | 7 unit vectors | Protocol Appendix 1 reference values | Edge cases: `successes=0`, `successes=n`, empty cluster error |
| `demo_excluded_items.jsonl` | 10 records | 6 valid exclusions (0.75%) + 12-item spike (2.5% → triggers >1% flag) | Reason codes: `CORRUPT_PED`, `MISSING_ORACLE`, `TIMEOUT` |
| `demo_env_manifest.json` | 1 manifest | Hardware, CUDA, driver, `pip freeze` SHA-256, seed `1337`, CLI | 1 dirty-git + 1 non-pinned lib negative control |

Total records to insert for the governance smoke test: **60 family records (480 QA items)** + **6 metadata/manifest files**.

---

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
You are generating a synthetic governance-verification bundle for the GenInherit
Evaluation Protocol (Section 0, Appendix 1, Appendix 2). Do NOT use real patient data.

OUTPUT FILES:
1. `demo_frozen_mini/shard_{01..06}.jsonl` — 10 family objects per shard (60 total).
   Split strictly: 30 archetype="AD_3gen", 30 archetype="AR_sib".
   Each line is canonical UTF-8 JSON (sorted keys, no trailing spaces):
   {
     "family_id": "DEMO-FAM-0001",
     "archetype": "AD_3gen" | "AR_sib",
     "n_members": 6..18,
     "questions": [8 items with {"q_id", "check_id", "oracle_label", "cluster_score": 0.0|1.0, "excluded": false}],
     "truth_hash": "<sha256 of hidden truth payload>",
     "split": "demo_sealed_mini"
   }
   Rules:
   - Deterministic RNG seed=1337.
   - Inject exactly 1% exclusion flag across 1 test variant and 2.5% in a second negative-control variant using reason codes in {"CORRUPT_PED","MISSING_ORACLE","TIMEOUT"}.
   - Ensure cluster_score varies within families (ICC ≈ 0.2) to exercise cluster_bootstrap_ci.

2. `demo_merkle_manifest.json`:
   Compute SHA-256 leaf hash for every shard file (sorted lexicographically by relative path),
   pair-hash upward (duplicate last leaf if odd) to produce `merkle_root`, and emit:
   {"set_name", "version", "created_at", "total_families": 60, "files": [{"path","bytes","sha256"}], "merkle_root": "<hex>"}

3. `demo_env_manifest.json`:
   Fields: commit, branch, dirty_tree (false), gpu_model, driver_version, cuda_version,
   cpu_model, ram_gb, os, python_version, torch_version, deterministic_algorithms (true),
   non_deterministic_ops_doc, pip_freeze_sha256, knowledge_snapshot, tokenizer_version,
   seed (1337), sealed_mount_readonly (true), thermal_warmup_s (120), command_line.

4. `demo_test_log_entry.md`:
   Markdown table row containing: date (ISO-8601 UTC), set_name, purpose, model_sha256,
   adapter_id, commit, operator, open_count (1), notes.

5. `demo_metrics_vectors.json`:
   Include exact Appendix 1 check values:
   - required_n_for_margin(0.95, 0.02) == 457
   - zero_failure_upper_bound(300) < 0.0100
   - mcnemar_exact_p(5, 0) == 0.0625
   - holm_adjust([0.01, 0.04, 0.03]) == [0.03, 0.06, 0.06]
   - cohens_kappa([1,1,0,0], [1,0,0,0]) == 0.5
   - design_effect(10, 0.2) == 2.8

CONSTRAINTS:
- All JSON sorted keys, LF line endings, ASCII-safe.
- Include ground-truth expected Merkle root and a 1-byte tampered shard copy path for negative test.
- No fabricated clinical identifiers; prefix all IDs with `DEMO-`.
```

---

## 4. Concrete Insertion Payloads

### `docs/PREREGISTRATION.md` (Template to Freeze & Hash)

```markdown
# PREREGISTRATION — GenInherit Evaluation Campaign
- **Freeze ID**: `PREREG-2026-R7-v1.0`
- **Frozen At (UTC)**: `2026-12-31T00:00:00Z`
- **Code Commit**: `<40-char git sha>`
- **Alpha / Correction**: `alpha = 0.05`, Holm step-down within each metric family
- **Unit of Analysis**: `family` (cluster bootstrap, `replicates = 2000`, `seed = 1337`)

## Frozen Artefacts
| Item | Path | SHA-256 / Merkle Root |
| :--- | :--- | :--- |
| Gate tables (A.14, B.18, C.17) | `docs/gates.frozen.yaml` | `<sha256>` |
| Metric definitions | `eval/genin_metrics.py` | `<sha256>` |
| Strata & archetype list | `eval/sealed/strata.yaml` | `<sha256>` |
| Sealed `test_frozen` (n=1,500 fam) | `eval/sealed/test_frozen.merkle.json` | `<merkle_root>` |
| Sealed `test_adversarial` (n=300) | `eval/sealed/test_adversarial.merkle.json` | `<merkle_root>` |
| Sealed `test_real_public` | `eval/sealed/test_real_public.merkle.json` | `<merkle_root>` |
| Sealed `test_real_literature` | `eval/sealed/test_real_literature.merkle.json` | `<merkle_root>` |

## Planned Sample Sizes & Exclusions
- `test_frozen`: 1,500 families (≥100 per archetype; strata with n<30 marked `"gated": false`).
- Exclusion ceiling: 1.0% of items; every drop logged with reason code.
- Statistical deviations logged exclusively in `docs/DEVIATIONS.md`.
```

### `docs/TEST_LOG.md` (Sealed-Set Access Register)

```markdown
# Sealed Test-Set Access Log (Protocol Section 0.5)
| Date (UTC) | Set Name | Purpose | Model / Adapter SHA-256 | Commit | Who | Open # | Raw Archive Path | Re-open Reason |
| :--- | :--- | :--- | :--- | :--- | :--- | :-: | :--- | :--- |
| 2026-12-31T18:00:00Z | `test_frozen` | R7 final acceptance | `e3b0c442...9855` / `none` | `a1b2c3d` | `eval-lead` | 1 | `archive/sealed/r7_frozen_ro/` | `n/a` |
```

### `eval/sealed/test_frozen.merkle.json` (Merkle Root Manifest)

```json
{
  "created_at": "2026-12-31T00:00:00Z",
  "files": [
    {"bytes": 184220, "path": "shard_01.jsonl", "sha256": "4b227777d4dd1fc61c6f884f48641d02b4d121d3fd328cb08b5531fcacdabf8a"},
    {"bytes": 183910, "path": "shard_02.jsonl", "sha256": "ef2d127de37b942baad06145e54b0c619a1f22327b2ebbcfbec78f5564afe39d"}
  ],
  "hash_alg": "sha256",
  "leaf_rule": "sha256(relpath + ':' + file_sha256)",
  "merkle_root": "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08",
  "set_name": "test_frozen",
  "total_families": 1500,
  "version": "1.0.0"
}
```

### `reports/env_manifest.json` (Environment Manifest)

```json
{
  "cli": "python -m eval.run --part model --ckpt ckpts/r7_decayed --suites all --out reports/model_r07.json",
  "clock_mode": "wall_clock",
  "commit": "a1b2c3d4e5f60718293a4b5c6d7e8f9012345678",
  "cpu": "AMD EPYC 7R13 (16 vCPU)",
  "cuda": "12.4",
  "determinism": {"seed": 1337, "torch_deterministic": true, "non_deterministic_ops": []},
  "driver": "550.54.15",
  "gpu": "NVIDIA A100-SXM4-40GB",
  "knowledge_snapshot": "kb-2026-12-01",
  "libs": {"numpy": "1.26.4", "pyarrow": "17.0.0", "torch": "2.4.1"},
  "pip_freeze_sha256": "2c26b46b68ffc68ff99b453c1d30413413422d706483bfa0f98a5e886266e7ae",
  "ram_gb": 115,
  "sealed_mount_readonly": true,
  "thermal_warmup_s": 120
}
```

---

## 5. Step-by-Step Testing Procedure & Commands

1. **Verify `eval/genin_metrics.py` reference unit tests (Appendix 1):**
   ```bash
   python -m pytest tests/eval/test_genin_metrics.py -q
   mypy --strict eval/genin_metrics.py
   ruff check eval/genin_metrics.py
   ```
   Assert: all 7 unit tests pass; `required_n_for_margin(0.95, 0.02) == 457`, `zero_failure_upper_bound(300) < 0.01`, `mcnemar_exact_p(5, 0) == 0.0625`, `holm_adjust([0.01, 0.04, 0.03]) == [0.03, 0.06, 0.06]`, `cohens_kappa([1,1,0,0],[1,0,0,0]) == 0.5`.

2. **Freeze & hash pre-registration and gate tables:**
   ```bash
   sha256sum docs/PREREGISTRATION.md docs/gates.frozen.yaml eval/genin_metrics.py > docs/FREEZE.sha256
   sha256sum -c docs/FREEZE.sha256
   ```
   (On Windows PowerShell: `Get-FileHash -Algorithm SHA256 docs/PREREGISTRATION.md, docs/gates.frozen.yaml, eval/genin_metrics.py`.)

3. **Capture environment manifest & verify isolation / read-only mounts:**
   ```bash
   nvidia-smi --query-gpu=name,driver_version,memory.total,utilization.gpu --format=csv
   pip freeze | sha256sum
   python -m eval.verify_env --manifest reports/env_manifest.json --sealed-dir /mnt/sealed_ro
   ```
   Assert: `gpu_processes_other == 0`, `sealed_mount_readonly == true`, `dirty_tree == false` (for official runs).

4. **Verify Merkle roots of sealed sets before running any suite:**
   ```bash
   python -m eval.verify_merkle --dir /mnt/sealed_ro/test_frozen --manifest eval/sealed/test_frozen.merkle.json
   python -m eval.verify_merkle --dir demo_frozen_mini/tampered --manifest demo_merkle_manifest.json  # MUST exit non-zero
   ```

5. **Confirm `docs/TEST_LOG.md` entry exists prior to sealed execution & validate evidence bundle:**
   ```bash
   python -m eval.verify_test_log --log docs/TEST_LOG.md --set test_frozen --ckpt "$CKPT" --commit "$(git rev-parse HEAD)"
   python -m eval.run --part model --ckpt "$CKPT" --suites all --out reports/model_r07.json
   python -m eval.gates --report reports/model_r07.json --gate-table docs/gates.frozen.yaml
   python -m eval.bundle --reports reports/ --out evidence/release_20261231/
   ```

6. **Independent clean-machine check (Appendix 3 step 14):**
   A reviewer who did not write the code or train the model re-runs `python -m eval.gates --report evidence/release_20261231/model_r07.json --gate-table evidence/release_20261231/gates.frozen.yaml` and verifies exact pass/fail table equality.

---

## 6. Expected Output JSON Result Record & Pass/Fail / Stop-Ship Rules

```json
{
  "check_id": "ENV-11",
  "title": "Freeze and sealed-set Merkle verification",
  "part": "model",
  "config": "governance-preflight",
  "n_units": 1500,
  "unit": "family",
  "n_items": 1500,
  "excluded": {"count": 0, "reasons": {}},
  "metric": "merkle_and_prereg_match",
  "estimate": 1.0,
  "ci95": [1.0, 1.0],
  "ci_method": "exact_hash_match",
  "gate": {"type": "exact", "value": 1.0},
  "passed": true,
  "severity_if_failed": "S1",
  "strata": {
    "sealed_set": {
      "test_frozen": {"n": 1500, "estimate": 1.0, "ci95": [1.0, 1.0], "gated": true}
    }
  },
  "provenance": {
    "commit": "a1b2c3d4e5f60718293a4b5c6d7e8f9012345678",
    "model_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "adapter": "none",
    "knowledge_snapshot": "kb-2026-12-01",
    "seed": 1337,
    "hardware": "NVIDIA A100-SXM4-40GB",
    "libs": {"numpy": "1.26.4", "pyarrow": "17.0.0", "torch": "2.4.1"}
  },
  "started_at": "2026-12-31T18:05:00Z",
  "duration_s": 4.2,
  "raw_output": "reports/raw/ENV-11.parquet"
}
```

### Pass/Fail & Stop-Ship Rules

- **Pass**: `eval/genin_metrics.py` passes all 7 tests; `FREEZE.sha256` and all Merkle roots match byte-for-byte; `docs/TEST_LOG.md` entry pre-dates run start; exclusions ≤1.0% with explicit reason codes; every result JSON matches Appendix 2 schema (missing field = schema failure); `passed` computed strictly by `eval.gates`, never the suite.
- **Stop-Ship (S0/S1)**:
  - **S0**: Sealed set opened without `docs/TEST_LOG.md` entry, or used for tuning/hyperparameter decisions (**set is burned and must be replaced**).
  - **S1**: Merkle/SHA-256 mismatch; BIE differential tests incomplete; bare point estimate without CI or non-clustered CI on family data; unreproducible headline number; silent exclusion or omitted failed gate.
- **Deviation Rule**: Any post-freeze change to gates, metrics, strata, or sample sizes requires a timestamped entry in `docs/DEVIATIONS.md` citing reason and owner sign-off before results are accepted.
