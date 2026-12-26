"""Rival for the 12-ray star: GIMP Filters > Light and Shadow > Sparkle with 'Inverse', on one dark or faint dot. Same score as
art_greycstoration_match.py (overlap with the real star of image 41) plus the level profile along a ray: real = flat 1."""
import numpy as np, subprocess, tempfile, os, itertools
from PIL import Image
from scipy import ndimage as N
W=tempfile.mkdtemp(dir=os.environ.get('SCRATCH'))
c=np.round(255-np.load('native_art/dragon41L.npy')); y,x=274,39; P=c[y-26:y+27,x-26:x+27]>=1; yy,xx=np.mgrid[-26:27,-26:27]; m=~((xx>14)&(yy<-6))
jobs=[]; s=''
for d in (255,40):
    a=np.full((201,201,3),255,'uint8'); a[99:102,99:102]=255-d; Image.fromarray(a).save(f'{W}/d{d}.png')
for d,p,l,fl,ang in itertools.product((255,40),(6,12),(15,23,35),(0.05,0.2,0.5,1.0),(0,15)):
    f=f'{W}/o{len(jobs)}.png'; jobs.append((f,d,p,l,fl,ang))
    s+=f'(let* ((i (car (gimp-file-load 1 "{W}/d{d}.png" "x"))) (w (car (gimp-image-get-active-drawable i)))) (plug-in-sparkle 1 i w 0.0003 {fl} {l} {p} {ang} 1.0 0.0 0.0 0.0 FALSE TRUE FALSE 0) (file-png-save 1 i w "{f}" "x" 0 6 0 0 0 0 0) (gimp-image-delete i))\n'
k=4; L=s.splitlines(); pr=[]
for q in range(k):
    fn=f'{W}/b{q}.scm'; open(fn,'w').write('\n'.join(L[q::k])+'\n(gimp-quit 0)\n'); pr.append(subprocess.Popen(['timeout','90','gimp','-i','-d','-f','-b','-'],stdin=open(fn),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL))
[q.wait() for q in pr]
R=[]
for f,*p in jobs:
    if not os.path.exists(f): continue
    r=255-np.asarray(Image.open(f).convert('L')).astype(int); b=0,1
    for T in (1,2,4,8,16,32,64):
        for dy in (-1,0,1):
            for dx in (-1,0,1): Q=r[74+dy:127+dy,74+dx:127+dx]>=T; u=((Q|P)&m).sum(); b=max(b,((Q&P&m).sum()/u,T))
    R.append((b[0],b[1],p,r[100,102:130:3].tolist()))
R.sort(key=lambda q:-q[0]); print(f'Sparkle inverse: {len(R)} of {len(jobs)} runs finished; those that marked the paper: {sum(max(q[3])>0 for q in R)}')
for q in R[:6]: print(f'   IoU {q[0]:.3f} at threshold {q[1]}; dot darkness, points, length, flare, angle = {q[2]}; levels along 0-degree ray {q[3]}')
fl=[q for q in R if max(q[3])>0]; print('   flat rays (max/min of first 6 samples <= 2):',sum(min(q[3][:6])>0 and max(q[3][:6])/min(q[3][:6])<=2 for q in fl),'of',len(fl))
