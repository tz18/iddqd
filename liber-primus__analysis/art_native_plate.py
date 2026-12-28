"""Untouched plate pixels (mirrored, no resampling) at whole-pixel offsets through the recipe, against scales 0.98-1.03 of the same crop.
If the artist used the file as it is, scale 1.000 at a whole-pixel offset must win. argv: plate shard shards"""
import sys; P0,sh,ns=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); sys.argv=['x',P0,'0','0','pre']
from art_mayfly28 import *
PL=(255-np.asarray(Image.open(P0).convert('L')).astype(float))[:,::-1]; H,W_=y.shape; gy,gx=np.mgrid[:H,:W_].astype(float)
z=np.load(S+'/ex.npz'); B=z['B']; full=np.zeros(y.shape,bool); r,c_=np.nonzero(B); r=r+12; c_=c_-15; g=(r<H)&(c_>=0)&(c_<W_); full[r[g],c_[g]]=True
# masks that do not use the old bent alignment: from the page only
K=N.binary_dilation(y>12,iterations=4)&~full; K[:20]=0; K[190:]=0; ps=[json.load(open(f'{S}/r74_{i}.json')) for i in (1,2,3)]
def go(x,p): return np.ceil(step(x,'LGS',p,LOCK[:4]+[p['T'][0]]+LOCK[5:])-2e-3)
def score(m): return .5*(c(np.sqrt(m),np.sqrt(y),K)+c(hp(np.sqrt(m)),hp(np.sqrt(y)),K))
def crop(s,a,b): return N.map_coordinates(PL,[(gy-107)/s+a,(gx-120)/s+b],order=1,cval=0)
# coarse centre: scale 1, whole pixels, cheap match on blurred art; then fine
t=N.gaussian_filter(np.sqrt(y),1); PB=N.gaussian_filter(np.sqrt(PL),1); L=[]
for a in range(100,125):
    for b in range(128,155): L.append((c(N.map_coordinates(PB,[gy-107+a,gx-120+b],order=0),t,K),a,b))
L.sort(reverse=True); 
if sh==0: print('best whole-pixel positions (r, row, col):',[(round(q[0],4),q[1],q[2]) for q in L[:3]]); print('old bent alignment through recipe: %.4f'%max(score(go(x0,p)) for p in ps))
a0,b0=L[0][1:]
J=[(s,) for s in np.r_[.98,.985,.99,.9925,.995,.9975,1.,1.0025,1.005,1.0075,1.01,1.015,1.02,1.03]][sh::ns]
for (s,) in J:
    best=(-1,)
    for da in np.arange(-1,1.01,.5):
        for db in np.arange(-1,1.01,.5): q=score(go(crop(s,a0+da,b0+db),ps[1])); best=max(best,(q,da,db))
    q=max(score(go(crop(s,a0+best[1],b0+best[2]),p)) for p in ps); print(f'scale {s:.4f}: {q:.4f} at offset ({best[1]:+.1f},{best[2]:+.1f})',flush=True)
