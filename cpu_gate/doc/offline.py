"""Post-measurement cross-check against full original verifier transport.
Applied only to the new cost workload. Outside the charged policy stream."""
import sys,os,hashlib,json,subprocess
from pathlib import Path
sys.path[:0]=[str(Path('../phase3/src').resolve()),str(Path('src').resolve())]
from verify import payload
from kernel_old import kernel
from common import encode
def inputs():
    return list(map(json.loads,Path('runs/final/public').open('rb')))
def inspect(graphs,path):
    ids=[];jobs=[]
    for row,p in zip(graphs,map(json.loads,path.open('rb')),strict=True):
        msg=payload(row,p)
        if msg is not None:ids.append(p['id']);jobs.append(msg)
    assert len(ids)==len(set(ids))==1050
    return jobs,ids
def main():
    assert Path('records/bench.sha256').exists()
    graphs=inputs();rec={}
    for d in sorted(Path('runs/final/trials').iterdir()):
        msgs,ids=inspect(graphs,d/'policy')
        digest=hashlib.sha256(b''.join(msgs)).hexdigest()
        traces=[json.loads(f.read_bytes())['paths']['hybrid'] for f in d.glob('*.json')]
        assert len(traces)==13 and all(r['input_sha']==digest for r in traces)
        frozen=Path('runs/final/trials/D-31001/original_bfs')
        assert frozen.read_bytes()==(d/'fast_bfs').read_bytes()==(d/'original_bfs').read_bytes()
        rec[d.name]=dict(payload_sha256=digest,committed=len(ids),matched_blocks=len(traces))
    jobs,ids=inspect(graphs,frozen)
    results=kernel(jobs)
    accepted=dict(zip(ids,results,strict=True))
    with Path('records/bfs-checks.jsonl').open('x') as f:
        for row in graphs:
            q=row['id'];f.write(encode(dict(id=q,sent=q in accepted,accepted=accepted.get(q,False))))
    assert all(results)
    rec['BFS']=dict(accepted=sum(results),sent=len(jobs),payload_sha256=hashlib.sha256(b''.join(jobs)).hexdigest())
    Path('records/transport.json').write_text(json.dumps(rec,indent=2)+'\n')
    print('Final all candidate payload SHA-256 matches the frozen encoder',len(rec)-1)
    print('Original BFS and fast BFS equal in all blocks. Original Lean interpreter accepted',sum(results),'/',len(jobs))
if __name__=='__main__':main()
