"""Single-layer feature sharing for opaque visible graph batches. No target access."""
import sys,os,ctypes as ct,resource,time,json,itertools
from pathlib import Path
import numpy as np
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path('../phase3/runtime').resolve())]
from policy import LABELS,term,STEPS
from cli import guard
from predict import score
ptr=ct.c_void_p
integer=ct.c_int
now=time.process_time_ns
def load(name):
    lib=ct.CDLL(str(Path('bin/'+name+'.so').resolve()))
    lib.create.restype=ptr;lib.ctx=lib.create()
    lib.release.argtypes=[ptr]
    lib.parse.argtypes=[ptr,ct.c_char_p,ct.c_size_t,integer]
    if name=='model':
        lib.gather.argtypes=[ptr,ptr,ptr];lib.reduce.argtypes=[ptr,integer,ptr,ptr]
        lib.targets.argtypes=[ptr,ptr];lib.decode.argtypes=[ptr,ptr,ptr]
        lib.reduce.restype=lib.targets.restype=lib.decode.restype=None
    else:
        lib.solve.argtypes=[ptr,ptr];lib.solve.restype=None
    lib.release.restype=None
    return lib
def parse(lib,raw,n):
    if not lib.parse(lib.ctx,raw,len(raw),n):raise ValueError('outside canonical V3 input domain')
    return True
def allocate(batch):
    m=batch*2081+32
    return (np.empty((m,14),'f'),np.empty((m,12),'f'),np.empty(m,'f'))
def classify(lib,n,w):
    a=np.empty((n,1,2),'f')
    lib.targets(lib.ctx,a.ctypes.data)
    h=np.tanh((a*2-1)@w['F']+w['d'])
    z=(h@w['G']+w['e']).reshape(n,3)
    e=np.exp(z-z.max(1,keepdims=True))
    p=e/e.sum(1,keepdims=True)
    return p,p.argmax(1).astype('i')
def predict(lib,w,buf,n,debug=None):
    x,h,p=buf;xp=x.ctypes.data;pp=p.ctypes.data;feat=w['features'].ctypes.data
    total=0
    for t in range(STEPS):
        m=lib.gather(lib.ctx,xp,feat);total+=m
        rows=max(32,m)
        if rows>m:x[m:rows]=0
        score(x[:rows],h[:rows],p[:rows],w)
        lib.reduce(lib.ctx,t,pp,debug[t].ctypes.data if debug is not None else None)
    prob,labs=classify(lib,n,w)
    out=np.empty((n,33),'i')
    lib.decode(lib.ctx,labs.ctypes.data,out.ctypes.data)
    return prob,labs,out,total
def proposals(lib,w,buf,lines):
    p,labs,out,m=predict(lib,w,buf,len(lines))
    data=[]
    for i,rec in enumerate(out.tolist()):
        ids=rec[1:rec[0]+1];lab=labs[i]
        data.append(dict(label=LABELS[lab],path=ids,confidence=float(p[i,lab]),
                         id=lines[i][7:31].decode(),term=term(ids)))
    return data,m
def conventional(lib,lines):
    out=np.empty((len(lines),84),'i')
    lib.solve(lib.ctx,out.ctypes.data)
    data=[]
    for line,r in zip(lines,out.tolist()):
        ids=r[2:2+r[1]]
        data.append(dict(label=LABELS[r[0]],path=ids,term=term(ids),id=line[7:31].decode()))
    return data,0
def run(lib,w,batch):
    buf=allocate(batch) if w is not None else None
    stamps=[];n=0;total=0
    while True:
        start=now()
        lines=list(itertools.islice(sys.stdin.buffer,batch))
        if not lines:break
        parse(lib,b''.join(lines),len(lines))
        if w is not None:arr,m=proposals(lib,w,buf,lines)
        else:arr,m=conventional(lib,lines)
        for x in arr:print(json.dumps(x,allow_nan=False,separators=(',',':')))
        stamps.append([len(lines),now()-start]);n+=len(lines);total+=m
    sys.stdout.flush()
    return dict(n=n,batch_ns=stamps,features=total,peak_kib=resource.getrusage(0).ru_maxrss)
def main():
    name,mode=sys.argv[1:];batch=1 if mode=='single' else 64
    w=None
    if mode!='native_bfs':
        with np.load(name,allow_pickle=False) as z:w={k:z[k] for k in 'features W b V c F d G e'.split()}
        dims=[(4,12),(14,12),(12,),(12,),(1,),(2,12),(12,),(12,3),(3,)]
        for a,d in zip(w.values(),dims,strict=True):
            assert a.shape==d and a.dtype==np.float32 and a.flags.c_contiguous
    lib=load('search' if w is None else 'model')
    sys.addaudithook(guard)
    t=now();meta=run(lib,w,batch)
    lib.release(lib.ctx)
    meta['cpu_ns']=now()-t
    print(json.dumps(meta),file=sys.stderr)
if __name__=='__main__':main()
