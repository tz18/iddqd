from load import *
import numpy as np
F=np.array(flat(CT)); n=len(F)
def ioc(x):
    c=np.bincount(x,minlength=29); m=c.sum(); return (c*(c-1)).sum()/(m*(m-1))*29
res=[]
c0=F[3:]; c1=F[2:-1]; c2=F[1:-2]; c3=F[:-3]
for a1 in range(29):
  for a2 in range(29):
    for a3 in (0,):
      x=(c0+a1*c1+a2*c2+a3*c3)%29; res.append((ioc(x),a1,a2))
res.sort(reverse=True); print(res[:8])
# ciphertext autokey at lags with multipliers
res=[]
for L in range(1,400):
  for b in range(1,29):
    x=(F[L:]+b*F[:-L])%29; res.append((ioc(x),L,b))
res.sort(reverse=True); print(res[:8])
