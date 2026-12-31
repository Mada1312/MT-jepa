"""Structured omissions over directed unary implications. Only the visible subgraph defines truth."""
from common import N,TOTAL
from frozen.conventional import search
from languages import execute,statement,FAMILIES
from identity import signature
PROVE,TRAP,AMB='PROVE','CONTRADICTORY','AMBIGUOUS'
SPACE=[(u,v) for u in range(N) for v in [-2,*range(N)] if u!=v]+[(-1,v) for v in range(N)]
def skeleton(r,d,width):
    vs=list(range(N));r.shuffle(vs)
    goal,spare,p,q,z=vs[:5]
    spine=vs[5:5+d-2]
    start=5+len(spine);extra=r.randint(1,3)
    sides,dead=vs[start:start+extra],vs[start+extra:]
    edges=list(zip([-1]+spine,spine))+[(p,goal),(q,-2),(z,spare)]
    for x in sides:edges.append((r.choice(spine[:-1]),x))
    side,back=r.choice(sides),r.choice(spine)
    parent=next(u for u,v in edges if v==side)
    edges.append((side,min(parent,back,key=spine.index)))
    # Fixed unreachable antecedents pad the context without shortening a proof.
    for sink in [goal,-2,spare]:
        edges.extend((u,sink) for u in r.sample(dead,width//100))
    pool=[(u,v) for u in dead for v in vs if v not in (u,goal,spare)]
    noise=r.sample(pool,width-len(edges))
    edges+=noise[:-2]
    return goal,spare,spine[-1],dict(zip((PROVE,TRAP,AMB),(p,q,z))),edges,noise[-2:]
def variants(r,d,width,pair):
    goal,spare,end,relay,edges,noise=skeleton(r,d,width)
    if pair[0]==pair[1]:
        edits=noise;edges.append((end,relay[pair[0]]))
    else:
        edits=[(end,relay[k]) for k in pair];edges.append(noise[0])
    r.shuffle(edges);at=r.randrange(width)
    views=[edges[:at]+[x]+edges[at:] for x in edits]
    assert all(len(set(v))==width for v in views)
    return goal,spare,views,at
def reference(row,lab,d,f,spare):
    sol=search(row)
    assert sol['label']==lab
    reach={-1};distance={-1:0}
    for k in range(1,d+1):
        novel={b for a,b in row['edges'] if a in reach}-reach
        distance.update({b:k for b in novel});reach.update(novel)
    assert all(a not in reach or b in reach for a,b in row['edges'])
    if f>=3:assert execute(row)==(reach-{-1,-2},-2 in reach)
    sink={PROVE:row['goal'],TRAP:-2,AMB:spare}[lab]
    assert distance[sink]==d and (row['goal'] in reach)==(lab==PROVE) and (-2 in reach)==(lab==TRAP)
    assert len(sol['path'])==(0 if lab==AMB else d)
    witnesses=[]
    if lab==AMB:
        for model in [reach,reach|{row['goal']}]:
            assert -2 not in model and all(a not in model or b in model for a,b in row['edges'])
            witnesses.append(sorted(model-{-1}))
    return dict(**sol,models=witnesses,distance_node=sink)
def make(r,d,m,f,labels,used):
    width=TOTAL*(100-m)//100
    goal,spare,views,slot=variants(r,d,width,labels)
    pair=f'{r.getrandbits(96):024x}'
    results=[];seen=set()
    for edges,lab in zip(views,labels):
        row=dict(id=f'{r.getrandbits(96):024x}',nodes=N,edges=edges,goal=goal)
        can=signature(row)
        if can in used or can in seen:return None
        seen.add(can);row['statement']=statement(row,f)
        gold=dict(id=row['id'],depth=d,mask=m,family=FAMILIES[f],domain='math' if f<3 else 'program',
            pair=pair,kind='preserving' if labels[0]==labels[1] else 'changing',edit=slot,canonical=can,
            **reference(row,lab,d,f,spare))
        results.append((row,gold))
    blocked=set(views[0])|set(views[1])
    hidden=r.sample([x for x in SPACE if x not in blocked],TOTAL-width)
    used.update(seen)
    return results,hidden
