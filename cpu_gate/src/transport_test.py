import sys,os,json,hashlib
from pathlib import Path
sys.path[:0]=[str(Path('src').resolve()),str(Path('../phase3/src').resolve())]
from channel import Channel
from verify import payload
from languages import statement
c=Channel()
for i in range(6):
    r=dict(id='a'*24,nodes=80,edges=[[-1,0],[0,1]],goal=1)
    r['statement']=statement(r,i)
    wire=(json.dumps(r,separators=(',',':'),ensure_ascii=False)+'\n').encode()
    p=dict(id=r['id'],label='PROVE',path=[0,1],term='h1 (h0)')
    assert c.message(wire,p)==payload(r,p)
    assert c.message(wire,dict(p,term='h0')) is None
    for b in [wire.replace(b'h0',b'h7'),wire.replace(b'"goal":1',b'"goal":2'),wire.replace(b'[0,1]',b'[0,2]')]:
        try:c.message(b,p)
        except ValueError:continue
        raise AssertionError('altered visible header passed')
print('header, goal and binder mutations rejected on all six families')
base=Path('runs/dev')
cases=list((base/'public').open('rb'))
graphs=list(map(json.loads,cases))
for s in range(31001,31011):
    h=hashlib.sha256();n=0
    for b,x,y in zip(cases,graphs,map(json.loads,(base/'batch'/f'D-{s}').open('rb')),strict=True):
        m=c.message(b,y)
        assert m==payload(x,y)
        if m:h.update(m);n+=1
    print(s,n,h.hexdigest(),flush=True)
