"""GIMP filters applied after the contrast step on untouched plate pixels (set A), or after contrast and blur (set B), then levels, blur, G'MIC smoothing.
Same error and halves as art_order_exact.py. argv: plate shard runs"""
import sys; A_=list(sys.argv); sys.argv=['x',A_[1],A_[2],'0']
exec(open('art_order_exact.py').read().split("if __name__=='__main__'")[0]); RUNS=int(A_[3])
for n in json.load(open(S+'/pre2/'+(A_[4] if len(A_)>4 else 'list.json')))[SH::4]:
    Z0=255-np.asarray(Image.open(f'{S}/pre2/{n}.png').convert('L')).astype(float); rg=np.random.default_rng(0); b=(9,None)
    f=lambda p:np.round(np.clip(smooth(np.round(N.gaussian_filter(255*np.clip((Z0-p['L0'][0])*p['L0'][1]/255,0,1)**p['L0'][2],p['G0'][0])),LOCK[:4]+[p['T0'][0]]+LOCK[5:]),0,255))
    st=[dict(L0=[l,k,g_],G0=[g0],T0=[2.6]) for l,k,g_ in((0,1.,1.),(0,1.6,1.5),(50,1.4,1.),(0,.7,1.)) for g0 in(.25,.9)]
    for k in range(RUNS):
        if k<len(st): p=st[k]
        else:
            if b[1] is None: break
            p=json.loads(json.dumps(b[1]))
            for a in p:
                for i in range(len(p[a])):
                    if rg.random()<.6: p[a][i]=float(np.clip(p[a][i]*np.exp(rg.normal(0,.2))+(rg.normal(0,4) if a=='L0' and i==0 else 0),0 if a=='L0' and i==0 else .05,150))
        s=loss(f(p),left); b=min(b,(s,p),key=lambda v:v[0])
    if b[1] is None: print(f'{n:30s} no usable output (filter returned a constant picture)',flush=True); continue
    m=f(b[1]); q=Q.parts(m,~left); d=dots(m,False); print(f'{n:30s} error fit {b[0]:.3f} test {loss(m,~left):.3f} | corr {q[0]:.3f} {q[1]:.3f} {q[2]:.3f} | dots {float(d[0]):.3f}/{float(d[1]):.3f}',{a:np.round(v,2).tolist() for a,v in b[1].items()},flush=True)
