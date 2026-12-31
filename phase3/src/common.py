import sys,hashlib,json,os,csv,time,subprocess,resource,gzip
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'src')]
from base import get,lines,readcsv,dump,table,check,register,sha
FITS=tuple(range(31001,31011))
SOURCES=[f'D-{i}' for i in FITS]+['BFS']
DEPTHS=(8,10,12,16,32)
MASKS=(50,75,90,95,97,98,99)
N=80
TOTAL=4000
COUNT=len(DEPTHS)*len(MASKS)*36
def log(*args):
    import datetime
    print(datetime.datetime.now(datetime.timezone.utc).isoformat(),*args,flush=True)
def encode(row):
    return json.dumps(row,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n'
def stream(p):
    reader=gzip.open if str(p).endswith('.gz') else open
    with reader(p,'rt') as f:
        for line in f:yield json.loads(line)
def trial(args,src,out,err):
    cpu=lambda:sum(os.times()[2:4])
    with open(src,'rb') as ins,open(out,'xb') as z,open(err,'xb') as e:
        start=time.perf_counter();start_cpu=cpu()
        subprocess.run([sys.executable,'-IB',*map(str,args)],stdin=ins,stdout=z,stderr=e,check=True)
        return dict(wall_s=time.perf_counter()-start,child_cpu_s=cpu()-start_cpu)
