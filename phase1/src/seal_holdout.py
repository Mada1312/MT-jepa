"""Executable only after the weight manifest exists. Never called from inference."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
import random,collections
from design import PROVE,TRAP,AMB,make
def groups():
    for j,d in enumerate(DEPTHS):
        for i,m in enumerate(MASKS):
            for f in range(6):
                a,b=(PROVE,TRAP) if (i+j+f)%2==0 else (TRAP,PROVE)
                for pair in [(a,b),(a,a),(b,AMB)]:yield d,m,f,pair
def exclusions():
    seen={r['canonical'] for r in readcsv('data/exclusions.csv')}
    for s in ['train','dev']:seen.update(x['canonical'] for x in stream('data/'+s+'.targets.jsonl'))
    return seen
def run():
    check('freeze.sha256');check('weights.sha256')
    assert len(Path('weights.sha256').read_text().splitlines())==len(FITS)
    root=Path('eval');root.mkdir()
    seed=sha('weights.sha256')
    log('start generation only after freeze',seed)
    rng=random.Random(int(seed,16))
    used=exclusions();initial=len(used);cases=[];skipped=0
    with gzip.GzipFile('eval/hidden.jsonl.gz','xb',mtime=0,compresslevel=3) as out:
        for args in groups():
            for _ in range(128):
                item=make(rng,*args,used)
                if item:break
                skipped+=1
            assert item
            pair,hidden=item
            out.write(encode(dict(pair=pair[0][1]['pair'],hidden=hidden)).encode())
            cases.extend(pair)
    rng.shuffle(cases)
    assert len(cases)==COUNT==len(used)-initial==len(set(r['id'] for r,g in cases))
    assert collections.Counter(y['label'] for x,y in cases)=={PROVE:525,TRAP:525,AMB:210}
    with open('eval/visible.jsonl','x') as a,open('eval/gold.jsonl','x') as b:
        for x,y in cases:a.write(encode(x));b.write(encode(y))
    dump(root/'contract.json',dict(prng_hex=seed,excluded_signatures=initial,collision_pairs=skipped,
        cases=len(cases),atoms=N,designated=TOTAL,visible={m:TOTAL*(100-m)//100 for m in MASKS}))
    register('eval.sha256',list(root.glob('*')))
    log('sealed',sha('eval.sha256'),'rows',len(cases),'prior',initial,'duplicate candidates',skipped)
if __name__=='__main__':run()
