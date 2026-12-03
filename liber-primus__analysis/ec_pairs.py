# Do non-overlapping rune pairs (x,y) lie on an elliptic curve y^2 = x^3 + a x + b over F_29 more than chance?
# Pairs never cross a page; both phases (start at rune 0 or 1 of each page); both orders (x,y),(y,x).
# Expected on-curve rate for random pairs = #affine points / 841. z from binomial.
import numpy as np, math
from lp_common import UNS
q=29
def pairs(S, phase, flip):
    out=[]; pages={}
    for r in S: pages.setdefault(r['page'],[]).append(r['c'])
    for cs in pages.values():
        for i in range(phase, len(cs)-1, 2):
            x,y=cs[i],cs[i+1]; out.append((y,x) if flip else (x,y))
    return np.array(out)
def run(S, label):
    res=[]
    for phase in (0,1):
        for flip in (0,1):
            P=pairs(S,phase,flip); x,y=P[:,0],P[:,1]; n=len(P)
            for a in range(q):
                for b in range(q):
                    if (4*a**3+27*b**2)%q==0: continue
                    on=((y*y-(x**3+a*x+b))%q==0)
                    pts=sum(1 for X in range(q) for Y in range(q) if (Y*Y-(X**3+a*X+b))%q==0)
                    p=pts/q/q; k=on.sum(); z=(k-n*p)/math.sqrt(n*p*(1-p))
                    res.append((z,k,n,round(n*p,1),a,b,phase,flip))
    res.sort(reverse=True)
    print(label, 'curves x phases x orders tested:', len(res))
    print('  top 5 (z, on-curve, pairs, expected, a, b, phase, flip):'); [print('  ',(round(r[0],2),)+r[1:]) for r in res[:5]]
    zs=np.array([r[0] for r in res]); print('  max z %.2f; expected max of %d ~N(0,1) draws ~%.1f'%(zs.max(),len(zs),math.sqrt(2*math.log(len(zs)))))
    s=[r for r in res if r[4]==0 and r[5]==7]; print('  secp256k1 form y^2=x^3+7:',[(round(r[0],2),r[1],r[3]) for r in s])
run(UNS,'all unsolved')
run([r for r in UNS if 55<=r['page']<=70],'folder pages 40-55')
