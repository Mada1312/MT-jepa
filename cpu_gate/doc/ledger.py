"""Recount identical raw rows once per seed, checking every receipt. No model execution."""
from pathlib import Path
from hashlib import sha256
import sys,json,csv,statistics as st
from collections import defaultdict
sys.path[:0]=[str(Path('src').resolve()),str(Path('doc').resolve())]
from evaluate import data,stream,save,get
T=Path('runs/final/trials')
R=Path('records')
def sha(p):return sha256(p.read_bytes()).hexdigest()
def verify_manifest(p):
    for line in p.read_text().splitlines():
        h,f=line.split('  ',1)
        assert sha(Path(f))==h,f
def immutable():
    verify_manifest(R/'bench.sha256')
    for name in ['dev','final']:
        meta=get(R/(name+'.json'))
        for leaf,h in meta['files'].items():assert sha(Path('runs')/name/leaf)==h
    assert len(list(T.glob('*/*.json')))==130
def check_refs(rows,folder):
    ref=folder/'frozen'
    assert ref.read_bytes()==(folder/'policy').read_bytes()==(folder/'hybrid').read_bytes()
    assert (folder/'original_bfs').read_bytes()==(folder/'fast_bfs').read_bytes()==(T/'D-31001'/'original_bfs').read_bytes()
    cert=list(map(json.loads,(folder/'checks').open('rb')))
    for (x,g),s,p in zip(rows,cert,map(json.loads,ref.open('rb')),strict=True):
        assert x['id']==p['id']==s['id']
        assert s['sent']==s['accepted']==(p['label']!='AMBIGUOUS')
    matches=[]
    for leaf in ['frozen','policy','hybrid','original_bfs','fast_bfs']:
        baseline=ref if leaf in ['frozen','policy','hybrid'] else folder/'original_bfs'
        for r in stream(rows,folder/leaf,baseline):matches.append(dict(seed=folder.name[2:],**r))
    return matches
def outcome(row):
    hits=row['correct'];said=hits+row['wrong']
    return dict(**row,precision=f'{hits}/{said}',coverage=f"{said}/{row['answerable']}")
def check_raw():
    rows=data(T.parent);matches=[]
    for folder in sorted(T.iterdir()):matches.extend(check_refs(rows,folder))
    save(matches,R/'final-scores.csv')
    details=[outcome(x) for x in matches if x['name']=='policy' and x['dimension']=='depth']
    save(details,R/'per-seed-depth.csv')
    assert len(details)==50
    for x in matches:
        assert not any(x[k] for k in ['wrong','unjustified','invalid','byte_diff']),x
        assert x['answerable']==x['correct'] and x['justified']==x['ambiguous']
    return [x for x in matches if x['dimension']=='all' and x['name']=='policy']
def parse(row):
    d=T/f"D-{row['seed']}";i=row['index']
    result=get(d/f'{i:02}.json');lock=get(d/f'{i:02}.lock')
    p=result['paths'];assert result['equal'] and list(p)==row['order'][:row['order'].index('policy')+1]+['hybrid']+row['order'][row['order'].index('policy')+1:]
    assert all(result[k]==v for k,v in row.items())
    assert all(t['sha256']==sha(d/k) and t['n']==1260 for k,t in p.items())
    assert lock['sha']==p['policy']['sha256']==p['hybrid']['sha256']
    assert p['hybrid']['check_sha']==sha(d/'checks')
    assert p['hybrid']['sent']==p['hybrid']['accepted']==1050
    return p
def times(p):
    for k,t in p.items():
        seq=[t] if k!='hybrid' else [p['policy'],t]
        yield k,dict(cpu=sum(x['cpu_ns'] for x in seq)/1e9,full=sum(x['full_s'] for x in seq),
            wall=sum(x['elapsed_s'] for x in seq),peak=max(x['peak_kib'] for x in seq))
def by_stream(p,table):
    for k,t in p.items():
        if 'batch_ns' in t:
            assert sum(n for n,v in t['batch_ns'])==1260
            for n,v in t['batch_ns']:table[k,'batch',n].append(v/1e6)
        if 'row_ns' in t:
            assert len(t['row_ns'])==1260
            table[k,'row',1].extend(v/1e6 for v in t['row_ns'])
def percentiles(tab):
    rows=[]
    for (k,unit,size),arr in sorted(tab.items()):
        q=st.quantiles(arr,n=100,method='inclusive')
        rows.append(dict(path=k,unit=unit,size=size,n=len(arr),p50_ms=q[49],p95_ms=q[94],p99_ms=q[98]))
    save(rows,R/'latency.csv')
def extract():
    summary=[];tab=defaultdict(list);first=defaultdict(list)
    for row in get(R/'schedule.json'):
        p=parse(row)
        v=dict(times(p));h=p['hybrid']
        a=dict(seed=row['seed'],block=row['index'],phase=row['phase'],core=row['core'])
        a['order']='/'.join(row['order'])
        for k in sorted(v):
            for metric,z in v[k].items():a[k+'_'+metric]=z
        a.update(verify_cpu=h['cpu_ns']/1e9,kernel_cpu=h['kernel_s'],prepare_cpu=h['prepare_s'],
                 startup_wall=h['phases_ns'][1]/1e9,child_peak=h['peak_kib'],parent_peak=h['parent_kib'],
                 committed=h['accepted'],messages=p['policy']['features'])
        for path in ['policy','hybrid']:
            for b in ['fast_bfs','original_bfs']:
                for m in ['cpu','full']:
                    a[path+'_vs_'+b+'_'+m]=v[path][m]/v[b][m]
        a['speedup']=v['frozen']['cpu']/v['policy']['cpu']
        summary.append(a)
        if a['phase']=='measure':by_stream(p,tab)
        if a['block']==0:first[a['seed']].append(a)
    assert len(first)==10 and len(summary)==130
    save(summary,R/'rounds.csv');percentiles(tab)
    return summary
def stats(blocks):
    output=[]
    for seed in [*range(31001,31011),'pooled']:
        rows=[x for x in blocks if x['phase']=='measure' and seed in [x['seed'],'pooled']]
        assert len(rows)==(100 if seed=='pooled' else 10)
        for k in list(rows[0])[5:]:
            nums=[x[k] for x in rows]
            q=st.quantiles(nums,n=100,method='inclusive')
            output.append(dict(seed=seed,metric=k,n=len(rows),q1=q[24],median=q[49],q3=q[74],
                iqr=q[74]-q[24],p95=q[94],p99=q[98],minimum=min(nums),maximum=max(nums)))
    save(output,R/'distributions.csv')
    return output
def main():
    immutable();res=check_raw();blocks=extract();s=stats(blocks)
    print('ten seeds',len(res),'completed',len(blocks))
    print('measured',len([b for b in blocks if b['phase']=='measure']))
    print('warmups',len([b for b in blocks if b['phase']=='warm']))
    print('per-seed applied counts',[(r['correct'],r['justified'],r['wrong'],r['unjustified']) for r in res])
    print('proposals above minimum and extra applications',sum(r['long'] for r in res),sum(r['extra'] for r in res))
    print('experiment full invocation CPU',sum(sum(r[k+'_full'] for k in ['frozen','original_bfs','fast_bfs','hybrid']) for r in blocks))
    for r in s:
        if r['seed']=='pooled' and ('cpu' in r['metric'] or r['metric']=='speedup'):
            print(r['metric'],r['median'],r['q1'],r['q3'])
if __name__=='__main__':main()
