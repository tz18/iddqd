"""Each GIMP pre-filter -> levels, blur, G'MIC smoothing; same small budget each, fitted on the left half (retouched body left out), tested on
the right half; dot scores both ways outside the body. argv: plate shard shards runs"""
import sys; P0,sh,ns,R=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); ONLY=sys.argv[5:]; sys.argv=['x',P0,'0','0','pre']
import art_mayfly28 as Q
from art_mayfly28 import *
z=np.load(S+'/ex.npz'); E,t,B=z['E'],z['t'],z['B']; h,w=E.shape; full=np.zeros(y.shape,bool); r,c_=np.nonzero(B); r=r+12; c_=c_-15; g=(r<y.shape[0])&(c_>=0)&(c_<y.shape[1]); full[r[g],c_[g]]=True; Q.ins=ins&~full
def dots(a,right=False):
    o=np.full((h,w),-1.); r,c_=np.mgrid[:h,:w]; r=r+12; c_=c_-15; g=(r<a.shape[0])&(c_>=0)&(c_<a.shape[1]); o[g]=a[r[g],c_[g]]; P=o>=t; k=(o>=0)&(np.arange(h)[:,None]<178)&~B&(np.arange(w)>=135 if right else True); u=(P&E&k).sum(); return u/(E&k).sum(),u/(P&k).sum()
go=lambda x,p:np.ceil(step(x,'LGS',p,LOCK[:4]+[p['T'][0]]+LOCK[5:])-2e-3)
seeds=[json.load(open(f'{S}/r74_{i}.json')) for i in (1,2,3)]+[dict(L0=[a,b,1.],G0=[g_],T=[2.2]) for a,b in ((0,1.),(5,2.),(60,2.)) for g_ in (.3,.9)]
L=ONLY or json.load(open(S+'/pre/list.json'))[sh::ns]; out=[]
for k in L:
    rg=np.random.default_rng(sh); x=x0 if k=='none' else 255-np.asarray(Image.open(f'{S}/pre/{k}.png').convert('L')).astype(float); b=(-9,None)
    for n in range(R):
        if n<len(seeds): p=seeds[n]
        else:
            p=json.loads(json.dumps(b[1])); 
            for q in ('L0','G0','T'):
                for i in range(len(p[q])):
                    if rg.random()<.6: p[q][i]=float(np.clip(p[q][i]*np.exp(rg.normal(0,.2))+(rg.normal(0,5) if q=='L0' and i==0 else 0),0 if q=='L0' and i==0 else .05,150))
        s=Q.sc(go(x,p),left); b=max(b,(s,p),key=lambda v:v[0])
    m=go(x,b[1]); q=Q.parts(m,~left); d=dots(m,True); print(f'{k:28s} fit {b[0]:.3f} test {np.mean(q):.3f} (insect {q[0]:.3f} detail {q[1]:.3f} paper {q[2]:.3f}) dots {d[0]:.2f}/{d[1]:.2f}',{a:np.round(v,2).tolist() for a,v in b[1].items() if a in('L0','G0','T')},flush=True)
    json.dump(b[1],open(f'{S}/pre/{k}.json','w')); np.save(f'{S}/pre/{k}.npy',m)
