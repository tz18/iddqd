"""Tests restricted to pixels where the page art still carries information, chosen from the page alone: 3x3 neighbourhood free of
near-black (>=200) and of flattened faint levels (<=2). argv: plate.jpg warp | reverse | search da seed seconds.
warp: quadratic refinement of the source alignment (12 parameters, 1 px blur). search: families of steps L levels, U unsharp, S G'MIC
smooth, G Gaussian blur; fitted on one half of the insect, tested on the other."""
import sys, os, json, time, numpy as np
import art_recipe_search as A
from scipy import ndimage as N, optimize as O
S=os.environ['SCRATCH']; y=A.y; hp=lambda v:v-N.gaussian_filter(v,3)
ok=(N.maximum_filter(y,3)<200)&(N.minimum_filter(y,3)>2)&A.Z; left=A.xx<120; xx,yy=A.xx,A.yy; u,v=(xx-120)/110,(yy-95)/95
def warp(p,x): B=(1,u,v,u*u,u*v,v*v); return N.map_coordinates(x,[yy+sum(a*b for a,b in zip(p[6:],B)),xx+sum(a*b for a,b in zip(p[:6],B))],order=1)
c=lambda a,b,k:float(np.corrcoef(a[k],b[k])[0,1]) if a[k].std()>1e-9 else 0.
j=sys.argv[2]; raw=np.clip(A.x0,0,255)
if j=='warp':
    t=N.gaussian_filter(np.sqrt(y),1); b=N.gaussian_filter(np.sqrt(raw),1); f=lambda p:-c(warp(p,b),t,A.Z); r=O.minimize(f,np.zeros(12),method='Powell',options=dict(maxiter=12,maxfev=2500)); np.save(S+'/warp.npy',r.x)
    print(f'alignment refinement: correlation {-f(np.zeros(12)):.3f} -> {-r.fun:.3f}; largest shift on the insect {max(np.abs(sum(a*b for a,b in zip(r.x[i:i+6],[np.ones(u.shape),u,v,u*u,u*v,v*v])))[A.Z&(raw>12)].max() for i in (0,6)):.1f} px'); sys.exit()
x0=warp(np.load(S+'/warp.npy'),raw)
if j=='reverse':
    body=~ok&A.Z&(N.binary_dilation(x0>=12,iterations=4)); print(f'informative pixels {ok.sum()} of {A.Z.sum()} ({(ok&left).sum()} left, {(ok&~left).sum()} right)')
    L=np.load(S+'/rev_learn.npy'); I={'page as is':y,'undone A halo recipe':np.load(S+'/rev_A_0.1.npy'),'undone B ink recipe':np.load(S+'/rev_B_0.1.npy'),'undone C smoothing only':np.load(S+'/rev_C_0.1.npy'),'learned inverse':L}
    r=np.random.default_rng(0); bl=(yy//10*100+xx//10); ids=[np.flatnonzero(ok.ravel()&(bl.ravel()==b)) for b in np.unique(bl[ok])]; dr=[np.concatenate([ids[i] for i in r.integers(len(ids),size=len(ids))]) for _ in range(500)]
    for n,m in I.items():
        d=[np.corrcoef(hp(m).ravel()[q],hp(x0).ravel()[q])[0,1]-np.corrcoef(hp(y).ravel()[q],hp(x0).ravel()[q])[0,1] for q in dr]
        print(f'  {n:24s} informative: {c(m,x0,ok):.3f}, detail {c(hp(m),hp(x0),ok):.3f} (change {np.percentile(d,2.5):+.3f} to {np.percentile(d,97.5):+.3f}) | lost areas of the insect: {c(m,x0,body):.3f}')
else:
    if j=='rays':   # star process only: blank paper in the source (4+ px from its ink), page locally 3+ levels deep, not flattened
        D=N.distance_transform_edt(~N.binary_opening(x0>=14,np.ones((2,2)))); ok=(D>=4)&(D<=26)&A.Z&(N.maximum_filter(y,5)>=3)&(N.maximum_filter(y,3)<200); x0=np.where(x0<6,0,x0)
    da,seed,sec=float(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5]); r=np.random.default_rng(seed); t=np.sqrt(y)
    lev=lambda x,w,k:np.clip((x-w)*k,0,255)
    def run(f,p,da=da):
        x=x0
        for q in f:
            x=A.us(x,p['r0'],p['q0']) if q=='U' else N.gaussian_filter(x,p['g']) if q=='G' else A.sm(x,p['s'][:6]+[da]) if q=='S' else lev(x,p['w'],p['k'])
        return np.ceil(x-2e-3)
    def sc(m,k): m=np.sqrt(m); return (c(m,t,k)+c(hp(m),hp(t),k))/2
    def mut(p):
        p=json.loads(json.dumps(p))
        for k,h in (('r0',30),('q0',20),('g',8),('w',150),('k',12)):
            if r.random()<.35: p[k]=float(np.clip(p[k]*np.exp(r.normal(0,.35))+(r.normal(0,2) if k=='w' else 0),0 if k=='w' else .1,h))
        for i,h in enumerate((600,2,1,8,8)):
            if r.random()<.35: p['s'][i]=float(np.clip(p['s'][i]*np.exp(r.normal(0,.35)),.001,h))
        return p
    F=('L','LG','ULG','S','LS','US','ULS') if j=='search' else ('ULG','GU','S','US','SU','ULS','LS'); B={}; T=time.time(); n=0
    while time.time()-T<sec:
        f=F[n%len(F)]; n+=1; b=B.get(f); p=mut(b[1]) if b and time.time()-T>sec*.35 else A.draw(r); s=sc(run(f,p),ok&left)
        if b is None or s>b[0]: B[f]=(s,p)
    print(f'da={da:g} seed {seed} ({n} runs, {(ok&left).sum()}+{(ok&~left).sum()} px) fit/test: '+' '.join(f'{f} {B[f][0]:.3f}/{sc(run(f,B[f][1]),ok&~left):.3f}' for f in F))
    f=max([q for q in F if 'S' in q],key=lambda f:B[f][0]); p=B[f][1]
    if da==30: print(f'   {f} recipe held fixed, angle changed, test half:',{d:round(sc(run(f,p,d),ok&~left),3) for d in (15,20,22.5,25,30,36,45,60,90)}); json.dump([f,p],open(f'{S}/inf{j}{seed}.json','w')); print('   ',{k:np.round(v,2).tolist() for k,v in p.items() if k not in('r1','q1')})
