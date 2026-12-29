"""Image 74 against GIMP 2.8's Dissolve pattern at the one offset found by the blocks (page row = map row + 1, column = map column - 2).
(1) whole-picture z there against every other offset. (2) prediction: dots computed from the art of image 41 (registered, darkness = opacity) and
GIMP's threshold map, compared with the page; control = same art, map moved by a few pixels. (3) does GIMP 2.10 share the pattern?"""
import os, subprocess, numpy as np
from PIL import Image
S=os.environ['SCRATCH']; W=S+'/dis/'; T=np.load(W+'T.npy'); M=len(T); t=(T-T.mean())/T.std(); E_=np.load(S+'/d74exact.npy')[1:]
from scipy import ndimage as N
w=np.clip(N.gaussian_filter(E_.astype(float),2.5),.0005,.98); A=np.zeros((M,M)); Q=(E_-w)/np.sqrt(np.maximum(w*(1-w),.02)); A[:E_.shape[0],:E_.shape[1]]=Q
C=np.fft.irfft2(np.conj(np.fft.rfft2(A))*np.fft.rfft2(t),s=(M,M))[:M-E_.shape[0],:M-E_.shape[1]]; o=np.unravel_index(C.argmax(),C.shape); q=C.copy(); q[o]=0; print('(1) whole picture: best offset (row,col)',tuple(map(int,o)),'z %.1f, runner-up %.1f, of %d offsets'%((C.max()-C.mean())/C.std(),(q.max()-C.mean())/C.std(),C.size))
B=N.uniform_filter(E_.astype(float),1); y0,x0=o; H=T[y0:y0+E_.shape[0],x0:x0+E_.shape[1]]
# threshold from rendered opacities: pixel black at opacity OP[i] and above
OP=np.r_[.5,1,1.5,2,3,4,5,np.arange(7.5,100,2.94)][:40]; th=lambda Z:np.r_[OP,100.5][(len(OP)-Z).astype(int)]/100
d,m,X=np.load(S+'/d74.npy'); m=m[1:]; d=d[1:]>0; n0=min(d.shape[0],E_.shape[0]); n1=min(d.shape[1],E_.shape[1]); d,m=d[:n0,:n1],m[:n0,:n1]; E2=E_[:n0,:n1]; assert (d==E2).mean()>.999
R=np.zeros_like(d); ys,xs=np.nonzero(m>0); R[:ys.max()-2]=True
def pred(dy,dx,k=1.):
    P=m/255*k>=th(T[y0+dy:y0+dy+n0,x0+dx:x0+dx+n1]); u=(P&d&R).sum(); return u/(P&R).sum(),u/(d&R).sum()
for k in (.8,.9,1,1.1,1.25): print('(2) opacity x%.2f: predicted dots that are on the page %.3f, page dots predicted %.3f'%((k,)+pred(0,0,k)))
print('    control, map moved:',[tuple(np.round(pred(a,b),3).tolist()) for a,b in ((0,1),(1,0),(3,5),(20,40))],'| dots compared',int((d&R).sum()))
s=f'(let* ((i (car (gimp-image-new 512 512 0))) (w (car (gimp-layer-new i 512 512 0 "w" 100 0))) (l (car (gimp-layer-new i 512 512 1 "l" 30 1)))) (gimp-image-insert-layer i w 0 -1) (gimp-drawable-fill w 2) (gimp-context-set-foreground \'(0 0 0)) (gimp-image-insert-layer i l 0 -1) (gimp-drawable-fill l 0) (file-png-save 1 i (car (gimp-image-flatten i)) "{W}VV.png" "x" 0 1 0 0 0 0 0))(gimp-quit 0)'
I={}
for n,c in (('2.8',[S+'/g28.sh','gimp-2.8']),('2.10',['gimp'])): subprocess.run(c+['-i','-d','-b',s.replace('VV',n)],capture_output=True,timeout=50); I[n]=np.asarray(Image.open(f'{W}{n}.png').convert('L'))<128
print('(3) GIMP 2.10 against 2.8 at 30 %% opacity: share of identical pixels %.3f (chance 0.58), correlation %.3f'%((I['2.8']==I['2.10']).mean(),np.corrcoef(I['2.8'].ravel(),I['2.10'].ravel())[0,1]))
n=min(E_.shape[0],270); g=m/255>=th(H[:n0,:n1]); im=np.hstack([np.where(d,0,255),np.full((n0,4),128),np.where(g,0,255)])[:165].astype('uint8'); Image.fromarray(im).resize((im.shape[1]*3,im.shape[0]*3),0).save('results/art_dissolve.png')
