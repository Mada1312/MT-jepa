import csv,hashlib,json,os,sys,time,subprocess,resource
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'src')]
SEEDS=(31001,31002,31003)
ARMS='ABCD'
DEPTH=(2,4,6,8)
DEV=(6,8,10,12)
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def get(p):return json.loads(Path(p).read_bytes())
def lines(p):return list(map(json.loads,Path(p).read_text().splitlines()))
def readcsv(p):return list(csv.DictReader(open(p)))
def dump(p,data):Path(p).write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def write(p,rs):
    with open(p,'x') as fp:
        for r in rs:fp.write(json.dumps(r,separators=(',',':'),allow_nan=False,ensure_ascii=False)+'\n')
def table(p,rows):
    with open(p,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def register(p,paths):
    with open(p,'x') as fp:
        for f in sorted(set(map(str,paths))):fp.write(f'{sha(f)}  {f}\n')
def check(p):
    for s in Path(p).read_text().splitlines():
        h,f=s.split('  ',1);assert h==sha(f),f
def arms():
    for seed in SEEDS:
        for arm in ARMS:yield arm,seed,f'{arm}-{seed}'
