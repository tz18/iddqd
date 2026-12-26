"""Tuned learned inverse. Page patch -> source pixel, trained on one half of the mayfly, tested on the other (both ways). Patch
size, ridge strength and target scale are chosen inside the training half only (20-row blocks). Baseline: best tone curve (same
split), i.e. what brightness/contrast alone can do. Block bootstrap (12 px blocks) gives the interval of the gain."""
import sys, os, numpy as np
import art_recipe_search as A
from scipy import ndimage as N
from PIL import Image
S=os.environ['SCRATCH']; y,x0=A.y,np.clip(A.x0,0,255); shp=y.shape; zone=N.binary_dilation(x0>=12,iterations=4)&A.Z; z=zone.ravel(); lf=(A.xx<120).ravel(); wide=(N.binary_dilation(zone,iterations=6)&A.Z).ravel(); blk=(A.yy//20%2==0).ravel()
wing=(zone&(np.abs(A.xx-120)>18)&(A.yy>62)&(A.yy<125)).ravel(); hp=lambda v:(v.reshape(shp)-N.gaussian_filter(v.reshape(shp),3)).ravel(); t=x0.ravel()
def X(P):
    if P==0: b=np.sqrt(y).ravel(); return np.vander(b/16,7)
    p=np.pad(y,P); V=lambda a:np.lib.stride_tricks.sliding_window_view(a,(2*P+1,)*2).reshape(-1,(2*P+1)**2)
    return np.hstack([V(np.clip(p,0,1)),V(np.sqrt(p)/4),V(p/64),np.ones((y.size,1))])
F={P:X(P) for P in (0,1,2,4,7)}
def fit(P,lam,g,k): M=F[P][k]; return np.linalg.solve(M.T@M+lam*np.eye(M.shape[1]),M.T@(t[k]**g))
def pred(P,W,g): return np.clip(F[P]@W,0,None)**(1/g)
c=lambda a,k:np.corrcoef(a[k],t[k])[0,1]
def go(Ps):
    o=np.zeros(y.size); ch=[]
    for tr in (lf,~lf):
        b=max(((np.mean([c(pred(P,fit(P,l,g,tr&wide&q),g),tr&z&~q) for q in (blk,~blk)]),P,l,g) for P in Ps for l in ((1e-3,) if P==0 else (10,100,1000,1e4)) for g in (.5,1)))
        o[~tr]=pred(b[1],fit(b[1],b[2],b[3],tr&wide),b[3])[~tr]; ch.append(b[1:])
    return o,ch
tone,_=go((0,)); L,ch=go((1,2,4,7)); print('chosen (patch radius, ridge, power):',ch)
ht=hp(t)
for n,v in (('page as is',y.ravel()),('tone curve only',tone),('learned inverse',L)):
    print(f'{n:16s} insect {c(v,z):.3f}  wings {c(v,wing):.3f}  fine detail {np.corrcoef(hp(v)[z],ht[z])[0,1]:.3f}  wing detail {np.corrcoef(hp(v)[wing],ht[wing])[0,1]:.3f}  mean error {np.abs(v-t)[z].mean():.1f} levels')
r=np.random.default_rng(0); B=(A.yy//12*100+A.xx//12).ravel()
for nm,k in (('insect',z),('wings',wing)):
    ids=[np.where(k&(B==b))[0] for b in np.unique(B[k])]; d=[]
    for _ in range(600): q=np.concatenate([ids[i] for i in r.integers(len(ids),size=len(ids))]); d.append(c(L,q)-c(tone,q))
    print(f'gain of learned over tone curve, {nm}: {c(L,k)-c(tone,k):+.3f} (95% {np.percentile(d,2.5):+.3f} to {np.percentile(d,97.5):+.3f})')
P=[y,np.load(S+'/rev_A_0.1.npy') if os.path.exists(S+'/rev_A_0.1.npy') else y,L.reshape(shp),x0]; q=[np.clip(255-v,0,255)[22:188] for v in P]
im=np.vstack([np.hstack(q[:2]),np.hstack(q[2:])]).astype('uint8'); Image.fromarray(im).resize((im.shape[1]*3,im.shape[0]*3),0).save('results/art_reverse.png')
