"""Missing step = a sharp copy blended with a blurred copy? Untouched plate pixels; two layers, one Gaussian-blurred (0.5-25 px), optionally inverted,
combined with GIMP 2.8's layer-mode formulas at free opacity, then levels, then the smoothing. Also sharp routes without layers (LGUS, LGPS,
P = GIMP-like strong small sharpening). Same error, halves and scores as art_order_exact.py. argv: plate shard seconds [names]"""
import sys; A_=list(sys.argv); sys.argv=['x',A_[1],A_[2],A_[3]]
exec(open('art_order_exact.py').read().split("if __name__=='__main__'")[0]); Xl=1-X/255
e=1e-3; cl=lambda v:np.clip(v,0,1)
M=dict(multiply=lambda i,m:i*m,screen=lambda i,m:1-(1-i)*(1-m),overlay=lambda i,m:i*(i+2*m*(1-i)),dodge=lambda i,m:cl(i/(1-m+e)),burn=lambda i,m:cl(1-(1-i)/(m+e)),hard=lambda i,m:np.where(m>.5,1-(1-i)*(1-2*(m-.5)),2*i*m),divide=lambda i,m:cl(i/(m+e)),extract=lambda i,m:cl(i-m+.5),merge=lambda i,m:cl(i+m-.5),darken=np.minimum,lighten=np.maximum,normal=lambda i,m:m)
def blend(p,mode,inv,sw,x=None):
    a=Xl; r,op=p['B']; b=1-N.gaussian_filter(1-a,r); 
    if inv: b=1-b
    i,m=(b,a) if sw else (a,b); return 255*(1-((1-op)*i+op*cl(M[mode](i,m))))
def lev(x,q): w_,k,g_=q; return 255*np.clip((x-w_)*k/255,0,1)**g_
def fin(x,p): return np.round(np.clip(smooth(x,LOCK[:4]+[p['T0'][0]]+LOCK[5:]),0,255))
def make(n,p):
    if n[0]=='_': 
        x=X
        for ch,j in {'_LGU':(('L',0),('G',0),('U',0)),'_GUL':(('G',0),('U',0),('L',0)),'_LG':(('L',0),('G',0)),'_L2U':(('L',0),('G',0),('U',0),('U',1))}[n]:
            if ch=='L': x=lev(x,p['L0'])
            if ch=='G': x=np.round(N.gaussian_filter(x,p['G0'][0]))
            if ch=='U': r,a=p['U%d'%j]; x=np.round(np.clip(x+a*(x-N.gaussian_filter(x,r)),0,255))
        return fin(x,p)
    mo,inv,sw=n.split('/'); return fin(lev(blend(p,mo,inv=='inv',sw=='blurbase'),p['L0']),p)
def new2(rg): return dict(L0=[rg.uniform(0,80),np.exp(rg.uniform(0,1.8)),np.exp(rg.uniform(-.8,1.1))],B=[np.exp(rg.uniform(-.7,3.2)),rg.uniform(.3,1)],G0=[np.exp(rg.uniform(-1,.6))],U0=[np.exp(rg.uniform(-1,2)),np.exp(rg.uniform(-1,1.5))],U1=[np.exp(rg.uniform(-1,2)),np.exp(rg.uniform(-1,1.5))],T0=[rg.uniform(.8,3)])
def fit(n,sec,rg,start=None,h=left,init=22):
    T1=time.time(); b=(9,None); k=0
    while time.time()-T1<sec:
        if start is not None and k==0: p=start
        elif start is None and k<init: p=new2(rg)
        else:
            p=json.loads(json.dumps(b[1])); q_=.4 if time.time()-T1>sec*.65 else 1.1
            for a in p:
                for i in range(len(p[a])):
                    if rg.random()<.5: p[a][i]=float(np.clip(p[a][i]*np.exp(rg.normal(0,.17*q_))+(rg.normal(0,4*q_) if a=='L0' and i==0 else 0),0 if a=='L0' and i==0 else .05,1 if a=='B' and i==1 else 200))
        s=loss(make(n,p),h); k+=1; b=min(b,(s,p),key=lambda v:v[0])
    return b,k
def report(n,b,k):
    m=make(n,b[1]); q=Q.parts(m,~left); d=dots(m,False); d2=dots(m,True); print(f'{n:24s} error fit {b[0]:.3f} test {loss(m,~left):.3f} | corr {q[0]:.3f} {q[1]:.3f} {q[2]:.3f} | dots {float(d[0]):.3f}/{float(d[1]):.3f} right {float(d2[0]):.3f}/{float(d2[1]):.3f} | {k} runs',{a:np.round(v,2).tolist() for a,v in b[1].items() if (a[0] in 'LTB' if n[0]!='_' else a!='B')},flush=True); nm=n.replace('/','-'); json.dump(b[1],open(f'{S}/bl_{nm}.json','w')); np.save(f'{S}/bl_{nm}.npy',m)
if __name__=='__main__':
    ALL=[f'{m}/{i}/{s}' for m in M for i in('plain','inv') for s in('sharpbase','blurbase') if not(s=='blurbase' and m in('multiply','screen','merge','darken','lighten','normal'))]+['_LGU','_GUL','_LG','_L2U']
    ns=A_[4:] or ALL[SH::4]
    if SH==0: print(len(ALL),'candidates')
    for n in ns: b,k=fit(n,SEC,np.random.default_rng(SH)); report(n,b,k)
