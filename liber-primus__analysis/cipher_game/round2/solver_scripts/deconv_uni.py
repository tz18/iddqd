from load import *
import numpy as np
F=np.array(flat(CT))
sol=np.array([r['p'] for r in R if r.get('p') is not None])
pe=(np.bincount(sol,minlength=29)+.5); pe/=pe.sum()
def em(h,mode='add'):
    q=np.ones(29)/29
    M=np.zeros((29,29))  # M[j,k]=P(c=j|k)
    for k in range(29):
        for p in range(29):
            j=(p+k)%29 if mode=='add' else ((k-p)%29 if mode=='beau' else (p*k)%29)
            M[j,k]+=pe[p]
    for it in range(2000):
        post=M*q[None,:]; post/=post.sum(1,keepdims=True); q=(h[:,None]*post).sum(0); q/=q.sum()
    ll=(h*np.log(M@q)).sum()-(h*np.log(np.ones(29)/29)).sum()
    return q,ll
rng=np.random.default_rng(0)
for a,b in ((0,550),(550,1100),(1100,1650),(1650,2201)):
    h=np.bincount(F[a:b],minlength=29)
    for mode in ('add',):
        q,ll=em(h,mode)
        nul=[em(np.bincount(rng.integers(0,29,b-a),minlength=29),mode)[1] for _ in range(30)]
        top=np.argsort(-q)[:6]
        print(a,b,mode,'LL gain %.1f null %.1f±%.1f'%(ll,np.mean(nul),np.std(nul)),[(int(t),round(q[t],3)) for t in top])
print('modes on last part')
h=np.bincount(F[1650:],minlength=29)
for mode in ('add','beau','mul'):
    q,ll=em(h,mode); print(mode,'%.1f'%ll,[(int(t),round(q[t],3)) for t in np.argsort(-q)[:6]])
d=np.r_[F[0],(F[1:]-F[:-1])%29]
h=np.bincount(d[1650:],minlength=29)
for mode in ('add','mul'):
    q,ll=em(h,mode); print('d',mode,'%.1f'%ll,[(int(t),round(q[t],3)) for t in np.argsort(-q)[:6]])
for a in range(0,1800,100):
    h=np.bincount(F[a:a+400],minlength=29); q,ll=em(h,'add'); print(a,'%.1f'%ll)
