from load import *
import numpy as np
F=np.array(flat(CT)); h=np.bincount(F,minlength=29); n=len(F)
sol=np.array([r['p'] for r in R if r.get('p') is not None]); f=np.bincount(sol,minlength=29)/len(sol)
out=[]
for X in range(29):
    pA=np.full(29,(1-f[X])/29); pA[X]+=f[X]
    pB=np.full(29,(1-f[X])/28); pB[X]=f[X]
    u=np.full(29,1/29)
    out.append((LAT[X],round((h*np.log(pA/u)).sum(),1),round((h*np.log(pB/u)).sum(),1)))
print('model A best',sorted(out,key=lambda t:-t[1])[:4]); print('model B best',sorted(out,key=lambda t:-t[2])[:4])
