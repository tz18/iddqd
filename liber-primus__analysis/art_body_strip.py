"""The strip inside the body that is lighter in image 74 than in image 41. Darkness in 74 is estimated from the dots (max likelihood per
column over 10-row windows, thresholds known) and set beside image 41, the plate (aligned) and the remake. argv: plate"""
import sys; P0=sys.argv[1]; sys.argv=['x',P0,'0','0','pre']
from art_mayfly28 import *
z=np.load(S+'/ex.npz'); m,E,t,B=z['m'],z['E'],z['t'],z['B']; h,w=E.shape; C=slice(128,144)
def put(a):
    o=np.zeros((h,w)); r,c_=np.mgrid[:h,:w]; r=r+12; c_=c_-15; g=(r<a.shape[0])&(c_>=0)&(c_<a.shape[1]); o[g]=a[r[g],c_[g]]; return o
X=put(raw); R=put(np.load(S+'/fin_2.npy')); L=np.arange(0,256)
def ml(e,th):  # darkness value with fewest contradictions; midpoint of the best range
    k=[((L_>=th)!=e).sum() for L_ in L]; b=np.nonzero(np.array(k)==min(k))[0]; return int(b.mean())
def show(n,f): print(n); [print('   rows %3d-%3d'%(r,r+9),' '.join('%4d'%f(r,c_) for c_ in range(128,144))) for r in range(68,158,10)]
show('darkness in image 74, from the dots',lambda r,c_:ml(E[r:r+10,c_],t[r:r+10,c_])); show('image 41',lambda r,c_:np.median(m[r:r+10,c_])); show('plate (aligned)',lambda r,c_:np.median(X[r:r+10,c_])); show('remake',lambda r,c_:np.median(R[r:r+10,c_]))
k=(m>=235)&(np.arange(h)[:,None]>66)&(np.arange(h)[:,None]<158); f=E[k]; th=t[k]; x=X[k]
print('inside the black body: n',k.sum()); 
for lo,hi in ((0,150),(150,200),(200,230),(230,245),(245,256)):
    q=(x>=lo)&(x<hi)&(th>150); print(f'   plate darkness {lo}-{hi}: pixels {q.sum()}, share with a dot (thresholds > 150) {f[q].mean() if q.any() else float("nan"):.2f}')
full=255-np.round(np.load('native_art/dragon41L.npy')); 
# centre of the half turn in 41, and whether the copy reaches the body
b=(1e9,)
for sr in range(440,560):
    for sc_ in range(150,300):
        r,c_=np.mgrid[60:190:2,20:210:2]; rr,cc=sr-r,sc_-c_; g=(rr>=0)&(rr<full.shape[0])&(cc>=0)&(cc<full.shape[1]); 
        if g.mean()>.7: b=min(b,(np.abs(full[r[g],c_[g]]-full[rr[g],cc[g]]).mean(),sr,sc_))
print('half turn of image 41: row+row = %d, col+col = %d, mean difference %.3f levels'%(b[1],b[2],b[0])); last=np.nonzero(E.sum(1))[0].max()+12; print('insect ends at native row',last,'so the copy ends at row',b[1]-last,'; the strip covers native rows 80-170')
