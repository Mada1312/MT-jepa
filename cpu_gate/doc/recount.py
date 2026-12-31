"""Read-only replay of timings, paths and all SHA-256 receipts. Standard library only."""
import sys,os,json,csv,hashlib,tempfile,statistics
from pathlib import Path
from collections import defaultdict,deque,Counter
sys.path[:0]=[str(Path('doc').resolve()),str(Path('src').resolve())]
import ledger,decision
from evaluate import save
ROOT=Path('runs/final')
def rows(p):
    with p.open('rb') as fp:yield from map(json.loads,fp)
def truth(r):
    adj=defaultdict(list)
    for a,b in r['edges']:adj[a].append(b)
    queue=deque([-1]);steps={-1:0}
    while queue:
        v=queue.popleft()
        for u in adj[v]:
            if u not in steps:
                steps[u]=steps[v]+1;queue.append(u)
    goal=r['goal'];assert (goal in steps)+(-2 in steps)<=1
    if -2 in steps:return 'CONTRADICTORY',steps[-2]
    if goal in steps:return 'PROVE',steps[goal]
    return 'AMBIGUOUS',None
def check_graphs():
    seen=set()
    for part in ['dev','final']:
        count=Counter()
        for x,g in zip(rows(Path('runs')/part/'public'),rows(Path('runs')/part/'key'),strict=True):
            a,d=truth(x)
            assert x['id']==g['id'] and a==g['label']
            assert d is None or d==g['depth']
            assert g['canonical'] not in seen
            seen.add(g['canonical'])
            assert len(set(map(tuple,x['edges'])))==40*(100-g['mask'])
            count[g['family'],g['depth'],g['mask']]+=(1 if d else 10)
        assert len(count)==210 and set(count.values())=={15}
        print('independent visible reachability and stratum counts',part,len(count))
def audit_dev():
    decision.dev_checks()
    for folder in sorted(Path('runs/dev').iterdir()):
        if not folder.is_dir():continue
        for item in (folder/'LOCK').read_text().splitlines():
            h,f=item.split()
            assert ledger.sha(folder/f)==h==json.loads((folder/(f+'.json')).read_bytes())['sha256']
    old=list(csv.DictReader(open('records/archive-paths.csv')))
    for side in ['frozen','short']:
        rs=[q for q in old if q['version']==side]
        print('historical path ledger',side,[(k,sum(int(q[k]) for q in rs)) for k in ['correct','justified','wrong','unjustified','long','extra','steps']])
def audit_lean():
    ledger.verify_manifest(Path('records/bench.sha256'))
    chk=list(rows(Path('records/bfs-checks.jsonl')))
    for a,g in zip(chk,rows(ROOT/'key'),strict=True):
        assert a['id']==g['id'] and a['sent']==a['accepted']==(g['label']!='AMBIGUOUS')
    report=json.loads(Path('records/transport.json').read_bytes())
    for d in (ROOT/'trials').iterdir():
        for p in d.glob('*.json'):
            j=json.loads(p.read_bytes())['paths']['hybrid']
            assert j['input_sha']==report[d.name]['payload_sha256']
    print('Lean receipt checks and original transport digests agree')
def main():
    check_graphs();audit_dev();audit_lean()
    with tempfile.TemporaryDirectory() as tmp:
        def compare(records,expected):
            p=Path(tmp)/expected.name
            save(records,p)
            assert p.read_bytes()==expected.read_bytes(),expected.name
            print('recomputed byte-identical',p.name)
        ledger.save=compare
        ledger.main()
    print('Raw-evidence replay complete. No training, model inference or Lean invocation.')
if __name__=='__main__':main()
