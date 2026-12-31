"""Offline check on archived proposals only. Never call the archived runner."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from evaluate import Path,score,check,json,save,defaultdict,Counter,term
from shrink import shorter
import gzip
root=Path('../phase3')
def rows(leaf):
    with (root/leaf).open('rb') as f:yield from map(json.loads,f)
def scan():
    table=[]
    pairs=list(zip(rows('eval/visible.jsonl'),rows('eval/gold.jsonl'),strict=True))
    for r,g in pairs:check(r,g)
    with gzip.GzipFile('records/old-loops.jsonl.gz','xb',mtime=0) as fp:
        for seed in range(31001,31011):
            counts=defaultdict(Counter)
            for (r,g),p in zip(pairs,rows(f'predictions/D-{seed}.jsonl'),strict=True):
                path=shorter(r['edges'],p['path'])
                q=dict(p,path=path,term=term(path))
                for stage,obj in [('frozen',p),('short',q)]:
                    item=score(r,g,obj);item['diff']=int(p!=obj)
                    counts[stage,g['depth']].update(item)
                if p!=q:fp.write((json.dumps([seed,p['id'],p['path'],q['path']])+'\n').encode())
            for (version,d),c in sorted(counts.items()):table.append(dict(seed=seed,version=version,depth=d,**c))
    save(table,Path('records/archive-paths.csv'))
    for k in ['frozen','short']:
        print(k,{j:sum(i[j] for i in table if i['version']==k) for j in table[0] if j not in ['seed','depth','version']})
scan()
