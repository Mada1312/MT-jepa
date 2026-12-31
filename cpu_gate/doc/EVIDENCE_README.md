# JEPA–GLN V3 D · CPU gate only

Offline research evidence for the approved finite implication and bounded-state workloads. All original weights and qualifications are unchanged. No deployment is authorized.

## Recount in a clean directory

On Linux with Bash, coreutils and Python 3.12, extract the private evidence ZIP, change to the extracted root, then run

    bash reproduce.sh

The command verifies the payload, the pre-execution freeze and all ten final checkpoints. It independently checks graph reachability, ambiguous witnesses, submitted terms, byte comparisons, Lean receipts and timing distributions. It generates the ledgers in a temporary directory and compares them byte for byte. It requires no network, Lean, NumPy or use of compiled research binaries. It does not perform a new timing run. A checksum is an integrity record without an independent timestamp.

## Evidence map

- cpu_gate/planning.md contains the pre-run scope. The ADR, limitations and reviewer findings are in implementation.md, code-review.md and finalizing.md in the same directory.
- cpu_gate/records/per-seed-depth.csv and final-scores.csv give terminal counts. rounds.csv contains all paired measurements. distributions.csv includes all seeds and pooled percentiles with linear interpolation. The CPU columns in the flat results file are medians for a whole 1,260-case stream, repeated across that seed's five rows. Each accuracy numerator belongs to its own depth. The counters wrong and invalid can overlap.
- The timing process numbers complete blocks from 00 to 12. The first three are excluded warmups. Each of five workers is pinned to a guest CPU and evaluates two seeds in sequence. Order is randomized within each paired block. Fresh process starts warm the guest, without retaining loaded models across runs. This is a single-machine concurrent CPU experiment, not isolated bare-metal latency.
- Each runs/final/trials/D-* contains one complete copy per output stream, an external verification ledger and a hash and timing receipt for every invocation. Checksums cover entire JSONL streams, including confidence, paths, terms and order. Each comparison is against its own frozen path. The checks file tracks acceptance, with ambiguity passed through. All later invocations are compared byte by byte. In raw timing JSON, paths.hybrid stores the incremental verifier process. In the flat ledgers hybrid includes paths.policy exactly once. The full invocation charges Python startup, libraries and children. The V2 primary metric starts at stream processing after model setup, using process CPU plus verifier children. All submitted proofs are checked. BFS checking is offline. The kernel interval includes invocation, copy, import, construction and checking. Lean's internal phases_ns use wall time. Compiler scheduling prevents interpreting this instrumentation as an isolated kernel timer.
- runs/dev stores the development ablations with receipts. Profile costs are in nanoseconds, summed per seed per round across the 1,260 graphs. All cost-development comparisons except records/buffer-pair.jsonl are one-pass diagnostic measurements with varying concurrent load. Never infer a causal speedup from the relative verifier timings in those diagnostics. records/archive-paths.csv and old-loops.jsonl.gz contain the historical path analysis. Reproducing that optional historical analysis requires the full, unchanged Gate 3 ZIP, as do the optional corpus generator and exclusion checks. No historical qualification inference is needed.
- The root phase3 directory contains the exact subset of the prior release used for source comparison and runtime reproduction, with original license and provenance. The original complete release remains separate. The SHA-256 of that ZIP is in cpu_gate/logs/inputs.log. Delivery excludes the temporary Lean distribution. The local binary files preserve hash evidence for the original run. The compiled checker references that temporary environment. Do not execute archived binaries on other hosts.

## Optional new CPU measurement in a new research directory

A new timing run requires a new private directory, the original Gate 3 archive, the pinned Lean 4.34.1 tarball with SHA-256 47bf4bbd78f70c2e9670598ab7124d92b6efb7330ff33e5fbb4030f6fd72e4e4, Linux with the recorded CPU affinity, Python 3.12 with NumPy 2.3.5, GCC, G++, tar and zstd. No download or install is invoked. The included source is designed for the frozen canonical input domain only.

Arrange the original full Gate 3 extraction as phase3 next to a fresh cpu_gate. In the fresh cpu_gate copy only the delivered src and doc source folders, planning.md, records/pre.sha256 and records/frozen.sha256. Keep the receipt archive separate. Set LEAN_TARBALL to the absolute path of the verified original toolchain tarball. The shell sequence below reproduces the workload and paired cost measurement with fresh receipts. Timings vary. The measured command uses the same exact generator seeds without opening the old holdout for inference.

    set -euo pipefail
    export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0 LC_ALL=C.UTF-8
    mkdir -p bin/tmp runs logs
    mktemp -d /tmp/gln_cpu.XXXXXXXX > bin/work
    (cd bin && bash ../../phase3/src/lean_setup.sh "$LEAN_TARBALL")
    python3 -IB src/workload.py
    python3 -IB src/schedule.py
    bash src/build.sh
    bash src/build_lean.sh
    bash src/build_transport.sh
    python3 -IB src/test_kernel.py
    bash src/freeze.sh
    python3 -IB src/benchmark.py | tee logs/benchmark.log
    python3 -IB doc/ledger.py
    python3 -IB doc/offline.py

Only the read-only recount command above is a packaged clean replay. The fresh-run sequence describes the actual toolchain and workload steps. It is not a second qualification or a separately measured reproduction of the entire timing experiment. No optimizer is present in the measured paths.
