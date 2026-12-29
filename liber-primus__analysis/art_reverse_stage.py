"""Is the residual-correction result closer to a contrast-boosted source than to the plain source? Source -> unsharp(r,q) -> levels
(cut w, gain k); settings chosen on the left half for each image separately, scored on the right half. argv: plate.jpg"""
import sys, os, itertools, numpy as np
import art_recipe_search as A
from scipy import ndimage as N
S=os.environ['SCRATCH']; x0=np.clip(A.x0,0,255); z=N.binary_dilation(x0>=12,iterations=4)&A.Z; l=z&(A.xx<120); r=z&~(A.xx<120); hp=lambda v:v-N.gaussian_filter(v,3)
c=lambda a,b,k:np.corrcoef(a[k],b[k])[0,1]
V={p:np.clip((x0+p[1]*(x0-N.gaussian_filter(x0,p[0]))-p[2])*p[3],0,255) for p in itertools.product((1,2,4,8),(0,1,2,4),(0,20,40,60,80,110),(1,2,4,8))}
for n,im in (('page as is',A.y),('undone A (halo recipe)',np.load(S+'/rev_A_0.1.npy')),('undone B (ink recipe)',np.load(S+'/rev_B_0.1.npy')),('undone C (smoothing only)',np.load(S+'/rev_C_0.1.npy'))):
    b=max(V,key=lambda p:c(im,V[p],l)); print(f'{n:26s} plain source {c(im,x0,r):.3f} | best contrast-boosted source {c(im,V[b],r):.3f}, fine detail {c(hp(im),hp(V[b]),r):.3f}  (radius, amount, cut, gain)={b}')
