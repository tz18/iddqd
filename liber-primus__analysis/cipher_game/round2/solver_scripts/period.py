from load import *
import numpy as np
F=np.array(flat(CT)); W=words(CT)
def ioc_groups(x,g):
    tot=0; pairs=0
    for v in np.unique(g):
        c=np.bincount(x[g==v],minlength=29); n=c.sum(); tot+=(c*(c-1)).sum(); pairs+=n*(n-1)
    return tot/pairs*29 if pairs else 0
d=np.array([F[0]]+[(F[i]-F[i-1])%29 for i in range(1,len(F))])
# position indices
gi=np.arange(len(F))
inw=np.array([j for w in W for j in range(len(w))])
widx=np.array([k for k,w in enumerate(W) for j in w])
nz=d!=0
for name,x in [('raw',F),('d',d)]:
  for idxn,idx in [('global',gi),('wordidx',widx)]:
    res=[(ioc_groups(x,idx%P),P) for P in range(1,201)]
    res.sort(reverse=True); print(name,idxn,[(round(a,3),b) for a,b in res[:6]])
