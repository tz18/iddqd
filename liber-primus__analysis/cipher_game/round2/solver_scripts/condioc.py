from load import *
import numpy as np
rng=np.random.default_rng(0)
def gioc(x,g):
    tot=pairs=0
    for v in np.unique(g):
        c=np.bincount(x[g==v],minlength=29); m=c.sum(); tot+=(c*(c-1)).sum(); pairs+=m*(m-1)
    return tot/pairs*29
for name,cl in [('R2',CT),('UNS',UC)]:
    W=words(cl); F=np.array(flat(cl)); n=len(F)
    d=np.array([0]+[(F[i]-F[i-1])%29 for i in range(1,n)])
    inw=np.array([j for w in W for j in range(len(w))]); wl=np.array([len(w) for w in W for j in w])
    fromend=wl-1-inw
    prev=np.r_[0,F[:-1]]; prev2=np.r_[0,0,F[:-2]]; nxt=np.r_[F[1:],0]
    ctx={'prev':prev,'prev2':prev2,'next':nxt,'pos':np.minimum(inw,8),'fromend':np.minimum(fromend,8),'wl':np.minimum(wl,10),
         'wl_pos':np.minimum(wl,10)*20+np.minimum(inw,10),'prevd':np.r_[0,d[:-1]]}
    for xn,x in (('c',F),('d',d)):
        out=[]
        for k,g in ctx.items():
            v=gioc(x,g); nul=np.mean([gioc(x,rng.permutation(g)) for _ in range(20)]); sd=np.std([gioc(x,rng.permutation(g)) for _ in range(20)])
            out.append('%s %.3f(null %.3f, z %.1f)'%(k,v,nul,(v-nul)/sd))
        print(name,xn,'; '.join(out))
