"""Frozen D arithmetic. Only this process reads weights and public inputs."""
import sys,os,time,json,resource
from pathlib import Path
import numpy as np
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path('../phase3/runtime').resolve())]
from policy import Graph,term,classify,decode,LABELS,STEPS
from cli import accept,guard
now=time.process_time_ns

def score(x,h,p,w):
    np.matmul(x,w['W'],out=h)
    h+=w['b'];np.tanh(h,out=h)
    np.matmul(h,w['V'],out=p)
    p+=w['c'];np.clip(p,-30,30,out=p)
    np.negative(p,out=p);np.exp(p,out=p)
    p+=1;np.divide(1,p,out=p)

def update(g,s,t,p,win):
    t.fill(0)
    np.maximum.at(t,g.dst,p)
    eq=p==t[g.dst];win.fill(len(g.dst))
    np.minimum.at(win,g.dst[eq],g.refs[eq]);t[g.truth]=1

def buffered(r,w):
    g=Graph([r],'E5');s=g.init;t=np.empty_like(s)
    m=len(g.src)
    x=np.empty((m,14),'f');x[:,2:]=w['features'][g.role]
    h=np.empty((m,12),'f');p=np.empty(m,'f')
    hist=np.empty((STEPS,g.size),np.int32)
    norm=np.empty_like(s)
    for i in range(STEPS):
        np.multiply(s,2,out=norm);norm-=1
        x[:,0]=norm[g.src];x[:,1]=norm[g.dst]
        score(x,h,p,w)
        update(g,s,t,p,hist[i])
        s,t=t,s
    probs,_=classify(g,w,s)
    j=probs.argmax(1)[0]
    return dict(label=LABELS[j],path=decode(g,0,j,hist),confidence=float(probs[0,j]))

def stream(w):
    for line in sys.stdin:
        r=json.loads(line);accept(r)
        o=buffered(r,w);o.update(id=r['id'],term=term(o['path']))
        print(json.dumps(o,allow_nan=False,separators=(',',':')))
        yield 1

def main():
    name,mode=sys.argv[1:]
    with np.load(name,allow_pickle=False) as z:w={k:z[k] for k in 'features W b V c F d G e'.split()}
    if mode!='buffer':raise ValueError(mode)
    sys.addaudithook(guard)
    start=last=now();elapsed=[];total=0
    for n in stream(w):
        t=now();elapsed.append(t-last);last=t;total+=n
    sys.stdout.flush()
    print(json.dumps(dict(n=total,cpu_ns=now()-start,peak_kib=resource.getrusage(0).ru_maxrss,
        row_ns=elapsed)),file=sys.stderr)
if __name__=='__main__':main()
