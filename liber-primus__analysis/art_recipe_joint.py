"""Placement (scale down/across, rotation, position; no bending) and recipe fitted together through the 2014 filter. Interpolation: linear or
cubic. Fitted on the left half, tested on the right. Dot scores both ways, outside the retouched body. argv: plate seed seconds order"""
import sys; P0,sd,sec,od=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]); sys.argv=['x',P0,'0','0','pre']
import art_mayfly28 as Q
from art_mayfly28 import *
PL=(255-np.asarray(Image.open(P0).convert('L')).astype(float))[:,::-1]; H,W_=y.shape; gy,gx=np.mgrid[:H,:W_].astype(float); PF=N.spline_filter(PL,3) if od==3 else PL
z=np.load(S+'/ex.npz'); E,t,B=z['E'],z['t'],z['B']; h,w=E.shape; full=np.zeros(y.shape,bool); r,c_=np.nonzero(B); r=r+12; c_=c_-15; g=(r<H)&(c_>=0)&(c_<W_); full[r[g],c_[g]]=True; Q.ins=ins&~full
def place(q): sy,sx,ro,a,b=q; u,v=gy-107,gx-120; return np.clip(N.map_coordinates(PF,[(u*np.cos(ro)-v*np.sin(ro))/sy+a,(u*np.sin(ro)+v*np.cos(ro))/sx+b],order=od,prefilter=False),0,255)
def go(p): return np.ceil(step(place(p['P']),'LGS',p,LOCK[:4]+[p['T'][0]]+LOCK[5:])-2e-3)
def dots(a,right):
    o=np.full((h,w),-1.); r,c_=np.mgrid[:h,:w]; r=r+12; c_=c_-15; g=(r<H)&(c_>=0)&(c_<W_); o[g]=a[r[g],c_[g]]; P=o>=t; k=(o>=0)&(np.arange(h)[:,None]<178)&~B&((np.arange(w)>=135)|(not right)); u=(P&E&k).sum(); return round(u/(E&k).sum(),3),round(u/(P&k).sum(),3)
if __name__=='__main__':
    rg=np.random.default_rng(sd); T=time.time(); p=json.load(open(f'{S}/r74_{1+sd%3}.json')); p={k:p[k] for k in('L0','G0','T')}; p['P']=[rg.uniform(1.,1.012),rg.uniform(1.,1.012),rg.normal(0,.003),110.5+rg.normal(0,.3),141+rg.normal(0,.3)]; b=(Q.sc(go(p),left),p); n=0; sg=dict(P=[.002,.002,.002,.15,.15]); f=1.; 
    while time.time()-T<sec:
        p=json.loads(json.dumps(b[1])); w_=rg.random()
        if w_<.65: p['P']=[v+rg.normal(0,s*f)*(rg.random()<.6) for v,s in zip(p['P'],sg['P'])]
        if w_>.45:
            for k in('L0','G0','T'):
                for i in range(len(p[k])):
                    if rg.random()<.5: p[k][i]=float(np.clip(p[k][i]*np.exp(rg.normal(0,.12*f))+(rg.normal(0,3*f) if k=='L0' and i==0 else 0),0 if k=='L0' and i==0 else .05,150))
        s=Q.sc(go(p),left); n+=1; f=max(.2,f*(1.15 if s>b[0] else .992)); b=max(b,(s,p),key=lambda v:v[0])
    m=go(b[1]); q=Q.parts(m,~left); P=b[1]['P']; print(f'seed {sd} order {od}: {n} runs fit {b[0]:.4f} test {np.mean(q):.4f} (insect {q[0]:.3f} detail {q[1]:.3f} paper {q[2]:.3f}) dots all {dots(m,False)} right half {dots(m,True)} | scale {P[0]:.4f} {P[1]:.4f} rot {np.degrees(P[2]):+.2f} at {P[3]:.2f},{P[4]:.2f}',{k:np.round(b[1][k],2).tolist() for k in('L0','G0','T')}); json.dump(b[1],open(f'{S}/jt_{sd}.json','w')); np.save(f'{S}/jt_{sd}.npy',m)
