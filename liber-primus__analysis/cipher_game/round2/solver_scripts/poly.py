from load import *
import numpy as np
F=np.array(flat(CT)); W=words(CT); n=len(F)
d=np.array([F[0]]+[(F[i]-F[i-1])%29 for i in range(1,n)])
inv=np.array([0]+[pow(i,-1,29) for i in range(1,29)])
def ioc(x):
    c=np.bincount(x,minlength=29); m=c.sum(); return (c*(c-1)).sum()/(m*(m-1))*29
gi=np.arange(n); widx=np.array([k for k,w in enumerate(W) for j in w]); inw=np.array([j for w in W for j in range(len(w))])
cidx=np.array([ci for ci,c in enumerate(CT) for w in c for _ in w]); inc=np.array([j for c in CT for j in range(len(flat([c])))])
res=[]
for idn,i in [('g',gi),('w',widx),('inw',inw),('c',cidx),('inc',inc)]:
  for a in range(29):
    for b in range(29):
      k=(a*i*i+b*i)%29
      res.append((ioc((F-k)%29),idn,'c-k',a,b)); res.append((ioc((F+k)%29),idn,'c+k',a,b))
      res.append((ioc((d-k)%29),idn,'d-k',a,b))
      for e in (1,2,3,5,7,11):
        kk=(a*i*i+b*i+e)%29; m=kk!=0
        res.append((ioc((d[m]*inv[kk[m]])%29),idn,'d/k',a,b,e)); res.append((ioc((F[m]*inv[kk[m]])%29),idn,'c/k',a,b,e))
res.sort(key=lambda r:-r[0]); print(res[:10])
