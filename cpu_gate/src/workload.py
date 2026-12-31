"""Cost data generation, independent of model, scores and timing."""
from pathlib import Path
import sys,random,hashlib,json,gzip,os
home=Path.cwd()
ref=home.parent/'phase3'
sys.path.insert(0,str(ref/'src'))
from seal_holdout import groups,exclusions
from common import encode,stream,sha
from design import make

def generate(name,seed,used):
    dest=home/'runs'/name
    dest.mkdir()
    rng=random.Random(seed)
    before=len(used)
    cases=[]; skips=0
    with gzip.GzipFile(str(dest/'omitted.gz'),'xb',mtime=0,compresslevel=1) as fp:
        for spec in groups():
            for _ in range(128):
                result=make(rng,*spec,used)
                if result:break
                skips+=1
            assert result
            pair,hidden=result
            fp.write(encode([pair[0][1]['pair'],hidden]).encode())
            cases.extend(pair)
    rng.shuffle(cases)
    assert len(cases)==len(used)-before==len({x['id'] for x,_ in cases})==1260
    for k,leaf in enumerate(['public','key']):
        with (dest/leaf).open('x') as f:
            for pair in cases:f.write(encode(pair[k]))
    return dict(seed=seed,excluded=before,duplicates=skips,count=len(cases),
                files={p.name:sha(p) for p in sorted(dest.iterdir())})

os.chdir(ref)
used=exclusions()
used.update(r['canonical'] for r in stream('eval/gold.jsonl'))
for name,seed in [('dev',380011),('final',380012)]:
    out=generate(name,seed,used)
    (home/'records'/(name+'.json')).write_text(json.dumps(out,indent=2)+'\n')
    print(name,out,flush=True)
