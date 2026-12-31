"""Lean checks submitted applications in the entire visible context. No oracle imports."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
from languages import identify
def payload(row,p):
    assert row['id']==p['id'] and p['label'] in ('PROVE','CONTRADICTORY','AMBIGUOUS')
    if p['label']=='AMBIGUOUS':return None
    family=identify(row);n=len(row['edges'])
    path=p['path']
    if not path or not all(type(k)==int and 0<=k<n for k in path):return None
    term=''.join(f'h{i} (' for i in reversed(path[1:]))+f'h{path[0]}'+')'*(len(path)-1)
    if p['term']!=term:return None
    dst=row['goal']+2 if p['label']=='PROVE' else 0
    ns=[family,dst,n]+[i+2 for pair in row['edges'] for i in pair]+path
    return (' '.join(map(str,ns))+'\n').encode()
def kernel(jobs):
    home=Path(Path('tmp/lean-root').read_text().strip())
    exe=home/'bin/lean'
    cmd=[str(exe),'-j1','-s32768','--run','cert/Kernel.lean']
    proc=subprocess.run(cmd,input=b''.join(jobs),capture_output=True,timeout=1700)
    if proc.returncode or proc.stderr:raise RuntimeError((proc.returncode,proc.stderr[:600],proc.stdout[-300:]))
    res=proc.stdout.splitlines()
    assert len(res)==len(jobs) and set(res)<={b'ACCEPT',b'REJECT'}
    return [s==b'ACCEPT' for s in res]
def clock():
    r=resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time()+r.ru_utime+r.ru_stime
def one(name):
    start=clock();wall=time.perf_counter()
    predictions=lines(f'predictions/{name}.jsonl')
    jobs=[];indices=[]
    for i,(row,p) in enumerate(zip(stream('eval/visible.jsonl'),predictions,strict=True)):
        task=payload(row,p)
        if task is not None:
            jobs.append(task);indices.append(i)
    checkstart=clock()
    result=kernel(jobs) if jobs else []
    cost=clock()-checkstart
    mapping=dict(zip(indices,result))
    here=Path('certified')/name;here.mkdir()
    with (here/'checks.jsonl').open('x') as f,(here/'hybrid.jsonl').open('x') as h:
        for i,p in enumerate(predictions):
            ok=mapping.get(i,False);rejected=p['label']!='AMBIGUOUS' and not ok
            f.write(encode(dict(id=p['id'],sent=i in mapping,accepted=ok)))
            answer=dict(p,label='ABSTAIN',path=[],term='') if rejected else p
            h.write(encode(answer))
    report=dict(name=name,submitted=len(jobs),accepted=sum(result),input_sha256=hashlib.sha256(b''.join(jobs)).hexdigest(),
        kernel_cpu_s=cost,online_extra_cpu_s=clock()-start,online_extra_wall_s=time.perf_counter()-wall,
        controller_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        lean_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
    dump(here/'cost.json',report)
def main():
    check('freeze.sha256');check('weights.sha256');check('predictions.sha256')
    assert sha('eval/visible.jsonl')+'  eval/visible.jsonl' in Path('eval.sha256').read_text().splitlines()
    assert not Path('certificates.sha256').exists()
    root=Path('certified');root.mkdir(exist_ok=True)
    log('post-lock verification',sha('predictions.sha256'))
    for name in SOURCES:
        if (root/name/'cost.json').exists():continue
        log('kernel start',name)
        subprocess.run([sys.executable,'-IB',__file__,name],check=True)
        log('kernel end',name,'cpu',get(root/name/'cost.json')['online_extra_cpu_s'])
    register('certificates.sha256',list(root.glob('*/*.json*')))
    log('certificates locked',sha('certificates.sha256'))
if __name__=='__main__':
    if len(sys.argv)==1:main()
    else:
        assert sys.argv[1] in SOURCES and Path('predictions.sha256').exists()
        one(sys.argv[1])
