"""Pre-measurement invariant checks. No evaluation on the frozen Gate 3 inputs."""
from pathlib import Path
import csv,json,hashlib
dev=Path('runs/dev')
def rows(mode):return list(csv.DictReader(open(f'records/dev-{mode}.csv')))
def zero(row):
    return all(int(row[k])==0 for k in ['wrong','unjustified','invalid']) and row['answerable']==row['correct'] and row['ambiguous']==row['justified']
def digest(b):return hashlib.sha256(b).hexdigest()
def exact(mode):
    rs=rows(mode)
    assert all(zero(row) for row in rs)
    allrows=[r for r in rs if r['dimension']=='all']
    assert len(allrows)==(1 if mode=='native_bfs' else 11 if mode=='ref' else 10)
    for r in allrows:
        expected='compact' if mode=='cert_compact' else 'ref'
        if mode!='compact':assert (dev/mode/r['name']).read_bytes()==(dev/expected/r['name']).read_bytes()
        if mode.startswith('cert') or mode in ['compiled','fastcert']:
            meta=json.loads((dev/mode/(r['name']+'.json')).read_bytes())
            assert meta['sent']==meta['accepted']==1050
            if mode!='cert_old':assert (dev/mode/(r['name']+'.checks')).read_bytes()==(dev/'cert_old'/(r['name']+'.checks')).read_bytes()
    print(mode,'scored',sum(int(r['n']) for r in allrows),'wrong or unjustified 0, byte changes',sum(int(r['byte_diff']) for r in allrows))
def dev_checks():
    for mode in ['ref','prf','compact','cert_old','cert_compact','buffer','single','batch','native_bfs','compiled','fastcert']:exact(mode)
    st=list(map(json.loads,open('records/state-audit.jsonl')))
    assert len(st)==10 and all(r['reference']==r['batched'] and r['n']==1260 for r in st)
    print('all hidden state float bits identical',sum(r['n']*32*82 for r in st))
    for line in Path('logs/transport-parity.log').read_text().splitlines()[1:]:
        seed,n,h=line.split()
        assert n=='1050' and json.loads((dev/'fastcert'/('D-'+seed+'.json')).read_bytes())['input_sha']==h
    print('All full-context payloads and kernel decisions match')
if __name__=='__main__':dev_checks()
