"""Fine fit of the star with G'MIC 1.5.7.1 (2014), output truncated as its GIMP plug-in does. Star 1 (isolated) fits settings and speck
shape; star 2 of the same insect tests the settings with only its speck shape free. argv: amplitude-group 0..2"""
import os, sys, subprocess, tempfile, numpy as np, itertools, time
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
S=os.environ['SCRATCH']; W=tempfile.mkdtemp(dir=S); T0=time.time(); env={**os.environ,'OMP_NUM_THREADS':'1'}
c=np.round(255-np.load('native_art/dragon41L.npy')).astype(int); yy,xx=np.mgrid[-26:27,-26:27]
R=c[248:301,13:66]; m=~((xx>14)&(yy<-6)); n=[0]
def sim(M,p,d=2):
    n[0]+=1; t=f'{W}/{n[0]}_{os.urandom(3).hex()}'; a=np.full((81,81),255,'uint8'); a[38:43,38:43]=255-d*M; Image.fromarray(a).save(t+'.png')
    subprocess.run([S+'/g28.sh','gmic',t+'.png','-smooth',','.join(f'{q:g}' for q in p),'-o',t+'.tiff,float'],stderr=subprocess.DEVNULL,stdout=subprocess.DEVNULL,env=env); r=255-np.asarray(Image.open(t+'.tiff')).astype(float).reshape(81,81); os.remove(t+'.png'); os.remove(t+'.tiff'); return np.ceil(r-2e-3).astype(int)
def score(r,R,m):
    b=(0,)
    for i in range(-2,3):
        for k in range(-2,3):
            Q=r[14+i:67+i,14+k:67+k]; b=max(b,((Q==R)[m].mean(),((Q>0)&(R>0)&m).sum()/(((Q>0)|(R>0))&m).sum(),int((Q!=R)[m].sum())))
    return b
sq=lambda h,w:np.pad(np.ones((h,w),int),((1,4-h),(1,4-w)))
ex=ThreadPoolExecutor(3); go=lambda L:list(ex.map(lambda q:(score(sim(*q),R,m),q[1],q[0]),L))
g=int(sys.argv[1]); base=[60,.1,.3,.6,1.1,.8,30]
if g==0:
    L=[(sq(*s),[a,sh,an]+base[3:]) for s in ((3,3),(3,4),(4,3)) for a in (50,60,70) for sh in (0,.05,.1,.15,.2,.3) for an in (.2,.3,.5)]
    r=sorted(go(L),key=lambda t:-t[0][0]); print('settings grid, best of',len(L)); [print('  ',np.round(q[0],3),q[1][:3],'speck',q[2].sum(0).max(),'x',q[2].sum(1).max()) for q in r[:5]]
    L=[(sq(3,3),[60,sh,.3]+base[3:]) for sh in np.arange(0,.72,.04)]; print('sharpness alone:',{round(float(q[1][1]),2):q[0][2] for q in go(L)},'(differing pixels)')
    L=[(sq(3,3),[a,.1,.3]+base[3:]) for a in range(40,82,4)]; print('amplitude alone:',{q[1][0]:q[0][2] for q in go(L)})
else:
    def shape(R,m,p,t):
        global rs; best=None
        for st in (sq(3,3),sq(3,4),sq(2,3)):
            M=st.copy(); s=score(sim(M,p),R,m)
            while time.time()-T0<t:
                C=[]
                for i in range(25): Q=M.copy(); Q.flat[i]^=1; C+= [Q] if Q.sum() else []
                r=max(((score(z,R,m),k) for k,z in enumerate(ex.map(lambda q:sim(q,p),C))),key=lambda q:q[0]); 
                if r[0]<=s: break
                s,M=r[0],C[r[1]]
            if best is None or s>best[0]: best=(s,M)
        return best
    if g==1:
        s,M=shape(R,m,base,28); print('star 1, speck shape free, settings 60,0.1,0.3 + defaults: identical %.4f, overlap %.3f, differing pixels %d of %d'%(s+(m.sum(),))); print('\n'.join('     '+''.join('#' if v else '.' for v in q) for q in M))
        s0=score(sim(M,[60,.7,.3]+base[3:]),R,m); print('   same speck, menu-default sharpness 0.7: identical %.3f overlap %.3f'%s0[:2])
    if g==2:
        # star 2: near ink, compare only pixels away from it
        from scipy import ndimage as N
        q=c.copy(); cy,cx=250,80; w=q[cy-12:cy+13,cx-12:cx+13]; print('patch around star 2 (darkness)'); print('\n'.join('   '+' '.join(f'{v:3d}' for v in l) for l in w))
    if g>=3:
        # all settings free: hill climbing on the UPPER half (rows <=0) or left half, tested on the other half; g = seed
        rg=np.random.default_rng(g); M=sq(3,3); hf=(yy<=0) if g%2 else (xx<=0); A=m&hf; Bm=m&~hf
        cur=base+[2,0,1]; e=lambda p:sim(M,p); r=e(cur); f=score(r,R,A); start=(score(r,R,A)[0],score(r,R,Bm)[0]); k=0
        def mut(p):
            p=list(p); 
            for i,(sd,lo,hi) in enumerate(((6,20,150),(.05,0,1),(.12,0,1),(.3,0,4),(.3,0,4),(.12,.2,2),(0,30,30),(.6,.1,5))):
                if rg.random()<.4: p[i]=float(np.clip(p[i]+rg.normal(0,sd),lo,hi))
            if rg.random()<.15: p[8]=int(rg.integers(3))
            if rg.random()<.15: p[9]=int(rg.integers(2))
            return p
        while time.time()-T0<55:
            C=[mut(cur) for _ in range(3)]; Z=list(ex.map(e,C)); k+=3
            for p,z in zip(C,Z):
                q=score(z,R,A)
                if q>f: f,cur,r=q,p,z
        u=score(r,R,Bm); a=score(r,R,m); print(f'seed {g}: {k} trials; start fit/test identical {start[0]:.3f}/{start[1]:.3f} -> {f[0]:.3f}/{u[0]:.3f}; whole star identical {a[0]:.3f} overlap {a[1]:.3f} differing {a[2]}; amp,sharp,anis,alpha,sigma,dl,da,prec,interp,fast =',np.round(cur,2).tolist())
        if g==3:
            r=e([56,.1,.3]+base[3:]); b=max(((((r[14+i:67+i,14+j:67+j]==R)&m).sum(),i,j) for i in range(-2,3) for j in range(-2,3))); Q=r[14+b[1]:67+b[1],14+b[2]:67+b[2]]; print('56,0.1,0.3: # both, r page only, m model only, 2 page 2 levels')
            for u,v in zip(R[1:-1],Q[1:-1]): print('   '+''.join('.' if not a and not d else 'r' if not d else 'm' if not a else '2' if a>1 else '#' for a,d in zip(u[1:-1],v[1:-1])))
