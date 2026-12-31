# Frozen implementation review

A separate AI code reviewer examined the non-Git frozen source without access to final answers or timing results. The reviewer found no blocking defect on the canonical inputs. It checked native bounds, first-winner order, independent state, BFS traversal, unchanged declaration generation and child CPU accounting. This was a static review, with no claim of external institutional verification.

## Findings retained at the freeze

- The CPU design hashes each policy stream before its own verification, whereas the original qualification used a global lock. No new qualification is claimed.
- Reported memory peaks are the larger per-process high-water marks, without summing the concurrently live controller and child. Native BFS imports the common Python wrapper and NumPy at startup. The separate full invocation timing charges this.
- Graphs use canonical serialization and bounded inputs only. An externally supplied index within the global bound but outside a particular graph stops the optimized transport. The old verifier would abstain. The measured decoder can only issue actual graph edge indices. Python audit hooks provide no native-code sandbox. Neither path is offered for untrusted live input.
- The first positive transport fixture wrote the goal before the edges. The parser rejected the noncanonical order. Only that fixture was corrected. A profiling report initially lacked the sibling module in isolated Python mode. Its local module path was made explicit. Neither incident involved an inference retry or change to the benchmark.
- The operation of aggregating identical feature vectors within the same layer was independently checked by comparing all hidden state bytes on the development stream. This remains a hardware- and data-specific observation.
