"""Recipe refitted with the retouched body left out (images 41-43 have it filled in). Then tested on data never fitted: the right half, and
the dots of image 74 inside the body. Dot scores both ways. argv: plate seed seconds"""
import sys; P0,seed,sec=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); sys.argv=['x',P0,'0','0','pre']
import art_mayfly28 as Q
from art_mayfly28 import *
z=np.load(S+'/ex.npz'); m0,E,t,B=z['m'],z['E'],z['t'],z['B']; h,w=E.shape
full=np.zeros(y.shape,bool); r,c_=np.nonzero(B); r=r+12; c_=c_-15; g=(r<y.shape[0])&(c_>=0)&(c_<y.shape[1]); full[r[g],c_[g]]=True; Q.ins=ins&~full
def put(a): o=np.full((h,w),-1.); r,c_=np.mgrid[:h,:w]; r=r+12; c_=c_-15; g=(r<a.shape[0])&(c_>=0)&(c_<a.shape[1]); o[g]=a[r[g],c_[g]]; return o
go=lambda p:np.ceil(step(x0,'LGS',p,LOCK[:4]+[p['T'][0]]+LOCK[5:])-2e-3)
def rep(n,m):
    M=put(m); P=M>=t; k=(M>=0)&(np.arange(h)[:,None]<178); f=lambda k:'page dots predicted %.3f, predicted dots on page %.3f'%((P&E&k).sum()/(E&k).sum(),(P&E&k).sum()/(P&k).sum()); print(f'  {n:26s} outside body: {f(k&~B)} | body: {f(k&B)}, pixels right {(P==E)[k&B].mean():.3f}')
rg=np.random.default_rng(seed); T=time.time(); old=json.load(open(f'{S}/fin_{seed}.json'))['LGS'][1]; b=(Q.sc(go(old),left),old); n=0
while time.time()-T<sec:
    p=json.loads(json.dumps(b[1])); 
    for k in ('L0','G0','T'):
        for i in range(len(p[k])):
            if rg.random()<.6: p[k][i]=float(np.clip(p[k][i]*np.exp(rg.normal(0,.12))+(rg.normal(0,3) if k=='L0' and i==0 else 0),0 if k=='L0' and i==0 else .05,120))
    s=Q.sc(go(p),left); n+=1
    if s>b[0]: b=(s,p)
q=Q.parts(go(b[1]),~left); print(f'seed {seed}: {n} runs, fit {b[0]:.3f}, test {np.mean(q):.3f} (insect {q[0]:.3f} detail {q[1]:.3f} paper {q[2]:.3f})',{k:np.round(b[1][k],2).tolist() for k in ('L0','G0','T')})
rep('image 41 itself',y); rep('old recipe',go(old)); rep('refitted recipe',go(b[1])); rep('plate, unfiltered',x0); np.save(f'{S}/r74_{seed}.npy',go(b[1])); json.dump(b[1],open(f'{S}/r74_{seed}.json','w'))
