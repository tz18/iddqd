"""Checks behind art_dissolve_gimp.py. (1) Is the dot grid read correctly: re-enlarge the extracted dots and compare with the page.
(2) GIMP pattern in blocks of the picture (survives small grid slips), with a simulated control that has slips built in. (3) Random dissolve or
error-diffusion dither: correlation of neighbouring residuals (dot minus expected chance). (4) solid black areas."""
import os, numpy as np, art_native_grid as G
from PIL import Image
from scipy import ndimage as N
S=os.environ['SCRATCH']; d,m,X=np.load(S+'/d74.npy'); d=d>0; a=G.load(74)[2009:3140,650:1800]<128
# exact grid by edges
def fit(e,n):
    b=(0,)
    for s in np.arange(4.160,4.172,.0005):
        for o in np.arange(0,s,.1): t=np.floor(o+np.arange(int((n-o)/s))*s+.5).astype(int); v=e[t[t<n]].sum()/e.sum(); b=max(b,(v,s,o))
    return b
ex=np.abs(np.diff(np.pad(a.astype(int),((0,0),(1,0))),axis=1)).sum(0); ey=np.abs(np.diff(np.pad(a.astype(int),((1,0),(0,0))),axis=0)).sum(1); fx,fy=fit(ex,len(ex)),fit(ey,len(ey))
print('(1) share of dot edges on the grid: x %.3f (spacing %.4f), y %.3f (spacing %.4f)'%(fx[0],fx[1],fy[0],fy[1]))
bx=np.floor(fx[2]+np.arange(int((a.shape[1]-fx[2])/fx[1]))*fx[1]+.5).astype(int); by=np.floor(fy[2]+np.arange(int((a.shape[0]-fy[2])/fy[1]))*fy[1]+.5).astype(int)
E_=a[np.ix_(by[:-1]+1,bx[:-1]+1)]; r=np.zeros_like(a)
for i,j in np.argwhere(E_): r[by[i]:by[i+1],bx[j]:bx[j+1]]=1
k=(slice(by[0],by[-1]),slice(bx[0],bx[-1])); print('    re-enlarged dots against the page: identical black %.4f, dots %d (earlier extraction %d)'%((r[k]&a[k]).sum()/(r[k]|a[k]).sum(),E_.sum(),d.sum())); np.save(S+'/d74exact.npy',E_)
T=np.load(S+'/dis/T.npy'); M=len(T); t=(T-T.mean())/T.std(); FT=np.fft.rfft2(t); dens=lambda D:np.clip(N.gaussian_filter(D.astype(float),2.5),.0005,.98)
def z(D):
    w=dens(D); A=np.zeros((M,M)); A[:D.shape[0],:D.shape[1]]=(D-w)/np.sqrt(np.maximum(w*(1-w),.02)); C=np.fft.irfft2(np.conj(np.fft.rfft2(A))*FT,s=(M,M))[:M-300,:M-300]; return (C.max()-C.mean())/C.std()
sim=T[500:500+E_.shape[0],200:200+E_.shape[1]]>40*(1-dens(E_)); B=[(y0,x0) for y0 in range(60,E_.shape[0]-60,45) for x0 in range(60,200,45) if E_[y0:y0+60,x0:x0+60].sum()>60]
print('(2) whole picture, 8 orientations, exact grid: max z %.1f (simulated GIMP %.1f)'%(max(z(np.rot90(q,k_)) for q in (E_,E_[:,::-1]) for k_ in range(4)),z(sim)))
u=[max(z(np.rot90(E_[y0:y0+60,x0:x0+60][:,::s_],k_)) for s_ in (1,-1) for k_ in range(4)) for y0,x0 in B[:8]]; v=[z(sim[y0:y0+60,x0:x0+60]) for y0,x0 in B[:8]]; print('    60x60 blocks: page max z',np.round(u,1).tolist(),'| simulated GIMP',np.round(v,1).tolist())
w=np.clip(m/255,0,1); R=(d-w)/np.sqrt(np.maximum(w*(1-w),1e-4)); K=(w>.02)&(w<.8); f=lambda R_,i,j:(lambda A,B_,q:float((A*B_)[q].mean()))(R_,np.roll(R_,(i,j),(0,1)),K&np.roll(K,(i,j),(0,1)))
def ed(w):
    q=np.pad(w.astype(float).copy(),((0,1),(1,1))); o=np.zeros_like(w,bool)
    for i in range(w.shape[0]):
        for j in range(1,w.shape[1]+1): o[i,j-1]=q[i,j]>.5; e=q[i,j]-o[i,j-1]; q[i,j+1]+=e*7/16; q[i+1,j-1]+=e*3/16; q[i+1,j]+=e*5/16; q[i+1,j+1]+=e/16
    return o
rg=np.random.default_rng(1)
for n,D in (('page',d),('random dissolve',rg.random(w.shape)<w),('error-diffusion dither',ed(w))): Q=(D-w)/np.sqrt(np.maximum(w*(1-w),1e-4)); print(f'(3) {n:22s} neighbour correlation: right {f(Q,0,1):+.3f}, below {f(Q,1,0):+.3f}, diagonal {f(Q,1,1):+.3f} (n={int(K.sum())}, +-{1/np.sqrt(K.sum()):.3f})')
so=N.minimum_filter(m,3)>=250; print('(4) dot share deep inside solid black: %.3f of %d pixels'%(d[so].mean(),so.sum()))
