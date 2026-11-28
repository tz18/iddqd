from load import *
import numpy as np
F=np.array(flat(CT)); W=words(CT); n=len(F)
def chain(seq, start=0): return [ (seq[i]-(seq[i-1] if i else start))%29 for i in range(len(seq))]
d=np.array(chain(F)); s=np.array([F[0]]+[(F[i]+F[i-1])%29 for i in range(1,n)])
dw=np.array([x for w in W for x in chain(w)]); dc=np.array([x for c in CT for x in chain(flat([c]))])
gi=np.arange(n); inw=np.array([j for w in W for j in range(len(w))]); widx=np.array([k for k,w in enumerate(W) for j in w])
inc=np.array([j for c in CT for j in range(len(flat([c])))])
P=np.array(PR,dtype=np.int64); nat=np.arange(1,len(P)+1)
raw={'prime':P,'tot':P-1,'p+1':P+1,'nat':nat,'sq':nat*nat,'tri':nat*(nat+1)//2,'gp':np.array(VAL*700)[:len(P)],'gap':np.diff(P,append=P[-1]+2)}
S={k+'_nz':(v%29)[(v%29)!=0] for k,v in raw.items()}
inv=np.array([0]+[pow(i,-1,29) for i in range(1,29)])
# power table: x^(1/e) for e coprime to 28
g=2
lg=np.zeros(29,int); x=1
for e in range(28): lg[x]=e; x=x*g%29
ex=np.array([pow(g,e,29) for e in range(28)])
def root(x,e):
    out=np.zeros_like(x); m=x!=0; ei=np.array([pow(int(v),-1,28) if np.gcd(int(v),28)==1 else 0 for v in range(28)])
    out[m]=ex[(lg[x[m]]*ei[e[m]%28])%28]; return out
def ioc(x):
    c=np.bincount(x,minlength=29); m=c.sum(); return (c*(c-1)).sum()/(m*(m-1))*29
best=[]
for xn,x in [('c',F),('d',d),('s',s),('dw',dw),('dc',dc)]:
  for idn,idx in [('g',gi),('w',widx),('inw',inw),('inc',inc)]:
    for sn,st in S.items():
      maxoff=len(st)-idx.max()-2
      if idn!='g': maxoff=min(maxoff,3000)
      for off in range(0,maxoff,1):
        k=st[idx+off]
        v1=ioc((x*inv[k])%29); v2=ioc((x-k)%29); v3=ioc((k-x)%29); v4=ioc((x+k)%29)
        m=np.gcd(k%28,28)==1
        v5=ioc(root(x[m],k[m]%28)) if m.sum()>200 else 0
        for v,op in ((v1,'mul'),(v2,'sub'),(v3,'ksub'),(v4,'add'),(v5,'pow')):
          if v>1.2: best.append((round(v,3),xn,idn,sn,off,op))
best.sort(reverse=True); print(best[:20]); print(len(best))
