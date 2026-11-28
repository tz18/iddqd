from load import *
import numpy as np
sol=[r for r in R if r.get('p') is not None]
ws=[]; last=None
for r in sol:
    if r['word']!=last: ws.append([]); last=r['word']
    ws[-1].append(r['p'])
W=words(CT)
gstart=np.cumsum([0]+[len(w) for w in W])
inv=[0]+[pow(i,-1,29) for i in range(1,29)]
import sys
for (i,j,k) in [(382,307,10),(522,22,7),(549,63,7)]:
    c=[x for w in W[i:i+k] for x in w]; p=[x for w in ws[j:j+k] for x in w]
    cprev=[x for w in W[i-1:i] for x in w][-1]
    print('crib at word',i,'global',gstart[i], ' '.join(''.join(LAT[x] for x in w) for w in ws[j:j+k]))
    print(' c-p ',[(a-b)%29 for a,b in zip(c,p)])
    print(' c+p ',[(a+b)%29 for a,b in zip(c,p)])
    cc=[cprev]+c
    d=[(cc[t+1]-cc[t])%29 for t in range(len(c))]
    print(' d-p ',[(a-b)%29 for a,b in zip(d,p)])
    print(' d/p ',[(a*inv[b])%29 if b else ('z' if a==0 else 'X') for a,b in zip(d,p)])
    print(' c/p ',[(a*inv[b])%29 if b else ('z' if a==0 else 'X') for a,b in zip(c,p)])
