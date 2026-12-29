"""Last search: step orders with tensor smoothness free (0.8-4), everything else in the smoothing at menu defaults (star-compatible).
Fit left half, test right half. argv: plate.jpg seed seconds"""
import sys; P0,seed,sec=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); sys.argv=['x',P0,'0','0','pre']
from art_mayfly28 import *
rg=np.random.default_rng(seed); T=time.time(); F=('LGS','LS','GLS','LUS','ULS','LGSS','LSS','LGSL','LGUS')
def new(): return dict(L0=[rg.uniform(0,60),np.exp(rg.uniform(.5,2.3)),np.exp(rg.uniform(-.5,.9))],L1=[rg.uniform(0,2),np.exp(rg.uniform(0,.7)),1.],U0=[np.exp(rg.uniform(-.7,2.5)),np.exp(rg.uniform(-1.2,2))],G0=[np.exp(rg.uniform(-.8,.6))],T=[np.exp(rg.uniform(-.2,1.4))])
def mut(p):
    p=json.loads(json.dumps(p))
    for k in p:
        for i in range(len(p[k])):
            if rg.random()<.5 and not(k=='L1' and i==2): p[k][i]=float(np.clip(p[k][i]*np.exp(rg.normal(0,.18))+(rg.normal(0,3) if k=='L0' and i==0 else 0),0 if k[0]=='L' and i==0 else .05,120 if i==0 else 20))
    return p
def go(f,p): return np.ceil(step(x0,f,p,LOCK[:4]+[p['T'][0]]+LOCK[5:])-2e-3)
best={}; n=0
while time.time()-T<sec:
    e=time.time()-T; f=F[n%len(F)] if e<sec*.6 else rg.choice(sorted(best,key=lambda f:-best[f][0])[:3]); n+=1; b=best.get(f); p=mut(b[1]) if b and rg.random()<.8 else new(); s=sc(go(f,p),left)
    if b is None or s>b[0]: best[f]=(s,p)
print(f'seed {seed}: {n} runs')
for f in sorted(best,key=lambda f:-best[f][0]):
    s,p=best[f]; m=go(f,p); q=parts(m,~left); print(f'  {f:5s} fit {s:.3f} test {np.mean(q):.3f} (insect {q[0]:.2f} detail {q[1]:.2f} paper {q[2]:.2f}) tensor smoothness {p["T"][0]:.2f}',{k:np.round(p[k],2).tolist() for k in p if k[0] in f and int(k[1:] or 0)<f.count(k[0])},f'paper marked {(m[pap&~left]>0).mean():.2f}')
json.dump({str(f):v for f,v in best.items()},open(f'{S}/fin_{seed}.json','w'))
f=max(best,key=lambda f:best[f][0]); np.save(f'{S}/fin_{seed}.npy',go(f,best[f][1]))
