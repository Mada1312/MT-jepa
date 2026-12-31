# Execution stopped at the CPU gate

SHADOW ONLY. The restricted V3 D accuracy qualification granted by the owner is unchanged. No integration, training or release action.

Each ratio is a median of same-seed, same-block paired process CPU ratios. A threshold of 0.85 is applied to each seed.

| Candidate | Reference | Median of all paired ratios | Seeds within limit | Verdict |
|---|---|---:|---:|---|
| policy | original_bfs | 0.454293 | 10/10 | PASS |
| policy | fast_bfs | 3.042996 | 0/10 | FAIL |
| hybrid | original_bfs | 25.132015 | 0/10 | FAIL |
| hybrid | fast_bfs | 180.640006 | 0/10 | FAIL |

The optimized BFS is the faster comparator. Its paired results govern the separate cost gate.
The measured phase contains 100 paired blocks and 30 separate warmups.
Each seed sees the same 1260 questions. Counts over seeds without timing repetitions give 10500/10500 valid commitments, 2100/2100 correct ambiguity decisions, 0 wrong and 0 unjustified abstentions.
Full statement checks and Lean remain mandatory for every hybrid commitment. Shortened traces were excluded from the byte-exact implementation.
Any further work requires a separate owner decision.
