"""Undo the filtering of the mayfly and score against the real source. argv: plate.jpg job. Jobs: recipes A/B/C (residual correction,
source never used), 'learn' (ridge regression from 15x15 page patches to source pixels, trained on one half, tested on the
other, both ways), 'star' (does the isolated star of image 41 collapse?). Scores on insect + 4 px, r_all: darkness; r_detail:
after removing a 3 px Gaussian (fine texture). Stopping point is chosen by the forward misfit, not by the source."""
import sys, os, numpy as np
import art_recipe_search as A
from scipy import ndimage as N
from PIL import Image
S=os.environ['SCRATCH']; job=sys.argv[2]; y=A.y; x0=A.x0; zone=N.binary_dilation(x0>=12,iterations=4)&A.Z; left=A.xx<120
hp=lambda v:v-N.gaussian_filter(v,3)
def sc(x,k=zone): return ' '.join(f'{np.corrcoef(f(x)[k],f(x0)[k])[0,1]:.3f}' for f in (lambda v:v,hp))
def us(x,r,q): return x+q*(x-N.gaussian_filter(x,r))
REC={'A halo recipe':lambda x:A.sm(np.clip(us(x,1,8),0,255),[53.36,.5,.3,2.32,2,.8,30]),
     'B ink recipe':lambda x:np.clip((A.sm(np.clip(us(x,3.91,2.02),0,255),[258,.566,.269,1.236,6.564,.8,30])-18.96)*1.32,0,255),
     'C smoothing only':lambda x:A.sm(x,[60,.7,.3,.6,1.1,.8,30])}
def undo(F,y,step,n):
    x=np.clip(y,0,255).astype(float); b=(np.abs(F(x)-y).mean(),0,x.copy()); e0=b[0]
    for i in range(1,n+1):
        x=np.clip(x+step*(y-F(x)),0,255); e=np.abs(F(x)-y).mean()
        if e<b[0]: b=(e,i,x.copy())
    return e0,b
if job in 'ABC':
    if job=='A': print(f'page art as is: r_all, r_detail = {sc(y)}'); [print(f'  control, page art blurred {g}: {sc(N.gaussian_filter(y,g))}') for g in (.7,1,1.5,2,3)]
    n,F=[(k,v) for k,v in REC.items() if k[0]==job][0]
    for st in (.1,.3,.7):
        e0,(e,i,x)=undo(F,y,st,60); print(f'{n}, step {st}: forward misfit {e0:.2f} -> {e:.2f} at iteration {i}; r_all, r_detail = {sc(x)}'); np.save(f'{S}/rev_{job}_{st}.npy',x)
elif job=='star':
    c=np.round(255-np.load('native_art/dragon41L.npy'))[222:326,0:78].copy(); c[:,66:]=0; c[:26,52:]=0; F=lambda x:A.sm(x,[60,.1,.001,.6,1.1,.8,30])
    for st in (.3,.7,1.):
        e0,(e,i,x)=undo(F,c,st,60); k=np.sort(x.ravel())[::-1]; print(f'star, step {st}: misfit {e0:.3f} -> {e:.3f} (iter {i}); pixels >=0.5: {(c>=.5).sum()} -> {(x>=.5).sum()}; share of darkness in the darkest 25 pixels {np.sort(c.ravel())[::-1][:25].sum()/c.sum():.2f} -> {k[:25].sum()/k.sum():.2f}; peak {x.max():.1f} at {np.unravel_index(x.argmax(),x.shape)}')
else:
    P=7; pad=np.pad(y,P,mode='constant'); sq=np.sqrt(pad)
    V=lambda a:np.lib.stride_tricks.sliding_window_view(a,(2*P+1,)*2).reshape(-1,(2*P+1)**2)
    def feats(pd): m=[np.clip(pd,0,1)*10,np.sqrt(pd),pd/10]; return np.hstack([V(q) for q in m]+[np.ones((y.size,1))])
    X=feats(pad); o=np.zeros(y.size); z=zone.ravel(); lf=left.ravel()
    for tr,te in ((lf,~lf),(~lf,lf)):
        k=tr&(N.binary_dilation(zone,iterations=6)&A.Z).ravel(); M=X[k]; W=np.linalg.solve(M.T@M+3e4*np.eye(M.shape[1]),M.T@x0.ravel()[k]); o[te]=X[te]@W
        # control: same regression on shuffled-position page (page turned upside down)
    o=np.clip(o,0,255).reshape(y.shape); print('learned inverse, each half predicted from the other: r_all, r_detail =',sc(o)); np.save(S+'/rev_learn.npy',o)
    ch=np.zeros(y.size); Xb=feats(np.pad(N.gaussian_filter(y,8),P))
    for tr,te in ((lf,~lf),(~lf,lf)):
        k=tr&(N.binary_dilation(zone,iterations=6)&A.Z).ravel(); M=Xb[k]; ch[te]=Xb[te]@np.linalg.solve(M.T@M+3e4*np.eye(M.shape[1]),M.T@x0.ravel()[k])
    print('  control, same regression given only an 8 px blur of the page:',sc(ch.reshape(y.shape)))
    # wing only: is lost texture recovered?
    w=zone&(np.abs(A.xx-120)>18)&(A.yy>62)&(A.yy<125); print('  wings only: page',sc(y,w),'| learned',sc(o,w))
