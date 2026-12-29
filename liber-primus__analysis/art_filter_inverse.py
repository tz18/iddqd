"""Stars and halos: one process? Can the filter be undone? argv: step da.
(1) Reach: how far faint marks extend from ink, against the ray length of the same drawing.
(2) Forward: settings of the star, applied to solid ink only, truncated: overlap of the predicted and real faint zone.
(3) Inverse by residual correction x <- clip(x + (y - F(x))), F = G'MIC smooth: on a known drawing (truth available), then on
the art. Reports the misfit |F(x)-y| and the faint ink left off the lines in x (a true inverse should gather it into specks)."""
import numpy as np, subprocess, tempfile, os, sys
from PIL import Image
from scipy import ndimage as N
da=float(sys.argv[1]); W=tempfile.mkdtemp(dir=os.environ.get('SCRATCH'))
def F(x,amp=60,sh=.1,an=.001,trunc=True):
    Image.fromarray((255-x).astype('float32')).save(W+'/a.tiff')
    subprocess.run(['gmic',W+'/a.tiff','smooth',f'{amp},{sh},{an},0.6,1.1,0.8,{da:g}','o',W+'/b.tiff,float'],stderr=subprocess.DEVNULL,check=True,env={**os.environ,'OMP_NUM_THREADS':'1'})
    r=255-np.asarray(Image.open(W+'/b.tiff')).astype(float).reshape(x.shape); return np.ceil(np.clip(r,0,255)-2e-3) if trunc else np.clip(r,0,255)
def load(n): return np.round(255-np.load(f'native_art/{n}.npy'))
def inv(y,n=25,**k):
    x=y.copy(); best=(9e9,x)
    for _ in range(n):
        f=F(x,trunc=False,**k); e=np.abs(np.ceil(f-2e-3)-y).mean()
        if e<best[0]: best=(e,x.copy())
        x=np.clip(x+.7*(y-f),0,255)
    return best
print(f'== da={da:g}')
if da==30:
    for n in ('dragon41L','tree25','crossL17'):
        c=load(n); D=N.distance_transform_edt(c<=100); p=[(c[(D>=k)&(D<k+1)]>=1).mean() for k in range(1,33)]
        print(f'(1) {n}: share of pixels marked at 1..32 px from ink:',' '.join(f'{v:.2f}' for v in p))
for n,amps in (('dragon41L',(60,)),('tree25',(15,20,60)),('crossL17',(15,20,60))):
    c=load(n)[:500]; ink=np.where(c>100,c,0); D=N.distance_transform_edt(c<=100); z=(D>=3)&(D<=30)
    for a in amps:
        for sh in (.1,.3,.7):
            f=F(ink,a,sh,.3); A=(f>=1)&z; B=(c>=1)&z; print(f'(2) {n} amplitude {a} sharpness {sh}: overlap {(A&B).sum()/max(1,(A|B).sum()):.2f}; real marks {B.sum()/z.sum():.2f} of zone, predicted {A.sum()/z.sum():.2f}; r={np.corrcoef(np.minimum(f[z],40),np.minimum(c[z],40))[0,1]:.2f}')
t=np.zeros((160,160)); yy,xx=np.mgrid[:160,:160]; t[:,40:44]=255; t[np.abs(yy-xx*.6-40)<2.5]=255; t[30:33,100:103]=60; t[120:123,80:83]=1
y=F(t); e,x=inv(y); print(f'(3) known drawing: error against truth, filtered {np.abs(y-t).mean():.2f} -> undone {np.abs(x-t).mean():.2f}; refiltered misfit {e:.2f}')
c=load('dragon41L'); y=c[185:305,:227]; e0=np.abs(F(y)-y).mean(); e,x=inv(y); D=N.distance_transform_edt(y<=100); z=D>3
print(f'(3) dragonfly body: misfit before {e0:.2f}, after {e:.2f}; faint ink off the lines {y[z].sum():.0f} -> {x[z].sum():.0f}; marked pixels {(y[z]>=.5).sum()} -> {(x[z]>=.5).sum()}')
Image.fromarray(np.vstack([np.clip(255-40*v,0,255) for v in (y,x)]).astype('uint8')).resize((908,960),0).save(f"{os.environ['SCRATCH']}/inv{da:g}.png")
