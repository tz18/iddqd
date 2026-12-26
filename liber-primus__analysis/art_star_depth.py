"""Does the simulated star have the right DEPTH, not only the right outline? The real star of image 41 is 1 level deep from
centre to tip. G'MIC smooth on one speck, float output, then converted to 8 bits by rounding or by truncation."""
import numpy as np, subprocess, tempfile, os
from PIL import Image
W=tempfile.mkdtemp(dir=os.environ.get('SCRATCH'))
c=np.round(255-np.load('native_art/dragon41L.npy')).astype(int); R=c[248:301,13:66]; P=R>=1; yy,xx=np.mgrid[-26:27,-26:27]; m=~((xx>14)&(yy<-6))
def sim(sz,d,amp,sh,an=0.001):
    a=np.full((81,81),255,'uint8'); h=sz//2; a[40-h:40-h+sz,40-h:40-h+sz]=255-d; Image.fromarray(a).save(W+'/q.png')
    subprocess.run(['gmic',W+'/q.png','smooth',f'{amp},{sh},{an},0.6,1.1,0.8,30','o',W+'/q.tiff,float'],stderr=subprocess.DEVNULL,check=True)
    return 255-np.asarray(Image.open(W+'/q.tiff')).astype(float).reshape(81,81)
def cmp(r):
    return max(((((Q>=1)&P&m).sum()/(((Q>=1)|P)&m).sum()),(Q==R)[m].mean()) for i in(-1,0,1) for j in(-1,0,1) for Q in [r[14+i:67+i,14+j:67+j]])
f=sim(3,60,60,0.1); print('darkness along 0-degree ray before 8-bit conversion (3x3 dot, 60 dark):',np.round(f[40,40:70:3],2))
o=[]
for sz in (1,2,3,4,5):
    for d in (1,2,4,10,60):
        for amp in (30,40,50,60,80):
            f=sim(sz,d,amp,0.1)
            for nm,r in (('round',np.floor(f+.5)),('truncate',np.ceil(f-2e-3))):
                r=r.astype(int); u,e=cmp(r); o.append((u,e,nm,sz,d,amp,r[38:43,38:43].max(),r[40,55]))
for nm in ('round','truncate'):
    print(nm,'- best by outline overlap, then best with centre <= 2 levels')
    q=sorted((v for v in o if v[2]==nm),reverse=True)
    for v in q[:2]+[v for v in q if v[6]<=2][:3]: print('   overlap %.2f, identical pixels %.3f, %s, dot %dx, darkness %d, amplitude %d, centre depth %d, ray depth %d'%v)
print('truncate, ALL G\'MIC defaults (amplitude 60, sharpness 0.7, anisotropy 0.3), 3x3 speck by darkness:')
for d in (1,2,3,4,6,10,20):
    r=np.ceil(sim(3,d,60,.7,.3)-2e-3).astype(int); u,e=cmp(r); print(f'   speck value {255-d}: overlap {u:.2f}, identical pixels {e:.3f}, centre depth {r[38:43,38:43].max()}, ray depth {r[40,55]}')
