"""Brush strokes along the body outline of image 72 (scoring from art_oak_outline.py). GIMP 2.10: stroke selection, and stroke a path
through the ridge pixels' centres, with generated round brushes (size, hardness, spacing 10 %), hard pencil included."""
import os, re, subprocess, numpy as np
src=open('art_oak_outline.py').read(); exec(src[:src.index('h,w=o.shape')])
sc=[]; out=[]
# ordered ridge path: contour of the body at its outer boundary, through pixel centres of the ring (8-connected walk)
P1=S['S1']; from skimage import measure
c=max(measure.find_contours(N.binary_dilation(B,np.ones((3,3))).astype(float)*.5+B*.5,.5+1e-6),key=len)   # just outside B, about mid-ring
ring=np.argwhere(S['S1']&~S['S0']); from scipy.spatial import cKDTree
i=cKDTree(ring).query(c)[1]; p=ring[i][np.r_[True,np.diff(i)!=0]]
pts=np.repeat(p[:,::-1]+.5,3,axis=0).ravel()
def G(n,setup,brush,k='S1'):
    f=f'{W}br{len(out)}.png'; os.path.exists(f) and os.remove(f); out.append((n,f)); sz,hd,sp,meth=brush
    sc.append(f'(let* ((i (car (gimp-file-load 1 "{W}{k}.png" "x"))) (d 0) (v 0) (b (car (gimp-brush-new "b{len(out)}")))) (gimp-image-convert-rgb i) (set! d (car (gimp-image-get-active-drawable i))) (gimp-brush-set-shape b 0) (gimp-brush-set-radius b {max(sz/2,.1)}) (gimp-brush-set-hardness b {hd}) (gimp-brush-set-spacing b {sp}) (gimp-context-set-brush b) (gimp-context-set-brush-size {sz}) (gimp-context-set-brush-hardness {hd}) (gimp-context-set-brush-spacing {sp/100}) (gimp-context-set-opacity 100) (gimp-context-set-stroke-method 1) (gimp-context-set-paint-method "{meth}") (gimp-context-set-foreground \'(0 0 0)) {setup} (set! d (car (gimp-image-flatten i))) (file-png-save 1 i d "{f}" "x" 0 6 0 0 0 0 0) (gimp-image-delete i))')
wh='(gimp-context-set-background \'(255 255 255)) (gimp-selection-none i) (gimp-drawable-edit-fill d 1)'
stsel=f'(gimp-image-select-color i 2 d \'(0 0 0)) (gimp-context-set-background \'(255 255 255)) (gimp-drawable-edit-fill d 1)  (let* ((l (car (gimp-layer-new i {o.shape[1]} {o.shape[0]} 0 "w" 100 28)))) (gimp-image-insert-layer i l 0 0) (gimp-drawable-fill l 2) (gimp-drawable-edit-stroke-selection l))'
stpath=f'{wh} (set! v (car (gimp-vectors-new i "p"))) (gimp-image-insert-vectors i v 0 0) (gimp-vectors-stroke-new-from-points v 0 {len(pts)} #({" ".join(f"{q:g}" for q in pts)}) TRUE) (gimp-drawable-edit-stroke-item d v)'
for sz in (1,1.5,2,2.5,3,4):
    for hd in (0,.5,1):
        for nm,st in (('selection',stsel),('pixel-centre path',stpath)): G(f'GIMP brush {sz} px hardness {hd}, stroke {nm}',st,(sz,hd,10,'gimp-paintbrush'))
for sz in (1,2,3): G(f'GIMP pencil {sz} px, stroke pixel-centre path',stpath,(sz,1,10,'gimp-pencil'))
P=[]
for j in range(4): open(f'{W}c{j}.scm','w').write('\n'.join(sc[j::4])+'\n(gimp-quit 0)\n'); P.append(subprocess.Popen(['timeout','60','gimp','-i','-d','-b','-'],stdin=open(f'{W}c{j}.scm'),stdout=open(f'{W}m{j}','w'),stderr=subprocess.STDOUT))
for q in P: q.wait()
miss=0
for n,f in out:
    if os.path.exists(f): add(n,rd(f))
    else: miss+=1
# Ideal round tip on the ring, full anti-aliased coverage by a disc of diameter d stroked through pixel centres
import itertools
yy,xx=np.mgrid[0:o.shape[0]*9,0:o.shape[1]*9]; mask=np.ones((o.shape[0]*9,o.shape[1]*9),bool)
from skimage.draw import line
for a,b in zip(p,np.roll(p,-1,0)):
    r,cc=line(*(a*9+4),*(b*9+4)); mask[r,cc]=False
D=N.distance_transform_edt(mask)/9
for d in (1,1.25,1.5,1.5625,1.75,2,2.5): add(f'ideal hard line {d} px wide, pixel-centre path',(D<=d/2).reshape(o.shape[0],9,o.shape[1],9).mean((1,3))*255)
for s_ in (.4,.5,.55,.6,.7): add(f'ideal soft (Gaussian) line sigma {s_}, pixel-centre path',(np.exp(-D**2/(2*s_*s_))).reshape(o.shape[0],9,o.shape[1],9).mean((1,3))*255)
print('path points',len(p),'| scored',len(R),'| GIMP runs without output',miss); R.sort(key=lambda t:t[0])
for e,r,n,q in R[:14]: print(f'{e:5.1f}  r {r:.3f}  {q}  {n}')
print('best GIMP selection:',next(x for x in R if 'stroke selection' in x[2])) if miss<len(out) else None
