"""The star made inside real GIMP 2.8.10 by its real G'MIC plug-in 1.5.7.1 (2014): one speck on white, plug-in-gmic called with the
smooth filter, saved as 8 bit by GIMP itself. No assumption about rounding. Compared with the star of image 41 as in art_star_depth.py."""
import os, subprocess, numpy as np, itertools
from PIL import Image
S=os.environ['SCRATCH']; W=S+'/star28/'; os.makedirs(W,exist_ok=True)
c=np.round(255-np.load('native_art/dragon41L.npy')).astype(int); R=c[248:301,13:66]; P=R>=1; yy,xx=np.mgrid[-26:27,-26:27]; m=~((xx>14)&(yy<-6))
J=[]; 
for sz,d in itertools.product((1,2,3,4,5),(1,2,4,20,60)):
    a=np.full((81,81),255,'uint8'); h=sz//2; a[40-h:40-h+sz,40-h:40-h+sz]=255-d; Image.fromarray(np.dstack([a]*3)).save(f'{W}i{sz}_{d}.png')
for (sz,d),(amp,sh,an),da in itertools.product(itertools.product((1,2,3,4,5),(1,2,4,20,60)),((60,.7,.3),(60,.1,.001),(60,.1,.3),(80,.1,.001),(60,0,.3)),(30,)): J.append((sz,d,amp,sh,an,da))
J+=[(3,2,60,.1,.001,da) for da in (15,20,22.5,25,36,45,60)]
L=[f'(let* ((i (car (gimp-file-load 1 "{W}i{sz}_{d}.png" "x"))) (w (car (gimp-image-get-active-drawable i)))) (plug-in-gmic 1 i w 1 "-smooth {amp},{sh},{an},0.6,1.1,0.8,{da}") (set! w (car (gimp-image-flatten i))) (file-png-save 1 i w "{W}o{n}.png" "x" 0 6 0 0 0 0 0) (gimp-image-delete i))' for n,(sz,d,amp,sh,an,da) in enumerate(J)]
pr=[]
for q in range(2):
    open(f'{W}b{q}.scm','w').write('\n'.join(L[q::2])+'\n(gimp-quit 0)\n'); pr.append(subprocess.Popen([S+'/g28.sh','gimp-2.8','-i','-d','-b','-'],stdin=open(f'{W}b{q}.scm'),stdout=open(f'{W}l{q}','w'),stderr=subprocess.STDOUT,env={**os.environ,'GD':f'{S}/gcfg_s{q}'}))
for p in pr:
    try: p.wait(85)
    except subprocess.TimeoutExpired: p.kill()
o=[];miss=0
for n,j in enumerate(J):
    f=f'{W}o{n}.png'
    if not os.path.exists(f): miss+=1; continue
    r=255-np.asarray(Image.open(f).convert('L')).astype(int); u,e=max(((((Q>=1)&P&m).sum()/(((Q>=1)|P)&m).sum()),(Q==R)[m].mean()) for i in(-1,0,1) for k in(-1,0,1) for Q in [r[14+i:67+i,14+k:67+k]]); o.append((u,e,j,r[38:43,38:43].max(),r[40,55]))
print('runs',len(J),'without output',miss); fmt=lambda v:'overlap %.2f identical pixels %.3f  centre depth %d ray depth %d  (speck px, darkness, amplitude, sharpness, anisotropy, da)=%s'%(v[0],v[1],v[3],v[4],v[2])
print('best:'); [print('  ',fmt(v)) for v in sorted(o,reverse=True)[:6]]
print('G\'MIC menu defaults (60,0.7,0.3):'); [print('  ',fmt(v)) for v in sorted((v for v in o if v[2][2:5]==(60,.7,.3)),reverse=True)[:3]]
print('angle, 3 px speck 2 levels dark:'); [print('  ',v[2][5],'%.2f'%v[0]) for v in sorted((v for v in o if v[2][:5]==(3,2,60,.1,.001)),key=lambda v:v[2][5])]
