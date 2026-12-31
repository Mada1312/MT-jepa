from common import *
sys.path.insert(0,str(ROOT/'reference/v2/eval'))
import seal
from programs import execute
seal.N=N
FAMILIES=seal.FAMILIES
LANG=[seal.language(i) for i in range(6)]
assert len(LANG)==6 and all(len(set(atoms))==N for sign,atoms in LANG)
def statement(row,idx):
    return seal.header(row['id'],*LANG[idx],row['edges'],row['goal'])
def identify(row):
    head=row['statement'].split(' (h0 : ',1)[0]
    index,=[i for i,(sign,atoms) in enumerate(LANG) if head=='theorem q'+row['id']+' '+sign]
    assert row['statement']==statement(row,index)
    return index
