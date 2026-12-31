import hashlib
def hashed(t):return hashlib.sha256(t.encode()).hexdigest()
def signature(row):
    n=row['nodes'];a=[[] for _ in range(n+2)];b=[[] for _ in a]
    for u,v in row['edges']:a[u].append(v);b[v].append(u)
    c=['v']*n+['F','T'];c[row['goal']]='goal'
    def neighbors(ix):return ','.join(sorted(c[i] for i in ix))
    for _ in range(6):
        c=[hashed(q+'>'+neighbors(a[i])+'<'+neighbors(b[i])) for i,q in enumerate(c)]
    return hashed('|'.join(sorted(c)))
def statement(row):
    def atom(k):return 'False' if k==-2 else 'p '+str(k)
    h='theorem q'+row['id']+' (p : Nat → Prop) '
    for i,(a,b) in enumerate(row['edges']):
        h+=f"(h{i} : "+('' if a==-1 else atom(a)+' → ')+atom(b)+') '
    return h+': '+atom(row['goal'])
