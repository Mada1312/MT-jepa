import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import statistics
from evaluate import Path,get,save
base=Path('runs/dev')
rows=[];totals=[]
for s in range(31001,31011):
    name=f'D-{s}.json'
    m=get(base/'prf'/name)
    t=0
    for i,vals in enumerate(m['rounds']):
        t+=sum(vals)
        rows.append(dict(seed=s,step=i+1,**dict(zip(m['fields'],vals))))
    total=[sum(x) for x in zip(*m['rounds'])]
    other=m['outside']
    totals.append(dict(seed=s,**dict(zip(m['fields'],total)),**other,other=m['cpu_ns']-t-sum(other.values()),
                       cpu=m['cpu_ns'],control=get(base/'ref'/name)['cpu_ns']))
save(rows,Path('records/profile_round_ns.csv'))
save(totals,Path('records/profile_seed_ns.csv'))
for k in list(totals[0])[1:]:
    val=sum(o[k] for o in totals)
    print(k,'mean_s',round(val/1e10,5),'percent',round(100*val/sum(o['cpu'] for o in totals),2))
