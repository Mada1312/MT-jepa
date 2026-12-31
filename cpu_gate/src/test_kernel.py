import sys,pathlib
sys.path[:0]=[str(pathlib.Path('src').resolve()),str(pathlib.Path('../phase3/src').resolve())]
from leanrun import check_kernel
from verify import payload
from languages import statement
from common import N
jobs=[];expect=[]
for family in range(6):
    for goal,lab,trap,passes in [(1,'PROVE',False,True),(2,'PROVE',False,False),
                 (2,'CONTRADICTORY',True,True),(2,'CONTRADICTORY',False,False)]:
        x=dict(id='a'*24,nodes=N,goal=goal,edges=[(-1,0),(0,-2 if trap else 1)])
        x['statement']=statement(x,family)
        p=dict(id=x['id'],label=lab,path=[0,1],term='h1 (h0)')
        jobs.append(payload(x,p));expect.append(passes)
        assert payload(x,dict(p,term='h1')) is None
    for path in [[1,0],[0,0]]:
        p=dict(id=x['id'],label='PROVE',path=path,term=f'h{path[1]} (h{path[0]})')
        jobs.append(payload(x,p));expect.append(False)
res,t=check_kernel(b''.join(jobs))
assert res==expect
print('compiled verifier positives',sum(res),'negatives rejected',len(res)-sum(res),t)
