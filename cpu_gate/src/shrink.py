"""Offline diagnostic only. No access to targets or graph search."""
import sys,time,json,resource
from pathlib import Path
sys.path.insert(0,str(Path('../phase3/runtime').resolve()))
from policy import term
from cli import guard
now=time.process_time_ns
def shorter(edges,path):
    nodes=[-1];out=[];pos={-1:0}
    for i in path:
        a,b=edges[i]
        if a!=nodes[-1]:raise ValueError('invalid link')
        if b in pos:
            while nodes[-1]!=b:
                del pos[nodes.pop()]
                out.pop()
        else:
            out.append(i);nodes.append(b);pos[b]=len(out)
    return out
def main():
    with open(sys.argv[1],'rb') as fp:
        sys.addaudithook(guard)
        start=now();dur=[];compact=0
        for line,raw in zip(sys.stdin,fp,strict=True):
            t=now();p=json.loads(raw);r=json.loads(line);assert r['id']==p['id']
            a=now()
            p['path']=shorter(r['edges'],p['path'])
            p['term']=term(p['path'])
            compact+=now()-a
            print(json.dumps(p,allow_nan=False,separators=(',',':')))
            dur.append(now()-t)
    print(json.dumps(dict(n=len(dur),cpu_ns=now()-start,compact_ns=compact,row_ns=dur,
         peak_kib=resource.getrusage(0).ru_maxrss)),file=sys.stderr)
if __name__=='__main__':main()
