"""Closed, local graph inference. One independent visible input per line, no theorem solver."""
import sys,os,json,resource,time,subprocess,socket,hashlib
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from policy import run,term
def accept(r):
    if type(r)!=dict or set(r)!={'id','nodes','edges','goal','statement'}:raise ValueError('visible schema only')
    if type(r['nodes'])!=int or not 1<=r['nodes']<=4096 or not 0<=r['goal']<r['nodes']:raise ValueError('bad address')
    if len(r['edges'])>10000:raise ValueError('graph too large')
    if not all((a==-1 or 0<=a<r['nodes']) and (b==-2 or 0<=b<r['nodes']) for a,b in r['edges']):raise ValueError('edge address')
def guard(name,args):
    if name in ('open','os.system','subprocess.Popen','import','ctypes.dlopen') or name.startswith('socket.'):
        raise PermissionError('blocked '+name)
def controls():
    base={'nodes':2,'edges':[[-1,0],[0,1]],'goal':1,'id':'smoke','statement':'unit'}
    checks={}
    probes={'gold_file':lambda:open('eval/gold.jsonl','rb'),'solver':lambda:subprocess.Popen(['lean','--version']),
            'net':lambda:socket.socket(),'future_label':lambda:accept(dict(base,label='PROVE'))}
    for k,test in probes.items():
        try:test()
        except (PermissionError,ValueError) as e:checks[k]=str(e)
        else:raise AssertionError(k)
    print(json.dumps(checks))
def main():
    arm,ck=sys.argv[1:3]
    with np.load(ck,allow_pickle=False) as z:w={k:z[k] for k in ['features','W','b','V','c','F','d','G','e']}
    if arm=='Z':
        for k in w:
            if k!='features':w[k].fill(0)
    sys.addaudithook(guard)
    if '--negative' in sys.argv:return controls()
    cpu=time.process_time_ns();wall=time.perf_counter_ns();elapsed=[]
    for line in sys.stdin:
        start=time.process_time_ns()
        r=json.loads(line);accept(r)
        o=run([r],w,arm,full='--trace' in sys.argv)[0]
        o.update(id=r['id'],term=term(o['path']))
        print(json.dumps(o,allow_nan=False,separators=(',',':')))
        elapsed.append(time.process_time_ns()-start)
    end=time.process_time_ns()
    print(json.dumps(dict(n=len(elapsed),cpu_ns=end-cpu,wall_ns=time.perf_counter_ns()-wall,
        peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,row_ns=elapsed)),file=sys.stderr)
if __name__=='__main__':main()
