from load import *
import numpy as np
F=np.array(flat(CT)); W=words(CT); n=len(F)
d=np.array([F[0]]+[(F[i]-F[i-1])%29 for i in range(1,n)])
dw=np.array([ (w[j]-(w[j-1] if j else 0))%29 for w in W for j in range(len(w))])  # restart per word
cls=[]; 
for c in CT:
    f=flat([c]); cls+= [f[0]]+[(f[i]-f[i-1])%29 for i in range(1,len(f))]
dc=np.array(cls)
gi=np.arange(n); inw=np.array([j for w in W for j in range(len(w))]); widx=np.array([k for k,w in enumerate(W) for j in w])
inc=np.array([j for c in CT for j in range(len(flat([c])))])
N=len(PR)-20
P=np.array(PR[:N+10],dtype=np.int64)
nat=np.arange(N+10); 
fib=[0,1]
for i in range(N+10): fib.append((fib[-1]+fib[-2])%29)
S={'prime':P%29,'tot':(P-1)%29,'p+1':(P+1)%29,'nat':nat%29,'sq':(nat*nat)%29,'tri':(nat*(nat+1)//2)%29,'fib':np.array(fib[:N+10])%29,
   'gap':np.diff(P,append=P[-1])%29}
inv=np.array([0]+[pow(i,-1,29) for i in range(1,29)])
def ioc(x):
    c=np.bincount(x,minlength=29); m=c.sum(); return (c*(c-1)).sum()/(m*(m-1))*29
res=[]
for xn,x in [('c',F),('d',d),('dw',dw),('dc',dc)]:
  for idn,idx in [('g',gi),('w',widx),('inw',inw),('inc',inc)]:
    maxoff = N-n-5 if idn=='g' else 3000
    for sn,s in S.items():
      for off in range(0,maxoff):
        k=s[idx+off]
        m=k!=0
        pm=(x[m]*inv[k[m]])%29
        pa=(x-k)%29; pb=(k-x)%29
        for op,pp in (('mul',pm),('sub',pa),('ksub',pb)):
            v=ioc(pp)
            if v>1.25: res.append((v,xn,idn,sn,off,op))
res.sort(reverse=True); print(res[:20]); print(len(res))
