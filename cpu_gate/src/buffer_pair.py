import sys,os,time,json,random,subprocess
from pathlib import Path
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sweep import command,cpu
base=Path('runs/dev')
rng=random.Random(380010)
os.sched_setaffinity(0,{8})
for s in range(31001,31011):
    name=f'D-{s}';ref=(base/'ref'/name).read_bytes()
    for mode in rng.sample(['ref','buffer'],2):
        start=cpu()
        with (base/'public').open('rb') as f:
            p=subprocess.run(command(mode,name,'dev'),stdin=f,capture_output=True,check=True)
        cost=cpu()-start
        assert p.stdout==ref
        r=json.loads(p.stderr)
        print(json.dumps(dict(seed=s,mode=mode,cpu_s=r['cpu_ns']/1e9,kib=r['peak_kib'],full_s=cost,match=True)),flush=True)
