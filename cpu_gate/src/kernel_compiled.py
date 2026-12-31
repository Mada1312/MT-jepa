"""Gate 3 payloads and kernel. Charge verifier child CPU with controller CPU."""
import sys,os,json,time,resource,subprocess
from pathlib import Path
sys.path.insert(0,str(Path('../phase3/src').resolve()))
from verify import payload,clock,encode
ref=Path('../phase3')
sys.path.insert(0,str(Path("src").resolve()))
from leanrun import check_kernel
def main(name,part,mode):
    stream=Path('runs')/part/mode/name
    start=clock()
    pred=list(map(json.loads,stream.open('rb')))
    jobs=[];ids=[]
    for i,(x,y) in enumerate(zip(map(json.loads,sys.stdin),pred,strict=True)):
        msg=payload(x,y)
        if msg is not None:jobs.append(msg);ids.append(i)
    t=clock();accepted,parts=check_kernel(b"".join(jobs));k=clock()-t
    valid=dict(zip(ids,accepted));checks=[]
    for i,p in enumerate(pred):
        ok=valid.get(i,False)
        checks.append(encode(dict(id=p['id'],sent=i in valid,accepted=ok)))
        if not ok and p['label']!='AMBIGUOUS':p=dict(p,label='ABSTAIN',path=[],term='')
        sys.stdout.write(encode(p))
    sys.stdout.flush()
    base=Path('runs')/part/'compiled'
    (base/(name+'.checks')).write_text(''.join(checks))
    print(json.dumps(dict(n=len(pred),cpu_ns=round((clock()-start)*1e9),kernel_s=k,phases_ns=parts,
        sent=len(ids),accepted=sum(accepted),peak_kib=max(resource.getrusage(i).ru_maxrss for i in [0,-1]))),file=sys.stderr)
if __name__=='__main__':main(*sys.argv[1:])
