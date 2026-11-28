from load import *
import numpy as np
from collections import Counter
def ioc(x):
    c=np.bincount(x,minlength=29); n=len(x); return (c*(c-1)).sum()/(n*(n-1))*29
for name,cl in [('R2',CT),('UNS',UC)]:
    W=words(cl); F=flat(cl)
    print(name)
    for L in (1,2,3):
        d=[(w[i]-w[i-L])%29 for w in W for i in range(L,len(w))]
        s=[(w[i]+w[i-L])%29 for w in W for i in range(L,len(w))]
        dc=[(F[i]-F[i-L])%29 for i in range(L,len(F))]
        print(' L',L,'ioc diff in-word %.3f sum %.3f cont-diff %.3f'%(ioc(d),ioc(s),ioc(dc)))
    # ioc by position in word
    for p in range(5):
        x=[w[p] for w in W if len(w)>p]; print('  pos',p,'%.3f n=%d'%(ioc(x),len(x)))
    x=[w[-1] for w in W]; print('  last %.3f'%ioc(x))
    for l in (1,2,3):
        x=[c for w in W if len(w)==l for c in w]; print('  wlen',l,'%.3f n=%d'%(ioc(x),len(x)))
