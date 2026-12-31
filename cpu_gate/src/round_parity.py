import sys,os,itertools,hashlib,json,resource
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import packed as net
import numpy as np
from policy import Graph,step
from cli import guard
def run():
    seed=sys.argv[1];lib=net.load('model');buf=net.allocate(64)
    with np.load(f'../phase3/weights/D-{seed}/168.npz') as z:w={k:z[k] for k in 'features W b V c F d G e'.split()}
    stream=sys.stdin.buffer
    before=hashlib.sha256();after=hashlib.sha256()
    n=0;diff=np.zeros(32,'i');mismatches=np.zeros(32,'i')
    sys.addaudithook(guard)
    while lines:=list(itertools.islice(stream,64)):
        net.parse(lib,b''.join(lines),len(lines))
        debug=np.empty((32,len(lines),82),'f')
        net.predict(lib,w,buf,len(lines),debug)
        for i,line in enumerate(lines):
            g=Graph([json.loads(line)],'E5');s=g.init
            for t in range(32):
                s,_=step(g,w,s)
                before.update(s);after.update(debug[t,i])
                bad=np.count_nonzero(s.view('i')!=debug[t,i].view('i'))
                diff[t]+=bad;mismatches[t]+=int(bad!=0)
            n+=1
    print(json.dumps(dict(seed=int(seed),n=n,reference=before.hexdigest(),batched=after.hexdigest(),
        different_values=diff.tolist(),different_states=mismatches.tolist(),cpu_s=net.now()/1e9)),flush=True)
run()
