"""Shape of the blur of image 49: trunk cross-sections against a bar blurred by real programs. Each program blurs a step edge; the bar is
the difference of two shifted step responses (free: width, centre, sigma scale +-25 %), rounded or truncated (0 stays 0)."""
import os, subprocess, numpy as np
from PIL import Image
from scipy import ndimage as N, optimize as O
W=os.environ['SCRATCH']+'/oak/'; a=np.round(np.load('native_art/oak49.npy')); E=np.zeros((60,160),'uint8'); E[:,80:]=255; Image.fromarray(E).save(W+'step.png'); sg=4.6; K={}
x=np.arange(160)-79.5; K['exact Gaussian']=N.gaussian_filter1d(E[30].astype(float),sg,truncate=8)
b=E[30].astype(float); 
for _ in range(3): b=N.uniform_filter1d(b,9)
K['3 box blurs (SVG/CSS style)']=b; K['1 box']=N.uniform_filter1d(E[30].astype(float),17); K['tent (2 box)']=N.uniform_filter1d(N.uniform_filter1d(E[30].astype(float),11),11)
def r(c,n):
    f=W+'k.png'; os.path.exists(f) and os.remove(f); subprocess.run(c+[f] if c[0]!='gimp' else c,capture_output=True)
    if os.path.exists(f): K[n]=np.asarray(Image.open(f).convert('L')).astype(float)[30]
r(['convert',W+'step.png','-blur',f'0x{sg}'],'ImageMagick -blur'); r(['gmic',W+'step.png','blur',str(sg),'o'],'GMIC blur'); r(['gmic',W+'step.png','blur',f'{sg},1,0','o'],'GMIC blur Deriche')
def rle(v,s):   # GIMP <= 2.8 'RLE' Gaussian as I remember its source: integer kernel floor(255*exp(-i^2/2s^2)), cut where it reaches 0, integer division
    i=np.arange(1,60); c=(255*np.exp(-i*i/(2*s*s))).astype(int); c=c[c>0]; k=np.r_[c[::-1],255,c]; return np.floor(N.convolve1d(v,k)/k.sum())
K['GIMP 2.8 RLE (re-created)']=rle(E[30].astype(float),sg)
lin=lambda u:np.where(u<=.04045,u/12.92,((u+.055)/1.055)**2.4); s8=lambda u:np.where(u<=.0031308,12.92*u,1.055*np.maximum(u,1e-9)**(1/2.4)-.055)
K['Gaussian in linear light']=255-255*s8(N.gaussian_filter1d(lin(1-E[30]/255.),sg,truncate=8))
rad=round(np.sqrt(-(sg**2*2)*np.log(1/255.))-1); 
for m,n in ((0,'IIR'),(1,'RLE')):
    s=f'(let* ((i (car (gimp-file-load 1 "{W}step.png" "x"))) (d (car (gimp-image-get-active-drawable i)))) (plug-in-gauss 1 i d {rad} {rad} {m}) (file-png-save 1 i d "{W}k.png" "x" 0 6 0 0 0 0 0))(gimp-quit 0)'
    r(['gimp','-i','-d','-f','-b',s],f'GIMP 2.10 Gaussian {n}')
for n in list(K)[4:]: print(f'  {n}: step response',K[n][66:94:3].round(1))
print('  exact: ',K['exact Gaussian'][66:94:3].round(1))
rows=(160,164,168,172,176); print('programs measured:',list(K))
for n,k in K.items():
    st=np.interp; res=[]; sig=[]; T=[]
    for y in rows:
        v=a[y]; c=int(np.nonzero(v>150)[0].mean()); p=v[c-26:c+27]; t=np.arange(-26,27.)
        f=lambda q:np.interp((t-q[0]+q[1]/2)*q[2],x,k)-np.interp((t-q[0]-q[1]/2)*q[2],x,k)
        best=min((O.minimize(lambda q:((f(q)-p)**2).mean(),(0,w,s),method='Nelder-Mead') for w in (11,15) for s in (.9,1.1)),key=lambda z:z.fun); d=f(best.x); res.append(np.sqrt(best.fun)); sig.append(sg/best.x[2]); T.append(np.r_[(p-d)[(p>=1)&(p<=12)]])
    print(f'{n:30s} rms misfit {np.mean(res):.2f} levels (rows {" ".join(f"{q:.1f}" for q in res)}); sigma {np.mean(sig):.2f}; page minus model in the 1-12 level tail {np.mean(np.concatenate(T)):+.2f}')
