from load import *
import numpy as np
sol=[r for r in R if r.get('p') is not None]
ws=[]; last=None
for r in sol:
    if r['word']!=last: ws.append([]); last=r['word']
    ws[-1].append(r['p'])
W=words(CT); F=flat(CT)
gstart=np.cumsum([0]+[len(w) for w in W])
inv=np.array([0]+[pow(i,-1,29) for i in range(1,29)])
P=np.array(PR,dtype=np.int64); nat=np.arange(len(P))
allc=np.array([r['c'] for r in R])
S={'prime':P%29,'tot':(P-1)%29,'nat':nat%29,'sq':nat*nat%29,'gp':np.array(VAL*700)[:len(P)]%29,'lp':allc,'fib':None}
f=[0,1]
for i in range(len(P)): f.append((f[-1]+f[-2])%29)
S['fib']=np.array(f[:len(P)])
for (i,j,k) in [(382,307,10),(522,22,7),(549,63,7)]:
    g=gstart[i]; c=np.array(F[g:g+sum(len(w) for w in W[i:i+k])]); p=np.array([x for w in ws[j:j+k] for x in w]); m=len(c)
    d=(c-np.array(F[g-1:g-1+m]))%29
    keys={'c-p':(c-p)%29,'p-c':(p-c)%29,'c+p':(c+p)%29,'d-p':(d-p)%29,'d/p':np.where(p>0,d*inv[p]%29,-1),'c/p':np.where(p>0,c*inv[p]%29,-1)}
    for kn,kv in keys.items():
        for sn,s in S.items():
            win=np.lib.stride_tricks.sliding_window_view(s,m)
            ok=kv>=0
            for sc in range(1,29):
                diff=(kv[None,ok]-sc*win[:,ok])%29
                cnt=np.zeros((len(win),29),int)
                for b in range(29): cnt[:,b]=(diff==b).sum(1)
                mx=cnt.max(1); bo=mx.argmax(); best=mx[bo]
                if best>=0.4*ok.sum(): print(i,kn,sn,sc,best,ok.sum(),bo)
    # also: key differences vs anything constant-step
    for kn,kv in keys.items():
        kd=np.diff(kv); print(i,kn,'key',list(kv),'step', list(kd%29))
