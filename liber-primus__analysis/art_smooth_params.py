"""Levels, blur, smoothing with the smoothing's other controls: interpolation (0 nearest, 1 linear, 2 Runge-Kutta), fast approximation, iterations,
and sharpness/anisotropy/gradient smoothness/spatial and angular step free. argv: plate shard seconds"""
import sys; A_=list(sys.argv); sys.argv=['x',A_[1],A_[2],A_[3]]
exec(open('art_order_exact.py').read().split("if __name__=='__main__'")[0]); base=json.load(open(S+'/bl__LG.json'))
def go2(p,v): 
    x=255*np.clip((X-p['L0'][0])*p['L0'][1]/255,0,1)**p['L0'][2]; x=N.gaussian_filter(x,p['G0'][0]); q=p['Q']
    for _ in range(v['it']): x=smooth(x,[q[0],q[1],q[2],q[3],p['T0'][0],q[4],q[5],2,v['interp'],v['fast']])
    return np.round(np.clip(x,0,255))
D0=[60,.7,.3,.6,.8,30]; V=[('menu defaults',dict(interp=0,fast=1,it=1),()),('linear',dict(interp=1,fast=1,it=1),()),('runge-kutta',dict(interp=2,fast=1,it=1),()),('exact (no fast approx)',dict(interp=0,fast=0,it=1),()),('2 iterations',dict(interp=0,fast=1,it=2),()),('3 iterations',dict(interp=0,fast=1,it=3),()),
 ('sharp/aniso/alpha free',dict(interp=0,fast=1,it=1),(0,1,2,3)),('all free',dict(interp=0,fast=1,it=1),(0,1,2,3,4,5))]
for n,v,fr in V[SH::4]:
    rg=np.random.default_rng(SH); b=(9,None); k=0; T1=time.time(); SC=SEC
    while time.time()-T1<SC:
        if k==0: p={a:base[a] for a in('L0','G0','T0')}; p['Q']=list(D0)
        else:
            p=json.loads(json.dumps(b[1])); f=.5 if time.time()-T1>SC*.6 else 1.3
            for a in('L0','G0','T0'):
                for i in range(len(p[a])):
                    if rg.random()<.5: p[a][i]=float(np.clip(p[a][i]*np.exp(rg.normal(0,.13*f))+(rg.normal(0,3*f) if a=='L0' and i==0 else 0),0 if a=='L0' and i==0 else .05,150))
            for i in fr:
                if rg.random()<.4: p['Q'][i]=float(np.clip(p['Q'][i]*np.exp(rg.normal(0,.3*f)),[1,.01,.01,.05,.2,10][i],[500,2,1,5,2,90][i]))
        s=loss(go2(p,v),left); k+=1; b=min(b,(s,p),key=lambda t_:t_[0])
    m=go2(b[1],v); q=Q.parts(m,~left); d=dots(m,False); print(f'{n:24s} error fit {b[0]:.3f} test {loss(m,~left):.3f} | corr {q[0]:.3f} {q[1]:.3f} {q[2]:.3f} | dots {float(d[0]):.3f}/{float(d[1]):.3f} | {k} runs',{a:np.round(z_,2).tolist() for a,z_ in b[1].items()},flush=True); np.save(f'{S}/sp_{n.split()[0].replace("/","-")}.npy',m); json.dump(b[1],open(f'{S}/sp_{n.split()[0].replace("/","-")}.json','w'))
