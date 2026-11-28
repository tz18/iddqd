from load import *
import numpy as np
sol=[r for r in R if r.get('p') is not None]
ws={}
for r in sol: ws.setdefault(r['word'],[]).append(r['p'])
dp=np.bincount([(w[i]-w[i-1])%29 for w in ws.values() for i in range(1,len(w))],minlength=29)+.5; dp/=dp.sum()
def em(h):
    q=np.ones(29)/29
    for it in range(3000):
        # P(dk=k|dc=j) ∝ q[k] dp[j-k]
        new=np.zeros(29)
        for j in range(29):
            if h[j]==0: continue
            w=np.array([q[k]*dp[(j-k)%29] for k in range(29)]); new+=h[j]*w/w.sum()
        q=new/new.sum()
    ll=lambda q: sum(h[j]*np.log(sum(q[k]*dp[(j-k)%29] for k in range(29))) for j in range(29))
    return q, ll(q)-ll(np.ones(29)/29)
for name,cl in [('R2',CT),('UNS',UC)]:
    W=words(cl)
    for sign in (1,-1):
        h=np.bincount([(sign*(w[i]-w[i-1]))%29 for w in W for i in range(1,len(w))],minlength=29)
        q,g=em(h); print(name,sign,'LL gain %.2f'%g, np.round(q*29,2))
