from load import *
import numpy as np
F=np.array(flat(CT)); n=len(F)
sol=np.array([r['p'] for r in R if r.get('p') is not None])
lf=np.log((np.bincount(sol,minlength=29)+1)/(len(sol)+29))
def ioc(x):
    c=np.bincount(x,minlength=29); m=c.sum(); return (c*(c-1)).sum()/(m*(m-1))*29
res=[]
for L in range(1,61):
  for a in range(1,29):   # c = p + a*p[i-L]  (and Beaufort-like via a)
    for s in (1,-1):       # c = s*p + a*p[i-L]
      p=np.zeros(n,int)
      for r in range(L):
        best=None
        for seed in range(29):
          prev=seed; out=[]
          for i in range(r,n,L):
            v=(s*(F[i]-a*prev))%29; out.append(v); prev=v
          sc=lf[out].sum()
          if best is None or sc>best[0]: best=(sc,out)
        p[r::L]=best[1]
      res.append((ioc(p),L,a,s))
res.sort(reverse=True); print(res[:8])
