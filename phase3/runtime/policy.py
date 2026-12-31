"""V2 variable-arity message model. Inference only. Explicit AST addressing, no graph solver."""
import numpy as np
LABELS=('PROVE','CONTRADICTORY','AMBIGUOUS')
STEPS=32
class Graph:
    def __init__(self,rows,arm):
        self.n=rows[0]['nodes']
        self.width=self.n+2
        self.size=len(rows)*self.width
        self.base=np.arange(len(rows))*self.width
        self.goal=self.base+np.array([r['goal'] for r in rows])
        self.false=self.base+self.n
        self.truth=self.false+1
        self.init=np.zeros(self.size,'f');self.init[self.truth]=1.
        slots=[]
        for i,r in enumerate(rows):
            if r['nodes']!=self.n:raise ValueError('batch must have same layout')
            for k,(a,b) in enumerate(r['edges']):
                role=0 if a==-1 else (2 if b==-2 else 1)
                slots.append((a%self.width,b%self.width,role,k,i))
            slots.extend((j,j,3,-1,i) for j in range(self.n+1))
        a,b,self.role,self.key,member=np.array(slots,dtype=np.int32).T
        self.src=a+self.base[member];self.dst=b+self.base[member]
        if arm=='E3':
            missing=(self.role==1)|(self.role==2)
            self.src[missing]=self.false[member[missing]]
        self.refs=np.arange(len(self.src))
        self.feedback=arm!='E2'
    def pool(self,probs):
        # Winner-take-all pooling keeps the earlier supplied slot on a tie.
        out=np.zeros(self.size,'f')
        np.maximum.at(out,self.dst,probs)
        m=probs==out[self.dst]
        winners=np.full(self.size,len(self.dst),int)
        np.minimum.at(winners,self.dst[m],self.refs[m])
        out[self.truth]=1.
        return out,winners
def step(graph,w,prev):
    x=np.column_stack((prev[graph.src]*2-1,prev[graph.dst]*2-1,w['features'][graph.role]))
    h=np.tanh(x@w['W']+w['b'])
    z=h@w['V']+w['c']
    p=1/(1+np.exp(-np.clip(z,-30,30)))
    s,win=graph.pool(p)
    return s,(x,h,p,win)
def classify(graph,w,s):
    u=np.stack([s[graph.goal],s[graph.false]],1)*2-1
    h=np.tanh(u@w['F']+w['d'])
    logits=h@w['G']+w['e']
    z=np.exp(logits-logits.max(1,keepdims=True))
    return z/z.sum(1,keepdims=True),(u,h)
def decode(g,i,label,history):
    if label==2:return []
    node=g.goal[i] if label==0 else g.false[i]
    path=[]
    for winners in reversed(history):
        edge=winners[node]
        if edge>=len(g.key):return []
        if g.key[edge]>=0:path.append(int(g.key[edge]))
        node=g.src[edge]
        if node==g.truth[i]:return path[::-1]
    return []
def run(rows,w,arm,full=False):
    g=Graph(rows,arm);s=g.init;history=[];states=[]
    for _ in range(STEPS):
        s,cache=step(g,w,s if g.feedback else g.init)
        history.append(cache[-1]);states.append(s)
    probs,_=classify(g,w,s)
    out=[]
    for i,label in enumerate(probs.argmax(1)):
        out.append(dict(label=LABELS[label],path=decode(g,i,label,history),confidence=float(probs[i,label])))
        if full:
            begin=g.base[i]
            out[-1]['trajectory']=[t[begin:begin+g.n+1].tolist() for t in states]
    return out
def term(path):
    if not path:return ''
    ans=f'h{path[0]}'
    for k in path[1:]:ans=f'h{k} ({ans})'
    return ans
