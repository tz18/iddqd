"""Untouched plate pixels at (111,141); step orders compared on ABSOLUTE darkness error (mean |sqrt difference|, insect zone and marked paper), so
tone counts. L levels, C S-shaped contrast (GIMP curve-like), G blur, U unsharp, S smoothing (tensor smoothness T free, amplitude A free in 'Z'). Fit left, test right.
argv: plate shard seconds"""
import sys; P0,SH,SEC=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); sys.argv=['x',P0,'1','0','1']
exec(open('art_recipe_joint.py').read().split("if __name__")[0]); X=place([1,1,0,111,141])
def run(f,p):
    x=X
    for i,ch in enumerate(f):
        j=f[:i].count(ch)
        if ch=='L': w_,k,g_=p[f'L{j}']; x=255*np.clip((x-w_)*k/255,0,1)**g_
        if ch=='C': a,b_=p[f'C{j}']; s=lambda v:1/(1+np.exp(-a*(v/255-b_))); x=255*(s(x)-s(0))/(s(255)-s(0))
        if ch=='G': x=N.gaussian_filter(x,p[f'G{j}'][0])
        if ch=='U': r,a=p[f'U{j}']; x=np.clip(x+a*(x-N.gaussian_filter(x,r)),0,255)
        if ch=='S': x=smooth(x,LOCK[:4]+[p[f'T{j}'][0]]+LOCK[5:])
        if ch=='Z': x=smooth(x,[p['A'][0]]+LOCK[1:4]+[p[f'T{j}'][0]]+LOCK[5:])
    return np.round(np.clip(x,0,255))
ty=np.sqrt(y)
def loss(m,h): d=np.abs(np.sqrt(m)-ty); return float(d[Q.ins&h].mean()+d[pap&h].mean())
def new(rg): 
    g=lambda:[rg.uniform(0,50),np.exp(rg.uniform(0,1.6)),np.exp(rg.uniform(-.4,1.2))]
    return dict(L0=g(),L1=[rg.uniform(0,1),np.exp(rg.uniform(0,.8)),np.exp(rg.uniform(-.3,.5))],C0=[rg.uniform(3,10),rg.uniform(.2,.7)],C1=[rg.uniform(3,8),rg.uniform(.2,.7)],G0=[np.exp(rg.uniform(-1,.6))],G1=[np.exp(rg.uniform(-1,.6))],U0=[np.exp(rg.uniform(-.5,3)),np.exp(rg.uniform(-1,1))],T0=[rg.uniform(.8,3)],T1=[rg.uniform(.8,3)],A=[np.exp(rg.uniform(3,5.5))])
if __name__=='__main__':
    FS=('LGS','LGSL','GLS','CGS','GCS','GSL','GSC','LS','LGZ','LGSS','LSGL','LSG','UGSL','LUGS','LGSC','GLSL')[SH::4]
    for f in FS:
        rg=np.random.default_rng(SH); T0_=time.time(); b=(9,None); n=0
        while time.time()-T0_<SEC:
            if n<25: p=new(rg)
            else:
                p=json.loads(json.dumps(b[1])); q_=.5 if time.time()-T0_>SEC*.6 else 1.2
                for a in p:
                    for i in range(len(p[a])):
                        if rg.random()<.45: p[a][i]=float(np.clip(p[a][i]*np.exp(rg.normal(0,.15*q_))+(rg.normal(0,3*q_) if a[0]=='L' and i==0 else 0),0 if a[0]=='L' and i==0 else .05,250))
            s=loss(run(f,p),left); n+=1; b=min(b,(s,p),key=lambda v:v[0])
        m=run(f,b[1]); d=dots(m,False); d2=dots(m,True); q=Q.parts(m,~left); us={a:np.round(v,2).tolist() for a,v in b[1].items() if (a=='A' and 'Z' in f) or (a!='A' and int(a[1])<(f.count('S')+f.count('Z') if a[0]=='T' else f.count(a[0])))}
        print(f'{f:5s} error fit {b[0]:.3f} test {loss(m,~left):.3f} | corr {q[0]:.3f} {q[1]:.3f} {q[2]:.3f} | dots {float(d[0]):.3f}/{float(d[1]):.3f} right half {float(d2[0]):.3f}/{float(d2[1]):.3f} | {n} runs {us}',flush=True); json.dump(b[1],open(f'{S}/or_{f}.json','w')); np.save(f'{S}/or_{f}.npy',m)
