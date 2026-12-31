"""Compute report tables from locked ledgers only."""
from pathlib import Path
import csv,json,statistics as st

from html import escape
rec=Path('records')
def read(f):return list(csv.DictReader((rec/f).open()))
def load(f):return json.loads((rec/f).read_text())
dist={(r['seed'],r['metric']):r for r in read('distributions.csv')}
def val(k,seed='pooled',stat='median'):return float(dist[str(seed),k][stat])
all_rows=read('rounds.csv')
measured=[r for r in all_rows if r['phase']=='measure']
seeds=sorted(set(r['seed'] for r in measured))
depth=read('per-seed-depth.csv')
accuracy=read('final-scores.csv')
latent=read('latency.csv')
def num(x,d=0):
    text=f'{x:,.{d}f}' if isinstance(x,(int,float)) else str(x)
    return '<bdi dir="ltr">'+escape(text)+'</bdi>'
def sec(x):return num(x,4)
def rat(x):return num(f'{x:.3f}×')
def frac(a,b):return num(f'{a:,}/{b:,}')
def pct(x):return num(f'{x*100:.2f}%')
def p(s):return '<p>'+s+'</p>'
def h(s):return '<h2>'+s+'</h2>'
def box(s,kind='green'):return '<div class="box '+kind+'">'+s+'</div>'
def table(cols,rows):
    def row(r,tag='td'):return '<tr>'+''.join(f'<{tag}>{z}</{tag}>' for z in r)+'</tr>'
    return '<div class="scroll"><table><thead>'+row(cols,'th')+'</thead><tbody>'+''.join(row(r) for r in rows)+'</tbody></table></div>'
def total(rs,k):return sum(int(r[k]) for r in rs)
def only(rs,k,v):return [r for r in rs if r[k]==v]
def agg(name):return [r for r in read('dev-'+name+'.csv') if r['name']!='BFS' and r['dimension']=='all']
def cost(name):return st.median(float(r['cpu_s']) for r in read('dev-'+name+'-cost.csv') if r['name']!='BFS')
def series(name):return [json.loads(f.read_bytes()) for f in sorted(Path('runs/dev',name).glob('D*.json'))]
def groupmetric(stem):return [val(stem,s) for s in seeds]
def gate(path,b):
    rs=groupmetric(path+'_vs_'+b+'_cpu')
    n=sum(r<=0.85 for r in rs)
    return ['النموذج' if path=='policy' else 'الهجين','الأصلي' if b=='original_bfs' else 'المسرّع',
        rat(val(path+'_vs_'+b+'_cpu')),frac(n,len(rs)),num('PASS' if n==len(rs) else 'FAIL')]
def pathrow(k,label):
    q=lambda v:sec(val(k+'_cpu',stat=v))
    return [label,q('median'),q('q1'),q('q3'),q('iqr'),sec(val(k+'_full')),num(val(k+'_peak',stat='maximum')/1024,1)]
def elapsed():
    rows=[]
    for s in seeds:
        v=lambda k:val(k,s)
        rows.append([num(s)]+[sec(v(k+'_cpu')) for k in ('original_bfs','fast_bfs','frozen','policy','hybrid')]+
            [rat(v('speedup')),rat(v('policy_vs_fast_bfs_cpu'))])
    return rows
def count(s):
    ds=sorted(only(depth,'seed',s),key=lambda d:int(d['level']))
    return [num(s)]+[frac(int(x['correct']),int(x['answerable'])) for x in ds]+[
        frac(total(ds,'justified'),total(ds,'ambiguous')),num(total(ds,'wrong')),num(total(ds,'unjustified'))]
def maskrows():
    rows=[x for x in accuracy if x['dimension']=='mask' and x['name']=='policy']
    for m in sorted({r['level'] for r in rows},key=int):
        by=only(rows,'level',m)
        values={tuple(int(row[k]) for k in ['correct','answerable','justified','ambiguous','wrong','unjustified']) for row in by}
        assert len(values)==1 and len(by)==len(seeds)
        good,allq,a,b,x,y=values.pop()
        yield [num(m+'%'),num(4000*(100-int(m))//100),frac(good,allq),frac(a,b),num(x),num(y)]
