"""Image 74 predicted from images 41, 42, 43 with nothing fitted but one whole-pixel shift: a dot where darkness >= GIMP's threshold.
Dot cell (r,c) of 74 = native pixel (r+12, c-15) of 41. Scores both ways, by region, and shows where the remaining misses are."""
import os, numpy as np
from PIL import Image
from scipy import ndimage as N
S=os.environ['SCRATCH']; E=np.load(S+'/d74exact.npy')[1:]; h,w=E.shape; t=np.load(S+'/thr/TH.npy')[:h,2:2+w]
def art(n): return 255-np.round(np.load(f'native_art/dragon{n}L.npy')).astype(int)
def put(a,dy,dx):
    o=np.full((h,w),-1); r,c=np.mgrid[:h,:w]; r=r+dy; c=c+dx; g=(r>=0)&(c>=0)&(r<a.shape[0])&(c<a.shape[1]); o[g]=a[r[g],c[g]]; return o
def rep(name,P,k): a=(P&E&k).sum(); print(f'  {name:34s} page dots predicted {a/(E&k).sum():.4f} ({(E&~P&k).sum()} missed of {(E&k).sum()}), predicted dots on page {a/(P&k).sum():.4f} ({(P&~E&k).sum()} extra), pixels right {(P==E)[k].mean():.5f} of {k.sum()}')
for n in (41,42,43):
    a=art(n); b=min(((lambda m:((m>=t)!=E)[(m>=0)&(np.arange(h)[:,None]<170)].mean())(put(a,i,j)),i,j) for i in range(6,19) for j in range(-22,-8)); print('image',n,'native',a.shape,'best shift',b[1:],'pixels wrong %.5f'%b[0])
m=put(art(41),12,-15); P=m>=t; ok=m>=0; rows=np.arange(h)[:,None]*np.ones(w,int)
print('image 41, by region:'); rep('all shared rows',P,ok); T=rows<190; rep('rows above 190 (before the copy)',P,ok&T); B=N.binary_opening(m>=200,np.ones((5,5))); B=N.binary_dilation(B,iterations=2); rep('  of which body block',P,ok&T&B); rep('  of which everything else',P,ok&T&~B)
F=P&~E&ok&T; M=E&~P&ok&T; print('extra by row (20s):',[int(F[i:i+20].sum()) for i in range(0,190,20)],'missed:',[int(M[i:i+20].sum()) for i in range(0,190,20)]); c=np.nonzero(F)[1]; print('extra by column:',dict(zip(*[x.tolist() for x in np.unique(c//4*4,return_counts=True)])))
print('extra outside body: (41 darkness, threshold)',[(int(m[i]),int(t[i])) for i in map(tuple,np.argwhere(F&~B))][:25]); print('missed: (41 darkness, threshold)',[(int(m[i]),int(t[i])) for i in map(tuple,np.argwhere(M))][:25])
np.savez(S+'/ex.npz',m=m,E=E,t=t,B=B)
v=np.full((h,w,3),255,'uint8'); g=np.clip(255-m,0,255); v[ok]=(g[ok]//2+127)[:,None]; v[E&P]=(0,0,0); v[F]=(230,0,0); v[M]=(0,60,255); Image.fromarray(v[:250]).resize((w*4,1000),0).save(S+'/ex.png')
