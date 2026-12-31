# MT-jepa

**English** | [العربية](README_AR.md)

> **Status: under testing and development.**

## What this is

MT-jepa is a small JEPA-style predictive model for formal-proof
and state-prediction tasks under heavy input masking (up to 99%). The model
predicts hidden state; a separate verifier (Lean) checks proofs.

For AI-system integrators: see [FOR_AI_SYSTEMS.md](FOR_AI_SYSTEMS.md) for
what the project does, its router / judge / state-prediction roles, and how
an AI system would use it in practice.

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
  `finalizing.md` — scope and implementation notes.
- `phase1/` — the exact prior-release subset used for source comparison and
  runtime reproduction, with upstream provenance (`phase1/PROVENANCE.md`)
  and the upstream Apache-2.0 license (`phase1/LICENSE`). The upstream GLN
  project is `constantterm/gln` under Apache License 2.0.
- `MT-jepa-Report-AR.html` / `.pdf` — detailed Arabic report.
- `MT-jepa-Results.csv` — flat per-seed results.
- `evidence/EVIDENCE_README.md` — original evidence-bundle map and the
  exact fresh-measurement procedure.
- `FOR_AI_SYSTEMS.md` — English guide for AI systems: function, roles,
  practical use.

## Excluded from this public package (see EXCLUDED.md)

- **Frozen weights** (`phase1/weights/`, 10 `.npz` files, 95,800 bytes):
  not published in this repository.
  Their SHA-256 register is kept at `phase1/weights.sha256`.
- **Raw run streams** (`cpu_gate/runs/`, ~141 MB uncompressed) and
  **compiled binaries** (`cpu_gate/bin/`): excluded for size and safety;
  summarized records and logs are included instead.

The full evidence recount (`evidence/reproduce-full-bundle.sh`) requires
the complete evidence bundle. The measurement procedure in
`evidence/EVIDENCE_README.md` lists the required toolchain and environment.

## Status

The project is under testing and development. The frozen weights are not
published in this repository.

## License

Licensed under either of

- Apache License, Version 2.0 ([LICENSE-APACHE](LICENSE-APACHE))
- MIT license ([LICENSE-MIT](LICENSE-MIT))

at your option. Publication and dual-licensing decision by the project
owner, 2026-12-31. Upstream GLN material under `phase1/` remains under its
original Apache License 2.0 (see `phase1/PROVENANCE.md`).
