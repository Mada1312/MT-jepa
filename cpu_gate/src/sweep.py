"""Offline launch, no targets passed to the predictor. One process per seed."""
from pathlib import Path
import json,os,sys,hashlib,resource,subprocess,time
from concurrent.futures import ProcessPoolExecutor
base=Path('..')/'phase3'
def ck(name):return base/'weights'/name/'168.npz'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def command(mode,name,part):
    if mode=='ref':
        args=[base/'frozen/conventional.py'] if name=='BFS' else [base/'runtime/cli.py','E5',ck(name)]
    elif mode=='prf':args=['src/profile_rounds.py',ck(name)]
    elif mode=='compact':args=['src/shrink.py','runs/'+part+'/ref/'+name]
    elif mode=='compiled':args=['src/kernel_compiled.py',name,part,'ref']
    elif mode=='fastcert':args=['src/channel.py',f'runs/{part}/batch/{name}',f'runs/{part}/fastcert/{name}.checks']
    elif mode in ('cert_old','cert_compact'):args=['src/kernel_old.py',name,part,'ref' if mode=='cert_old' else 'compact']
    elif mode in ('single','batch','native_bfs'):args=['src/packed.py',ck(name),mode]
    else:args=['src/predict.py',ck(name),mode]
    return [sys.executable,'-IB',*map(str,args)]
def cpu():
    r=resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime+r.ru_stime
def one(job):
    part,mode,name,core=job
    os.sched_setaffinity(0,{core})
    root=Path('runs')/part
    out=root/mode/name
    cmd=command(mode,name,part)
    with (root/'public').open('rb') as inp,out.open('xb') as fp:
        t=time.perf_counter();p=cpu()
        proc=subprocess.run(cmd,stdin=inp,stdout=fp,stderr=subprocess.PIPE)
        wall=time.perf_counter()-t;full=cpu()-p
    if proc.returncode:
        print(proc.stderr.decode()[-1500:],flush=True)
        raise RuntimeError((name,mode,proc.returncode))
    meta=json.loads(proc.stderr)
    meta.update(full_s=full,elapsed_s=wall,sha256=sha(out),mode=mode,part=part,source=name,core=core)
    (out.parent/(name+'.json')).write_text(json.dumps(meta)+'\n')
    print(mode,name,meta['n'],round(meta['cpu_ns']*1e-9,4),meta['sha256'][:10],flush=True)
def sweep(part,mode):
    folder=Path('runs')/part/mode
    folder.mkdir()
    names=['D-'+str(s) for s in range(31001,31011)]
    if mode=='ref':names+=['BFS']
    if mode=='native_bfs':names=['BFS']
    cores=range(5)
    jobs=[(part,mode,n,i%len(cores)) for i,n in enumerate(names)]
    with ProcessPoolExecutor(len(cores)) as pool:list(pool.map(one,jobs))
    with (folder/'LOCK').open('x') as fp:
        for n in names:fp.write(sha(folder/n)+'  '+n+'\n')
if __name__=='__main__':sweep(*sys.argv[1:])
