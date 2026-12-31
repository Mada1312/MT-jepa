"""Define the timed schedule before any final invocation."""
import random,json,sys,platform,hashlib,os
from pathlib import Path
import numpy as np
rng=random.Random(380013)
cores=sorted(os.sched_getaffinity(0))
assert len(cores)>=5
schedule=[]
for i in range(10):
    for rep in range(13):
        order=rng.sample(['frozen','policy','original_bfs','fast_bfs'],4)
        schedule.append(dict(seed=i+31001,core=cores[i%5],index=rep,phase='warm' if rep<3 else 'measure',order=order))
Path('records/schedule.json').write_text(json.dumps(schedule,indent=1)+'\n')
data=dict(cpu=next(t for t in open('/proc/cpuinfo') if t.startswith('model name')).strip(),
          logical=cores,os=platform.platform(),python=sys.version,numpy=np.__version__,
          host_hash=hashlib.sha256(platform.node().encode()).hexdigest(),
          threads={k:os.environ[k] for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']})
Path('records/machine.json').write_text(json.dumps(data,indent=2)+'\n')
