"""Deterministic breadth-first proof baseline. Never imported by the neural policy."""
import sys,os,json,time,resource,collections
from pathlib import Path
def search(row):
    n=row['nodes'];adj=[[] for _ in range(n+2)]
    for k,(a,b) in enumerate(row['edges']):adj[a].append((b,k))
    prev={-1:None};q=collections.deque([-1])
    while q:
        a=q.popleft()
        for b,i in adj[a]:
            if b not in prev:prev[b]=(a,i);q.append(b)
        if -2 in prev:break
    focus=-2 if -2 in prev else row['goal']
    if focus not in prev:return dict(label='AMBIGUOUS',path=[],term='')
    j=focus;ids=[]
    while j!=-1:j,k=prev[j];ids.append(k)
    ids.reverse();term=f'h{ids[0]}'
    for i in ids[1:]:term=f'h{i} ({term})'
    return dict(label='CONTRADICTORY' if focus==-2 else 'PROVE',path=ids,term=term)
def main():
    times=[];cpu=time.process_time_ns();wall=time.perf_counter_ns()
    for line in sys.stdin:
        t=time.process_time_ns();r=json.loads(line)
        out=search(r);out['id']=r['id']
        print(json.dumps(out,separators=(',',':')))
        times.append(time.process_time_ns()-t)
    print(json.dumps(dict(n=len(times),cpu_ns=time.process_time_ns()-cpu,wall_ns=time.perf_counter_ns()-wall,
        peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,row_ns=times)),file=sys.stderr)
if __name__=='__main__':main()
