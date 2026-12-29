"""Which smoothing made image 49? Gaussian blur of any drawing makes log power fall linearly in f^2 with slope -(2 pi sigma)^2,
equally in all directions. Controls: silhouette of image 72 at the same 72 dpi, blurred by Gaussian or by G'MIC smooth, truncated to
whole levels like the page. Also ray test on the faint 1-6 level zone: share of energy in line-like (elongated) detail."""
import os, subprocess, numpy as np
from scipy import ndimage as N
S=os.environ['SCRATCH']; a=np.load('native_art/oak49.npy'); a=np.round(a); o=np.load('native_art/oak72.npy')
bg,_=N.label(~N.binary_dilation(o>8)); e=np.unique(np.r_[bg[0],bg[-1],bg[:,0],bg[:,-1]]); sil=(~np.isin(bg,e[e>0]))*255.
def gm(x,p,it=1):
    f=f'{S}/oakin.npy'; from PIL import Image; Image.fromarray(np.clip(x,0,255).astype('uint8')).save(S+'/oak_in.png')
    subprocess.run(['gmic',S+'/oak_in.png']+['smooth',','.join(map(str,p))]*it+['-o',S+'/oak_out.tiff,float'],check=True,capture_output=True)
    r=np.asarray(Image.open(S+'/oak_out.tiff')).astype(float); return r if r.ndim==2 else r[...,0]
def spec(m):
    h=np.outer(np.hanning(m.shape[0]),np.hanning(m.shape[1])); F=np.abs(np.fft.fft2(m*h))**2; fy=np.fft.fftfreq(m.shape[0])[:,None]; fx=np.fft.fftfreq(m.shape[1])[None]; f=np.hypot(fy,fx); b=np.arange(.015,.2,.005)
    return b+.0025,np.array([np.log(F[(f>=q)&(f<q+.005)].mean()) for q in b])
f,ps=spec(sil)
def test(n,m):
    m=np.ceil(m-2e-3) if n!='page 49' else m; _,p=spec(m); fl=np.log((m.size/12)*.14)   # rounding-noise floor
    k=(p>fl+2); k=k&(np.cumsum(~k)==0); d=(p-ps)[k]; c=np.polyfit(f[k]**2,d,1); R2=1-np.var(d-np.polyval(c,f[k]**2))/np.var(d) if k.sum()>3 else float('nan')
    g=np.where((m>=1)&(m<=6),1,0)>0; L=N.gaussian_filter(m,.7)-N.gaussian_filter(m,2); 
    print(f'{n:30s} usable to f={f[k].max():.3f}; Gaussian sigma from slope {np.sqrt(max(-c[0],0))/(2*np.pi):.2f} px, linear R2 {R2:.3f}; faint-zone roughness {np.abs(L)[g].mean():.3f}')
print('native size',a.shape); test('page 49',a)
for s in (3,4,5,6): test(f'Gaussian sigma {s}',N.gaussian_filter(sil,s))
for nm,p,i in (('GMIC star settings',(60,.1,.001,.6,1.1,.8,30),1),('GMIC defaults',(60,.7,.3,.6,1.1,.8,30),1),('GMIC very strong',(400,.1,.001,.6,1.1,.8,30),1),('GMIC very strong x4',(400,.1,.001,.6,1.1,.8,30),4)): test(nm,gm(sil,p,i))
