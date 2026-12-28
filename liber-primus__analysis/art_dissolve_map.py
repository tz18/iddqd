"""Exact GIMP 2.8.10 Dissolve thresholds: a black layer whose opacity steps through all 256 levels. TH[y,x] = lowest darkness (0-255)
that gives a dot at pixel (y,x) from the image origin. Saved as $SCRATCH/thr/TH.npy."""
import os, subprocess, numpy as np
from PIL import Image
S=os.environ['SCRATCH']; W=S+'/thr/'; H=320; s=[]
for a in range(1,256): s.append(f'(let* ((i (car (gimp-image-new {H} {H} 0))) (w (car (gimp-layer-new i {H} {H} 0 "w" 100 0))) (l (car (gimp-file-load-layer 1 i "{W}a{a}.png")))) (gimp-image-insert-layer i w 0 -1) (gimp-drawable-fill w 2) (gimp-image-insert-layer i l 0 -1) (gimp-layer-set-mode l 1) (file-png-save 1 i (car (gimp-image-flatten i)) "{W}o{a}.png" "x" 0 1 0 0 0 0 0) (gimp-image-delete i))'); Image.fromarray(np.dstack([np.zeros((H,H,3),'uint8'),np.full((H,H),a,'uint8')])).save(f'{W}a{a}.png')
P=[]
for q in range(4):
    open(f'{W}b{q}.scm','w').write('\n'.join(s[q::4])+'\n(gimp-quit 0)\n'); P.append(subprocess.Popen(['timeout','80',S+'/g28.sh','gimp-2.8','-i','-d','-b','-'],stdin=open(f'{W}b{q}.scm'),stdout=open(f'{W}l{q}','w'),stderr=subprocess.STDOUT,env={**os.environ,'GD':f'{S}/gcfg_t{q}'}))
[p.wait() for p in P]; I=np.stack([np.asarray(Image.open(f'{W}o{a}.png').convert('L'))<128 for a in range(1,256)]); mono=(np.diff(I.astype(int),axis=0)>=0).all(); TH=np.where(I.any(0),I.argmax(0)+1,256); np.save(W+'TH.npy',TH); print('monotone',bool(mono),'| threshold range',TH.min(),TH.max(),'| share at 256 (never a dot)',(TH==256).mean())
