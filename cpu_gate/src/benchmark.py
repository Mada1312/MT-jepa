"""Paired benchmark. Only visible inputs run here, no scoring data."""
import sys,os,hashlib,resource,json,time,tempfile,subprocess
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sweep import command,cpu,sha
ROOT=Path('runs/final')
TMP=Path('bin/work').read_text().strip()
def write(p,d):
    with p.open('x') as fp:
        json.dump(d,fp,separators=(',',':'))
        fp.write('\n');fp.flush();os.fsync(fp.fileno())
def invoke(cmd,out):
    with (ROOT/'public').open('rb') as inp,out.open('xb') as f:
        tic=time.perf_counter();cost=cpu()
        proc=subprocess.run(cmd,stdin=inp,stdout=f,stderr=subprocess.PIPE,timeout=350)
        full=cpu()-cost;wall=time.perf_counter()-tic
    if proc.returncode:raise RuntimeError((cmd,proc.returncode,proc.stderr[-1500:]))
    r=json.loads(proc.stderr)
    assert r['n']==1260 and r['cpu_ns']>0
    r.update(sha256=sha(out),full_s=full,elapsed_s=wall)
    return r
def committed(job,name,folder):
    cmd=command('batch' if job=='policy' else 'ref',name,'final')
    if job=='original_bfs':cmd=command('ref','BFS','final')
    if job=='fast_bfs':cmd=command('native_bfs','BFS','final')
    return invoke(cmd,folder/job)
def record(d,scratch,base,idx):
    for job in ['frozen','policy','hybrid','original_bfs','fast_bfs','checks']:
        data=(scratch/job).read_bytes()
        if idx==0:
            with (base/job).open('xb') as f:f.write(data)
        else:assert (base/job).read_bytes()==data,(job,idx,'nondeterministic')
    a=(scratch/'frozen').read_bytes()
    assert a==(scratch/'policy').read_bytes()==(scratch/'hybrid').read_bytes()
    assert (scratch/'original_bfs').read_bytes()==(scratch/'fast_bfs').read_bytes()
    assert d['hybrid']['sent']==d['hybrid']['accepted']==1050
def trial(row,base):
    idx=row['index'];name=base.name;d={}
    with tempfile.TemporaryDirectory(dir=TMP) as tmp:
        f=Path(tmp)
        for j in row['order']:
            d[j]=committed(j,name,f)
            if j=='policy':
                lock=base/f'{idx:02d}.lock'
                write(lock,dict(sha=d[j]['sha256'],when=time.time_ns()))
                args=['src/channel.py',f/'policy',f/'checks']
                d['hybrid']=invoke([sys.executable,'-IB',*map(str,args)],f/'hybrid')
                d['hybrid']['check_sha']=sha(f/'checks')
        record(d,f,base,idx)
    write(base/f'{idx:02d}.json',dict(**row,paths=d,equal=True))
    print(name,idx,row['phase'],*[round(d[k]['cpu_ns']/1e9,4) for k in
          ['frozen','policy','original_bfs','fast_bfs','hybrid']],flush=True)
def worker(subset):
    os.sched_setaffinity(0,{subset[0]['core']})
    for row in subset:
        assert os.sched_getaffinity(0)=={row['core']}
        base=ROOT/'trials'/('D-'+str(row['seed']));base.mkdir(exist_ok=True)
        completed=base/f"{row['index']:02d}.json"
        if completed.exists():
            assert json.loads(completed.read_bytes())['equal']
            continue
        trial(row,base)
def main():
    subprocess.run(['sha256sum','-c','--quiet','records/freeze.sha256'],check=True)
    assert sha(ROOT/'public')==json.loads(Path('records/final.json').read_bytes())['files']['public']
    (ROOT/'trials').mkdir(exist_ok=True)
    schedule=json.loads(Path('records/schedule.json').read_bytes())
    cores=sorted(set(r['core'] for r in schedule))
    groups=[[r for r in schedule if r['core']==c] for c in cores]
    with ProcessPoolExecutor(len(cores)) as pool:list(pool.map(worker,groups))
    with Path('records/bench.sha256').open('x') as f:
        for p in sorted((ROOT/'trials').glob('*/*')):f.write(sha(p)+'  '+str(p)+'\n')
if __name__=='__main__':main()
