"""Verify only submitted proof terms, independently of the proposer."""
import sys,ctypes as ct,time,json,resource,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from leanrun import check_kernel
def clock():
    r=resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time()+r.ru_utime+r.ru_stime
def encoded(x):return (json.dumps(x,separators=(',',':'),allow_nan=False)+'\n').encode()
class Channel:
    def __init__(self):
        self.lib=ct.CDLL(str(Path('bin/channel.so').resolve()))
        self.lib.new_channel.restype=ct.c_void_p
        self.lib.close_channel.argtypes=[ct.c_void_p]
        self.lib.close_channel.restype=None
        self.lib.payload.argtypes=[ct.c_void_p,ct.c_char_p,ct.c_size_t,ct.c_char_p,ct.c_int,
                                  ct.POINTER(ct.c_int),ct.c_int]
        self.lib.payload.restype=ct.c_char_p
        self.ctx=self.lib.new_channel()
    def close(self):self.lib.close_channel(self.ctx)
    def message(self,line,p):
        key=p['id'].encode()
        if len(key)!=24 or line[7:31]!=key:raise ValueError('wrong row')
        label=['PROVE','CONTRADICTORY','AMBIGUOUS'].index(p['label'])
        if label==2:return None
        path=p['path']
        if not 1<=len(path)<=32 or not all(type(i)==int and 0<=i<2000 for i in path):return None
        term=''.join(f'h{i} (' for i in reversed(path[1:]))+f'h{path[0]}'+')'*(len(path)-1)
        if p['term']!=term:return None
        arr=(ct.c_int*len(path))(*path)
        msg=self.lib.payload(self.ctx,line,len(line),key,label,arr,len(path))
        if msg is None:raise ValueError('inconsistent header, slot or id')
        return msg
def jobs(channel,probe):
    tasks=[];indices=[];items=[]
    with open(probe,'rb') as f:
        for i,(line,raw) in enumerate(zip(sys.stdin.buffer,f,strict=True)):
            p=json.loads(raw);items.append(p)
            msg=channel.message(line,p)
            if msg is not None:tasks.append(msg);indices.append(i)
    return b''.join(tasks),indices,items
def respond(items,indices,outcomes,target):
    accepted=dict(zip(indices,outcomes,strict=True))
    with open(target,'xb') as f:
        for i,p in enumerate(items):
            ok=accepted.get(i,False)
            f.write(encoded(dict(id=p['id'],sent=i in accepted,accepted=ok)))
            if p['label']!='AMBIGUOUS' and not ok:p=dict(p,label='ABSTAIN',path=[],term='')
            sys.stdout.buffer.write(encoded(p))
    sys.stdout.flush()
def main(probe,target):
    t=clock();lib=Channel();msgs,ix,items=jobs(lib,probe);lib.close()
    before=clock()
    results,timing=check_kernel(msgs) if msgs else ([],[0]*4)
    end=clock()
    respond(items,ix,results,target)
    peak=resource.getrusage(-1).ru_maxrss
    meta=dict(n=len(items),cpu_ns=round((clock()-t)*1e9),kernel_s=end-before,prepare_s=before-t,
        sent=len(ix),accepted=sum(results),phases_ns=timing,input_sha=hashlib.sha256(msgs).hexdigest(),
        peak_kib=max(peak,resource.getrusage(0).ru_maxrss),parent_kib=resource.getrusage(0).ru_maxrss)
    print(json.dumps(meta),file=sys.stderr)
if __name__=='__main__':main(*sys.argv[1:])
