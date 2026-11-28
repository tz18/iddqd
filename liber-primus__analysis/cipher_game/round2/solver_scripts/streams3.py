from load import *
import numpy as np
import sys; sys.set_int_max_str_digits(0)
F=np.array(flat(CT)); W=words(CT); n=len(F)
d=np.r_[F[0],(F[1:]-F[:-1])%29]
N=17000
# arithmetic functions
phi=np.arange(N+1); 
for p in range(2,N+1):
    if phi[p]==p:
        phi[p::p]-=phi[p::p]//p
sig=np.zeros(N+1,np.int64); tau=np.zeros(N+1,np.int64)
for i in range(1,N+1): sig[i::i]+=i; tau[i::i]+=1
pic=np.cumsum([0,0]+[1 if x else 0 for x in [all(k%q for q in range(2,int(k**.5)+1)) for k in range(2,N+1)]])[:N+1]
ds=np.array([sum(map(int,str(i))) for i in range(N+1)])
P=np.array(PR[:N]); dsp=np.array([sum(map(int,str(p))) for p in P])
def pidigits(m):
    # Machin
    def arctan_inv(x, prec):
        s=t=10**prec//x; x2=x*x; k=1; sign=-1
        while t: t//=x2; k+=2; s+=sign*(t//k); sign=-sign
        return s
    pr=m+10; pi=4*(4*arctan_inv(5,pr)-arctan_inv(239,pr)); return np.array(list(map(int,str(pi)[:m])))
def edigits(m):
    pr=m+10; s=0; t=10**pr; k=0
    while t: s+=t; k+=1; t//=k
    return np.array(list(map(int,str(s)[:m])))
def isqrt2(m):
    import math; return np.array(list(map(int,str(math.isqrt(2*10**(2*m)))[:m])))
cat=[1]
for i in range(N): cat.append(cat[-1]*2*(2*i+1)//(i+2))
catm=np.array([c%29 for c in cat[:N]])
luc=[2,1]
for i in range(N): luc.append((luc[-1]+luc[-2])%29)
part=[1]+[0]*N
for k in range(1,N+1):
    pass
S={'phi':phi%29,'sigma':sig%29,'tau':tau%29,'pi(n)':pic%29,'digsum':ds%29,'digsum_p':dsp%29,'pi_dig':pidigits(N),'e_dig':edigits(N),'sqrt2':isqrt2(N),
   'catalan':catm,'phi_p_pairs':((P[:-1]-1)*(P[1:]-1))%29,'p*p':(P*P)%29,'p_i*i':(P*np.arange(1,len(P)+1))%29,'primeprod':np.cumprod(np.r_[1,P[:N-1]]%29)%29,
   'primesum':np.cumsum(P)%29,'totsum':np.cumsum(P-1)%29}
inv=np.array([0]+[pow(i,-1,29) for i in range(1,29)])
def ioc(x):
    c=np.bincount(x,minlength=29); m=c.sum(); return (c*(c-1)).sum()/(m*(m-1))*29 if m>1 else 0
res=[]
gi=np.arange(n); widx=np.array([k for k,w in enumerate(W) for j in w])
for sn,s in S.items():
  s=np.asarray(s)%29
  for idn,idx in (('g',gi),('w',widx)):
    win=s
    for off in range(0,min(len(s)-idx.max()-1,15000 if idn=='g' else 3000)):
      k=s[idx+off]
      for sc in (1,):
        for xn,x in (('c',F),('d',d)):
          for op,v in (('-',(x-k)%29),('+',(x+k)%29)):
            r=ioc(v)
            if r>1.15: res.append((round(r,3),sn,idn,off,xn,op))
          m=k!=0
          r=ioc((x[m]*inv[k[m]])%29)
          if r>1.15: res.append((round(r,3),sn,idn,off,xn,'/'))
res.sort(reverse=True); print(res[:15]); print(len(res))
