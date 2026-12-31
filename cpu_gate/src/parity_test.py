import sys
from pathlib import Path
sys.path[:0]=[str(Path('src').resolve()),str(Path('../phase3/runtime').resolve())]
import numpy as np
from policy import run,term
from predict import buffered
def test():
    for seed in range(31001,31011):
        with np.load(f'../phase3/weights/D-{seed}/168.npz') as z:w={k:z[k] for k in 'features W b V c F d G e'.split()}
        for edges in [[[-1,1],[1,0],[1,0],[0,1]],[[-1,1],[1,-2]],[[0,1]],[]]:
            r={'edges':edges,'nodes':80,'goal':0}
            a=run([r],w,'E5')[0]
            b=buffered(r,w)
            assert a==b,(seed,a,b)
    print('all seeds / duplicate edge tie / cycle / false / absent / empty OK')
test()
