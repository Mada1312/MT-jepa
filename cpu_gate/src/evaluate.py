"""Separate target-side scorer. Never imported by either predictor."""
import csv,json,sys,hashlib,statistics
from pathlib import Path
from collections import Counter,defaultdict
def term(ids):return ''.join(f'h{i} (' for i in reversed(ids[1:]))+f'h{ids[0]}'+')'*(len(ids)-1) if ids else ''
def valid(r,p):
    label=p['label'];ids=p['path']
    if label in ('AMBIGUOUS','ABSTAIN'):return ids==[] and p['term']==''
    if label not in ('PROVE','CONTRADICTORY') or not ids or len(ids)>32 or p['term']!=term(ids):return False
    v=-1
    for i in ids:
        if type(i)!=int or not 0<=i<len(r['edges']):return False
        a,b=r['edges'][i]
        if a!=v:return False
        v=b
    return v==(r['goal'] if label=='PROVE' else -2)
def check(r,g):
    assert r['id']==g['id'] and valid(r,g)
    if g['label']=='AMBIGUOUS':
        for b,x in enumerate(g['models']):
            vals=set(x)|{-1}
            assert -2 not in vals and (r['goal'] in vals)==bool(b)
            assert all(u not in vals or v in vals for u,v in r['edges'])
        assert len(g['models'])==2
    else:assert len(g['path'])==g['depth']
def score(r,g,p):
    assert r['id']==p['id']
    answer=g['label']!='AMBIGUOUS'
    said=p['label'] not in ('AMBIGUOUS','ABSTAIN')
    ok=p['label']==g['label'] and valid(r,p)
    delta=len(p['path'])-g['depth'] if answer and ok else 0
    assert delta>=0
    return dict(n=1,answerable=int(answer),correct=int(answer and ok),wrong=int(said and not ok),
        unjustified=int(answer and not said),ambiguous=int(not answer),justified=int(not answer and ok),
        invalid=int(not valid(r,p)),long=int(delta>0),extra=delta,steps=len(p['path']))
def save(rows,out):
    with out.open('w',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def get(path):return json.loads(path.read_bytes())
def data(root):
    with (root/'public').open('rb') as f,(root/'key').open('rb') as g:
        rows=list(zip(map(json.loads,f),map(json.loads,g),strict=True))
    for x,y in rows:check(x,y)
    assert len(rows)==len({x['id'] for x,_ in rows})==1260
    return rows
def stream(rows,path,ref):
    groups=defaultdict(Counter)
    with path.open('rb') as inp,ref.open('rb') as base:
        for (r,g),raw,frozen in zip(rows,inp,base,strict=True):
            row=score(r,g,json.loads(raw))
            row['byte_diff']=int(raw!=frozen)
            for dim,j in [('depth',g['depth']),('mask',g['mask']),('all',0)]:
                groups[dim,j].update(row)
    return [dict(name=path.name,dimension=k,level=v,**c) for (k,v),c in sorted(groups.items())]
def evaluate(part,mode):
    root=Path('runs')/part;folder=root/mode
    rows=data(root);table=[];cost=[]
    for line in (folder/'LOCK').read_text().splitlines():
        h,name=line.split()
        p=folder/name
        assert hashlib.sha256(p.read_bytes()).hexdigest()==h
        table.extend(stream(rows,p,root/'ref'/name))
        meta=get(folder/(name+'.json'))
        cost.append(dict(name=name,cpu_s=meta['cpu_ns']/1e9,full_s=meta['full_s'],peak_kib=meta['peak_kib'],sha=h))
    save(table,Path(f'records/{part}-{mode}.csv'))
    save(cost,Path(f'records/{part}-{mode}-cost.csv'))
    print(part,mode,'median CPU s',statistics.median(c['cpu_s'] for c in cost))
    print('name | correct | justified | wrong | unjustified | invalid | longer | extra | changed')
    for r in table:
        if r['dimension']=='all':print(*(r[k] for k in 'name correct justified wrong unjustified invalid long extra byte_diff'.split()))
if __name__=='__main__':evaluate(*sys.argv[1:])
