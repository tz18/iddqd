from load import *
import numpy as np
F=np.array(flat(CT)); n=len(F)
d=np.array([F[0]]+[(F[i]-F[i-1])%29 for i in range(1,n)])
allc=np.array([r['c'] for r in R]); solp=np.array([r['p'] for r in R if r.get('p') is not None])
inv=np.array([0]+[pow(i,-1,29) for i in range(1,29)])
def ioc(x):
    c=np.bincount(x,minlength=29); m=c.sum(); return (c*(c-1)).sum()/(m*(m-1))*29
best=[]
for kn,K in [('lp',allc),('lprev',allc[::-1]),('sol',solp),('solrev',solp[::-1]),('lpgp',np.array([VAL[x] for x in allc])%29),('solgp',np.array([VAL[x] for x in solp])%29)]:
  for xn,x in (('c',F),('d',d)):
    for off in range(len(K)-n):
        k=K[off:off+n]
        for op,pp in (('sub',(x-k)%29),('add',(x+k)%29),('mul',(x*inv[k])%29)):
            v=ioc(pp) if op!='mul' else ioc(pp[k!=0])
            if v>1.2: best.append((round(v,3),kn,xn,off,op))
best.sort(reverse=True); print(best[:10], len(best))
