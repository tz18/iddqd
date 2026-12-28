"""Is image 74 made with GIMP's Dissolve mode? GIMP seeds Dissolve with fixed numbers, so its pattern depends on pixel position only. Real GIMP
2.8.10 renders a 2048x2048 black layer in Dissolve mode at 40 opacities (twice, to test repeatability) -> threshold map. The dots of image
74, minus their local density, are correlated with the map at every offset, in all 8 orientations. A true match gives one isolated
peak; otherwise the best of ~3e7 trials sits near z = 5.5. Controls: a simulated GIMP dissolve, and the dots with rows shuffled."""
import os, subprocess, numpy as np
from PIL import Image
from scipy import ndimage as N
S=os.environ['SCRATCH']; W=S+'/dis/'; os.makedirs(W,exist_ok=True); M=2048; OP=np.r_[.5,1,1.5,2,3,4,5,np.arange(7.5,100,2.94)][:40]
if not os.path.exists(W+'T.npy'):
    s=[]
    for i,o in enumerate(list(OP)+[50,50]):
        s.append(f'(let* ((i (car (gimp-image-new {M} {M} 0))) (w (car (gimp-layer-new i {M} {M} 0 "w" 100 0))) (l (car (gimp-layer-new i {M} {M} 1 "l" {o:.3f} 1)))) (gimp-image-insert-layer i w 0 -1) (gimp-drawable-fill w 2) (gimp-context-set-foreground \'(0 0 0)) (gimp-image-insert-layer i l 0 -1) (gimp-drawable-fill l 0) (file-png-save 1 i (car (gimp-image-flatten i)) "{W}o{i}.png" "x" 0 1 0 0 0 0 0) (gimp-image-delete i))')
    P=[]
    for q in range(3):
        open(f'{W}b{q}.scm','w').write('\n'.join(s[q::3])+'\n(gimp-quit 0)\n'); P.append(subprocess.Popen(['timeout','70',S+'/g28.sh','gimp-2.8','-i','-d','-b','-'],stdin=open(f'{W}b{q}.scm'),stdout=open(f'{W}l{q}','w'),stderr=subprocess.STDOUT,env={**os.environ,'GD':f'{S}/gcfg_t{q}'}))
    [p.wait() for p in P]; I=[np.asarray(Image.open(f'{W}o{i}.png').convert('L'))<128 for i in range(len(OP)+2)]
    print('black share at opacity:',{round(float(o),1):round(float(I[i].mean()),3) for i,o in list(enumerate(OP))[::8]},'| same pattern on repeat:',bool((I[-1]==I[-2]).all())); T=sum(q.astype('float32') for q in I[:-2]); np.save(W+'T.npy',T)
T=np.load(W+'T.npy'); T=(T-T.mean())/T.std(); d=np.load(S+'/d74.npy')[0]>0
def best(D,wt):
    A=np.zeros((M,M)); A[:D.shape[0],:D.shape[1]]=(D-wt)/np.sqrt(np.maximum(wt*(1-wt),.02)); C=np.fft.irfft2(np.conj(np.fft.rfft2(A))*np.fft.rfft2(T),s=(M,M)); C=C[:M-D.shape[0],:M-D.shape[1]]; z=(C-C.mean())/C.std(); i=np.unravel_index(z.argmax(),z.shape); f=np.sort(z.ravel())[-2]; return z.max(),tuple(map(int,i)),f
def dens(D): return np.clip(N.gaussian_filter(D.astype(float),2.5),.0005,.98)
w=dens(d)
print('control, GIMP dissolve of the same density at a hidden offset (y 700, x 333): z %.1f at %s, runner-up %.1f'%best((lambda q:q)(np.load(W+'T.npy')[700:700+d.shape[0],333:333+d.shape[1]]>40*(1-w)),w))
r=np.random.default_rng(0); print('control, page dots with shuffled rows: z %.1f at %s, runner-up %.1f'%best(d[r.permutation(len(d))],w[:]))
for fl in (0,1):
    for k in range(4):
        D=np.rot90(d[:,::-1] if fl else d,k); print(f'page dots, {"mirrored, " if fl else ""}turned {90*k:3d}: z %.1f at (y,x) %s, runner-up %.1f'%best(D,dens(D)))
