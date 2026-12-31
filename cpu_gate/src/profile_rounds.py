"""Equivalent instrumented forward pass. Compared byte for byte with the frozen CLI."""
import json,sys,resource,time
import numpy as np
from pathlib import Path
sys.path.insert(0,str(Path('../phase3/runtime').resolve()))
from policy import Graph,decode,term,classify,LABELS,STEPS
from cli import guard,accept
now=time.process_time_ns
fields='gather hidden_mm_bias tanh out_mm_bias sigmoid max ties'.split()
outside='input graph classify decode print'.split()
def step(g,w,s,d):
    t=now()
    x=np.column_stack((s[g.src]*2-1,s[g.dst]*2-1,w['features'][g.role]))
    a=now()
    h=x@w['W']+w['b']
    b=now()
    h=np.tanh(h)
    c=now()
    z=h@w['V']+w['c']
    e=now()
    p=1/(1+np.exp(-np.clip(z,-30,30)))
    f=now()
    out=np.zeros(g.size,'f')
    np.maximum.at(out,g.dst,p)
    j=now()
    m=p==out[g.dst]; win=np.full(g.size,len(g.dst),int)
    np.minimum.at(win,g.dst[m],g.refs[m]);out[g.truth]=1.
    k=now()
    for i,v in enumerate((a-t,b-a,c-b,e-c,f-e,j-f,k-j)):d[i]+=v
    return out,win
def profile(r,w,rounds,extra):
    t=now()
    g=Graph([r],'E5');history=[];s=g.init
    extra[1]+=now()-t
    for j in range(STEPS):
        s,win=step(g,w,s,rounds[j])
        history.append(win)
    t=now()
    probs,_=classify(g,w,s);label=probs.argmax(1)[0]
    a=now()
    path=decode(g,0,label,history)
    val=dict(label=LABELS[label],path=path,confidence=float(probs[0,label]),id=r['id'],term=term(path))
    b=now()
    print(json.dumps(val,allow_nan=False,separators=(',',':')))
    extra[2]+=a-t;extra[3]+=b-a;extra[4]+=now()-b
def run():
    with np.load(sys.argv[1],allow_pickle=False) as z:w={k:z[k] for k in 'features W b V c F d G e'.split()}
    sys.addaudithook(guard)
    rounds=[[0]*len(fields) for _ in range(STEPS)]
    extra=[0]*len(outside);rows=[]
    start=now()
    for line in sys.stdin:
        t=now()
        r=json.loads(line);accept(r);extra[0]+=now()-t
        profile(r,w,rounds,extra)
        rows.append(now()-t)
    print(json.dumps(dict(n=len(rows),cpu_ns=now()-start,peak_kib=resource.getrusage(0).ru_maxrss,
        row_ns=rows,rounds=rounds,fields=fields,outside=dict(zip(outside,extra)))),file=sys.stderr)
run()
