"""Direct standalone Lean verification with the exact Gate 3 claim definition."""
from pathlib import Path
import sys,os,resource,subprocess
ROOT=Path('bin/tmp/lean-root').read_text().strip()
def check_kernel(data):
    _,hard=resource.getrlimit(resource.RLIMIT_STACK)
    resource.setrlimit(resource.RLIMIT_STACK,(32*1024*1024,hard))
    env=dict(os.environ,LEAN_NUM_THREADS='1')
    p=subprocess.run(['bin/compiled',ROOT],input=data,env=env,capture_output=True,timeout=300)
    if p.returncode or not p.stderr.startswith(b'timing '):
        raise RuntimeError((p.returncode,p.stderr[:500],p.stdout[-100:]))
    meta=list(map(int,p.stderr.split()[1:]))
    outputs=p.stdout.splitlines()
    assert meta[0]==len(outputs)==data.count(b'\n') and set(outputs)<={b'ACCEPT',b'REJECT'}
    return [x==b'ACCEPT' for x in outputs],meta
