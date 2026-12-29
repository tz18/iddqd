"""Mayfly remade from the real source with G'MIC 1.5.7.1 (2014), smoothing LOCKED to the menu defaults (60,0.7,0.3,0.6,1.1,0.8,30;
truncated like the plug-in). Free: only what came before it. Steps: L levels (white cut, gain, gamma), U unsharp (radius, amount), G Gaussian blur (sigma), M thicken lines by 1 px,
S the locked smoothing. A 4th argument selects the second set of step orders. Fitted on the left half, tested on the right. Score = mean of r(sqrt darkness) on the insect zone, r of its fine
detail, and r on source-blank paper 4-26 px from ink (levels capped at 6). argv: plate seed seconds"""
import sys, os, json, time, subprocess, tempfile, numpy as np
import art_recipe_search as A
from PIL import Image
from scipy import ndimage as N
S=os.environ['SCRATCH']; W=tempfile.mkdtemp(dir=S); ENV={**os.environ,'OMP_NUM_THREADS':'1'}; LOCK=[60,.7,.3,.6,1.1,.8,30]
raw=np.clip(A.x0,0,255); y=A.y; xx,yy=A.xx,A.yy; q=np.load(S+'/warp.npy'); u,v=(xx-120)/110,(yy-95)/95; B=(1,u,v,u*u,u*v,v*v)
x0=np.maximum(N.map_coordinates(raw,[yy+sum(a*b for a,b in zip(q[6:],B)),xx+sum(a*b for a,b in zip(q[:6],B))],order=1),0)
D=N.distance_transform_edt(~N.binary_opening(x0>=14,np.ones((2,2)))); left=xx<120; ins=(D<4)&A.Z; pap=(D>=4)&(D<=26)&A.Z; hp=lambda m:m-N.gaussian_filter(m,3)
def smooth(x,p=LOCK):
    Image.fromarray(np.round(255-x).clip(0,255).astype('uint8')).save(W+'/a.png'); subprocess.run([S+'/g28.sh','gmic',W+'/a.png','-smooth',','.join(f'{t:g}' for t in p),'-o',W+'/b.tiff,float'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,env=ENV,check=True)
    return np.ceil(255-np.clip(np.asarray(Image.open(W+'/b.tiff')).astype(float).reshape(x.shape),0,255)-2e-3)
def step(x,f,p,lock=LOCK):
    for i,ch in enumerate(f):
        if ch=='L': w,k,g=p[f'L{f[:i].count("L")}']; x=255*np.clip((x-w)*k/255,0,1)**g
        if ch=='U': r,a=p[f'U{f[:i].count("U")}']; x=np.clip(x+a*(x-N.gaussian_filter(x,r)),0,255)
        if ch=='G': x=N.gaussian_filter(x,p[f'G{f[:i].count("G")}'][0])
        if ch=='M': x=N.grey_dilation(x,footprint=N.generate_binary_structure(2,1))
        if ch=='S': x=smooth(x,lock)
    return x
c=lambda a,b,k:float(np.corrcoef(a[k],b[k])[0,1]) if a[k].std()>1e-9 else 0.
def parts(m,h): s=np.sqrt(m); t=np.sqrt(y); return c(s,t,ins&h),c(hp(s),hp(t),ins&h),c(np.minimum(m,6),np.minimum(y,6),pap&h)
sc=lambda m,h:float(np.mean(parts(m,h)))
if __name__=='__main__':
    rg=np.random.default_rng(int(sys.argv[2])); T=time.time(); sec=float(sys.argv[3])
    F=(('S','LS','US','LUS','ULS','SS','LSS','USS','ULSS','SUS','LSUS') if len(sys.argv)<5 else ('LS','GLS','LGS','GLSS','LGLS','MLS','LMS','LSS','GULS','SLS','GLGS'))
    new=lambda:{**{f'L{i}':[rg.uniform(0,60 if len(sys.argv)<5 else 110),np.exp(rg.uniform(0,1.8 if len(sys.argv)<5 else 2.7)),np.exp(rg.uniform(-.7,.9))] for i in range(2)},**{f'U{i}':[np.exp(rg.uniform(-.7,2.5)),np.exp(rg.uniform(-1.2,2.2))] for i in range(2)},**{f'G{i}':[np.exp(rg.uniform(-1,1.1))] for i in range(2)}}
    def mut(p):
        p=json.loads(json.dumps(p))
        for k in p:
            for i in range(len(p[k])):
                if rg.random()<.5: p[k][i]=float(np.clip(p[k][i]*np.exp(rg.normal(0,.25))+(rg.normal(0,4) if k[0]=='L' and i==0 else 0),0 if k[0]=='L' and i==0 else .05,150 if i==0 else 20))
        return p
    best={}; n=0
    while time.time()-T<sec:
        f=F[n%len(F)] if time.time()-T<sec*.6 else rg.choice(sorted(best,key=lambda f:-best[f][0])[:4]); n+=1; b=best.get(f); p=mut(b[1]) if b and rg.random()<.7 else new(); s=sc(step(x0,f,p),left)
        if b is None or s>b[0]: best[f]=(s,p)
    json.dump({str(f):v for f,v in best.items()},open(f'{S}/m28_{sys.argv[2]}.json','w')); print(f'seed {sys.argv[2]}: {n} runs')
    for f in sorted(best,key=lambda f:-best[f][0]):
        s,p=best[f]; m=step(x0,f,p); t=parts(m,~left); print(f'  {f:5s} fit {s:.3f} test {np.mean(t):.3f} (insect {t[0]:.2f} detail {t[1]:.2f} paper {t[2]:.2f})',{k:np.round(z,2).tolist() for k,z in p.items() if int(k[1])<f.count(k[0])})
