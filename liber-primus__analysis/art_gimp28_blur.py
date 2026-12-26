"""art_oak_kernel.py repeated with the real GIMP 2.8.10 (Ubuntu 14.04 package; wrapper $SCRATCH/g28.sh), IIR and RLE, on grey, RGB and
transparent-layer input. Also sigma against GIMP radius, to see whether the page's blur is a round radius."""
import os, re, subprocess, numpy as np
from PIL import Image
from scipy import ndimage as N, optimize as O
S=os.environ['SCRATCH']; W=S+'/oak/'; a=np.round(np.load('native_art/oak49.npy')); E=np.zeros((60,160),'uint8'); E[:,80:]=255; Image.fromarray(E).save(W+'s_grey.png'); Image.fromarray(np.dstack([255-E]*3)).save(W+'s_rgb.png'); Image.fromarray(np.dstack([E*0]*3+[E]),'RGBA').save(W+'s_alpha.png')
J=[(k,m,r) for k in ('grey','rgb','alpha') for m in (0,1) for r in (15,)]+[('rgb',m,r) for m in (0,1) for r in (14,15,16,17,18)]; J=list(dict.fromkeys(J)); sc=[]
for k,m,r in J: sc.append(f'(let* ((i (car (gimp-file-load 1 "{W}s_{k}.png" "x"))) (d (car (gimp-image-get-active-drawable i)))) (plug-in-gauss 1 i d {r} {r} {m}) (file-png-save 1 i d "{W}q_{k}{m}{r}.png" "x" 0 6 0 0 0 0 0) (gimp-image-delete i))')
subprocess.run([S+'/g28.sh','gimp-2.8','-i','-d','-b','-'],input='\n'.join(sc)+'\n(gimp-quit 0)\n',text=True,capture_output=True,timeout=80)
x=np.arange(160)-79.5; sg0=5.0; K={'exact Gaussian':(N.gaussian_filter1d(E[30].astype(float),sg0,truncate=8),sg0)}
for k,m,r in J:
    f=f'{W}q_{k}{m}{r}.png'
    if not os.path.exists(f): print('no output',k,m,r); continue
    im=np.asarray(Image.open(f)).astype(float); v=im[30] if im.ndim==2 else im[30,:,3] if im.shape[2]==4 else 255-im[30,:,0]
    s=O.minimize_scalar(lambda s:((N.gaussian_filter1d(E[30].astype(float),s,truncate=8)-v)**2).sum(),bounds=(2,9),method='bounded').x; K[f'GIMP 2.8.10 {"RLE" if m else "IIR"} {k} radius {r}']=(v,s)
rows=(160,164,168,172,176)
for n,(k,s0) in K.items():
    res=[];T=[];wd=[]
    for y in rows:
        v=a[y]; c=int(np.nonzero(v>150)[0].mean()); p=v[c-26:c+27]; t=np.arange(-26,27.); f=lambda q,z=1:np.interp((t-q[0]+q[1]/2)*z,x,k)-np.interp((t-q[0]-q[1]/2)*z,x,k)
        fr=lambda q:f(q[:2],q[2]); b=min((O.minimize(lambda q:((fr(q)-p)**2).mean(),(0,w,s0/5.1),method='Nelder-Mead') for w in (11,14)),key=lambda z:z.fun); fx=O.minimize(lambda q:((f(q)-p)**2).mean(),(0,12),method='Nelder-Mead'); res.append((np.sqrt(b.fun),np.sqrt(fx.fun),s0/b.x[2])); T+=list((p-fr(b.x))[(p>=1)&(p<=12)])
    r=np.median(res,0); print(f'{n:36s} true sigma {s0:.2f} | free sigma: rms {r[0]:.2f} at sigma {r[2]:.2f}, tail bias {np.mean(T):+.2f} | radius as set: rms {r[1]:.2f}')
