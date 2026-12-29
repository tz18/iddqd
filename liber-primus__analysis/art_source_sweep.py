"""Every G'MIC GUI filter (defaults) + ImageMagick/OpenCV-style basics on the real source insect, scored against the page art.
argv: gmic_stdlib.gmic plate.jpg shard nshards. Input: mayfly 5 of the plate, mirrored and scaled onto the native art grid,
label and neighbours outside the scored zone. r_all = correlation of darkness; r_faint = same where the art is 3+ px off solid ink."""
import numpy as np, re, subprocess, sys, os, tempfile
from PIL import Image
from scipy import ndimage as N
W=tempfile.mkdtemp(dir=os.environ.get('SCRATCH')); _,mir,s,sy,a,tx,ty,k=np.load('native_art/mayfly_param.npy')
y=np.round(255-np.load('native_art/dragon41L.npy'))[:215]; H,Wd=y.shape; yy,xx=np.mgrid[:H,:Wd]
rgb=np.asarray(Image.open(sys.argv[2]).convert('RGB')).astype(float); im=np.dstack([N.map_coordinates(rgb[...,c],[100+(yy-86-ty)/sy,381-(xx-121-tx)/s],order=1,cval=255) for c in range(3)])
im[38:62,112:130]=255; Image.fromarray(np.clip(im+.5,0,255).astype('uint8')).save(W+'/c.png'); Image.fromarray(np.clip(im.mean(2)+.5,0,255).astype('uint8')).save(W+'/g.png')
Z=yy<188; Z&=~((yy>36)&(yy<64)&(xx>110)&(xx<132)); far=Z&(N.distance_transform_edt(y<=100)>3)
def score(f):
    m=255.-np.asarray(Image.open(f).convert('L')).astype(float)
    if m.shape!=y.shape or m[Z].std()<1e-6: return None
    return tuple(round(float(np.corrcoef(m[q],y[q])[0,1]) if m[q].std()>0 else 0,3) for q in (Z,far))
from art_gmic_defaults import filters
J=[(n,c,ar) for n,c,ar in filters(sys.argv[1]) if 'download' not in c]; J=J[int(sys.argv[3])::int(sys.argv[4])]; R=[]
if sys.argv[3]=='0':
    for q in 'cg': R.append((*score(f'{W}/{q}.png'),'unfiltered source '+q))
bad=0
for n,c,ar in J:
    f=W+'/o.png'
    if os.path.exists(f): os.remove(f)
    try: subprocess.run(['gmic',W+'/g.png','to_rgb',c]+([','.join(ar)] if ar else [])+['k[0]','to_rgb','c','0,255','o',f],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=5,env={**os.environ,'OMP_NUM_THREADS':'1'}); q=score(f)
    except Exception: q=None
    if q: R.append((*q,f'{n} [{c}]'))
    else: bad+=1
print(f'# shard {sys.argv[3]}: {len(J)} filters, {bad} without usable output')
for r in R: print('%.3f %.3f %s'%r)
