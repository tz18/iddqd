from load import *
import numpy as np
def chain(w,prev): 
    out=[]; 
    for x in w: out.append((x-prev)%29); prev=x
    return out
for name,cl in [('R2',CT),('UNS',UC)]:
    W=words(cl); F=flat(cl)
    # within-word pair equality for c and d (continuous d)
    d=[F[0]]+[(F[i]-F[i-1])%29 for i in range(1,len(F))]
    pos=0; ec=nc=ed=nd=0
    for w in W:
        L=len(w); cw=F[pos:pos+L]; dw=d[pos:pos+L]; pos+=L
        for a in range(L):
            for b in range(a+2,L):   # skip adjacent
                nc+=1; ec+=cw[a]==cw[b]; ed+=dw[a]==dw[b]
    print(name,'within-word nonadjacent eq c %.4f d %.4f (x29: %.2f %.2f) n=%d'%(ec/nc,ed/nc,29*ec/nc,29*ed/nc,nc))
    # within clause, d
    for unit in ('clause',):
        pos=0; e=n=0
        for c in cl:
            f=flat([c]); L=len(f); dd=d[pos:pos+L]; pos+=L
            cnt=np.bincount(dd,minlength=29); e+=(cnt*(cnt-1)).sum()/2; n+=L*(L-1)/2
        print('  within-clause d eq x29 %.3f'%(29*e/n))
