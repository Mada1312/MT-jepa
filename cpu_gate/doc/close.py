"""Write the owner-facing disposition from the locked benchmark, with no policy imports."""
import sys,os
from pathlib import Path
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from metrics import *
def main():
    lines=['# Execution stopped at the CPU gate','',
           'SHADOW ONLY. The restricted V3 D accuracy qualification granted by the owner is unchanged. No integration, training or release action.','',
           'Each ratio is a median of same-seed, same-block paired process CPU ratios. A threshold of 0.85 is applied to each seed.','',
           '| Candidate | Reference | Median of all paired ratios | Seeds within limit | Verdict |',
           '|---|---|---:|---:|---|']
    for name in ['policy','hybrid']:
        for b in ['original_bfs','fast_bfs']:
            k=name+'_vs_'+b+'_cpu'
            n=sum(v<=.85 for v in groupmetric(k))
            v='PASS' if n==len(seeds) else 'FAIL'
            lines.append(f'| {name} | {b} | {val(k):.6f} | {n}/{len(seeds)} | {v} |')
    lines+=['','The optimized BFS is the faster comparator. Its paired results govern the separate cost gate.',
            f'The measured phase contains {len(measured)} paired blocks and {len(all_rows)-len(measured)} separate warmups.',
            f'Each seed sees the same {load("final.json")["count"]} questions. Counts over seeds without timing repetitions give {total(depth,"correct")}/{total(depth,"answerable")} valid commitments, {total(depth,"justified")}/{total(depth,"ambiguous")} correct ambiguity decisions, {total(depth,"wrong")} wrong and {total(depth,"unjustified")} unjustified abstentions.',
            'Full statement checks and Lean remain mandatory for every hybrid commitment. Shortened traces were excluded from the byte-exact implementation.',
            'Any further work requires a separate owner decision.']
    Path('finalizing.md').write_text('\n'.join(lines)+'\n')
    print('\n'.join(lines[7:12]))
main()
