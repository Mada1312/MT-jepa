# JEPA-GLN V3 — CPU Remediation

**English** | [العربية](README_AR.md)

> **Status: experimental research release. Qualification: PASS — SHADOW ONLY.
> CPU gate: FAIL.** This is not production software and makes no claim of
> CPU savings against the fastest classical baseline.

## What this is

JEPA-GLN V3 is a small JEPA-style predictive model evaluated on GLN-style
formal-proof / state-prediction tasks under heavy input masking (up to 99%).
The model predicts hidden state; a separate verifier (Lean) checks proofs.
This release documents a CPU-remediation pass: the frozen model was sped up
while preserving its outputs byte-for-byte, and the result was measured
against both the original and an accelerated classical BFS baseline.

For AI-system integrators: see [FOR_AI_SYSTEMS.md](FOR_AI_SYSTEMS.md) for
what the project does, its router / judge / state-prediction roles, how an
AI system would use it in practice, and its explicit limits.

## Measured results (2026-12-31)

30 warm-up rounds and 100 paired measurement rounds across 10 seeds
(31001–31010), same virtual machine for all current comparisons.

| Path | Median CPU | IQR (s) |
|---|---:|---:|
| Original BFS | 0.6431s | 0.2378 |
| Accelerated BFS | **0.0904s** | 0.0311 |
| Frozen model | 6.0704s | 0.9721 |
| Optimized model | **0.2783s** | 0.0971 |
| Verification alone | 16.4137s | 2.1454 |
| Full hybrid | 16.7098s | 2.1548 |

- Model speedup: **21.02×**, outputs preserved byte-for-byte.
- Model vs original BFS: target met on 10/10 seeds — PASS.
- Model vs accelerated BFS: target met on 0/10 seeds — **FAIL**.
  Historical target 0.554s was beaten; the target against the fastest
  baseline is **0.0768s**, which was not met.
- Hybrid vs either BFS: FAIL. Verification is **98.22%** of hybrid cost
  after model speedup, so the verifier — not the model — is the bottleneck.

## Accuracy (all 10 seeds)

| Measure | Result per seed |
|---|---:|
| Correct answers | 1,050/1,050 |
| Ambiguity detection | 210/210 |
| Depth 8 / 10 / 12 / 16 / 32 | 210/210 each |
| 99% masking | 150/150 |
| Wrong answers | **0** |
| Unjustified abstentions | **0** |

All 33,062,400 internal state values checked in the diagnostic set matched
at bit level.

## What was optimized

- Per-component profiling of the 32 rounds.
- State-buffer reuse and reduced allocation.
- Grouping identical numeric inputs within a round.
- Independent batches of 64 problems via C++ and NumPy.
- Lean verifier compilation and improved proof transfer.
- Full verification retained; no selective skipping.

Proof shortening removed all 28,944 historical redundant steps but changed
the text of 1,676 proofs, so it was kept as a separate experiment to
preserve the byte-identical condition.

## Repository contents

- `cpu_gate/src/` — measurement, model, BFS, transport and test source
  (Python, C++, Lean driver).
- `cpu_gate/doc/` — ledger, recount, metrics and report-generation source.
- `cpu_gate/records/` — per-seed/depth scores, paired rounds, distributions
  and freeze checksums.
- `cpu_gate/logs/` — run logs and receipts.
- `cpu_gate/planning.md`, `implementation.md`, `code-review.md`,
  `finalizing.md` — scope, implementation notes, review findings, limits.
- `phase1/` — the exact prior-release subset used for source comparison and
  runtime reproduction, with upstream provenance (`phase1/PROVENANCE.md`)
  and the upstream Apache-2.0 license (`phase1/LICENSE`). The upstream GLN
  project is `constantterm/gln` under Apache License 2.0.
- `JEPA-GLN-V3-CPU-Report-AR.html` / `.pdf` — detailed Arabic report.
- `JEPA-GLN-V3-CPU-Results.csv` — flat per-seed results.
- `evidence/EVIDENCE_README.md` — original evidence-bundle map and the
  exact fresh-measurement procedure.
- `FOR_AI_SYSTEMS.md` — English guide for AI systems: function, roles,
  practical use, and limits.

## Excluded from this public package (see EXCLUDED.md)

- **Frozen weights** (`phase1/weights/`, 10 `.npz` files, 95,800 bytes):
  excluded pending the project owner's explicit publication decision.
  Their SHA-256 register is kept at `phase1/weights.sha256`.
- **Raw run streams** (`cpu_gate/runs/`, ~141 MB uncompressed) and
  **compiled binaries** (`cpu_gate/bin/`): excluded for size and safety;
  summarized records and logs are included instead.

Because of these exclusions, the full evidence recount
(`evidence/reproduce-full-bundle.sh`) requires the complete private
evidence bundle; it will not pass on this public package alone. The fresh
CPU measurement procedure in `evidence/EVIDENCE_README.md` additionally
requires the original Gate 3 archive, the pinned Lean 4.34.1 tarball,
Python 3.12 with NumPy 2.3.5, GCC/G++, and the recorded CPU affinity.
Timings vary by machine; this was a single-VM concurrent experiment, not
isolated bare-metal latency.

## Honest limits / not yet proven

- **CPU gate FAIL** against the fastest baseline (accelerated BFS). No CPU
  saving is claimed.
- **Shadow only.** Not qualified for production use; no deployment is
  authorized by this release.
- The measurement VM could not be proven identical to the historical
  physical host.
- No new training was performed for this remediation; weights, prior
  qualification state, MC14, and the Native 1B model were unchanged.

## License

Licensed under either of

- Apache License, Version 2.0 ([LICENSE-APACHE](LICENSE-APACHE))
- MIT license ([LICENSE-MIT](LICENSE-MIT))

at your option. Publication and dual-licensing decision by the project
owner, 2026-12-31. Upstream GLN material under `phase1/` remains under its
original Apache License 2.0 (see `phase1/PROVENANCE.md`).
