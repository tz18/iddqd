"""Angular step from the ray fans at the leg tips. Recipe fixed (sharpen r=1 x8, G'MIC smooth 53,0.5,0.3,2.3,2.0); only da varies.
(a) page: share of ray darkness locked to multiples of each spacing; (b) correlation of the page's fan (angle profile, 9-19 px
from the tip) with the recipe's, no refitting; (c) the same recipe without the sharpening, and without the smoothing."""
import sys, os
import art_recipe_search as A
import numpy as np
from scipy import ndimage as N
from PIL import Image
x=np.where(A.x0<6,0,A.x0); y=A.y; TH=np.arange(0,360,2.)
# tip positions (x,y): page, source
T={'right foreleg':((183,26),(184,26)),'left foreleg':((59,32),(55,25)),'right hind leg':((137,154),(140,156)),'left hind leg':((103,153),(102,155))}
R=np.arange(8,20)
def fan(m,cx,cy):
    """rays only: ink and its 4 px surround masked, then angular high-pass, averaged over radius"""
    ink=N.binary_dilation(m>=25,iterations=4).astype(float); q=[]; w=[]
    for r in R:
        c=[cy-r*np.sin(np.radians(TH)),cx+r*np.cos(np.radians(TH))]; q.append(N.map_coordinates(np.minimum(m,6),c,order=1)); w.append(N.map_coordinates(ink,c,order=0,cval=1)<.5)
    q=np.array(q); w=np.array(w,float); n=w.sum(0); ok=n>=6; p=np.where(ok,(q*w).sum(0)/np.maximum(n,1),0); g=lambda v:N.gaussian_filter1d(v,8,mode='wrap')
    return np.where(ok,p-g(p*ok)/np.maximum(g(ok*1.),1e-3),0),ok
def rec(da,sharp=True): return np.ceil(A.sm(A.us(x,1,8) if sharp else x,[53.36,.5,.3,2.32,2.0,.8,da])-2e-3)
steps=(15,20,22.5,25,30,36,40,45,60,90); pg={n:fan(y,*v[0]) for n,v in T.items()}
print('(a) page rays, locking to multiples of each spacing (1 = perfect):',{s:round(float(np.mean([np.sum(p*np.cos(2*np.pi*TH/s))/np.sum(np.abs(p)) for p,_ in pg.values()])),2) for s in steps})
ref=rec(30)
def sc(m):
    o=[]
    for n,v in T.items():
        b=-1
        for i in range(-3,4):
            for j in range(-3,4):
                f,ok=fan(m,v[1][0]+i,v[1][1]+j); k=ok&pg[n][1]
                if k.sum()>40 and f[k].std()>0: b=max(b,float(np.corrcoef(f[k],pg[n][0][k])[0,1]))
        o.append(b)
    return o
print('(b) ray pattern, page against recipe (best of +-3 px shifts, same freedom for every step):',list(T))
for d in steps: v=sc(rec(d)); print(f'    da={d:5}: mean {np.mean(v):.2f}  '+' '.join(f'{q:.2f}' for q in v))
print('(c) smoothing without sharpening: %.2f'%np.mean(sc(rec(30,False))),'| sharpening alone marks',int(((A.us(x,1,8)>=1)&(N.distance_transform_edt(x<12)>5)).sum()),'pixels beyond 5 px from the ink, recipe',int(((ref>=1)&(N.distance_transform_edt(x<12)>5)).sum()))
t=np.clip(255-15*np.hstack([y,np.zeros((len(y),4))+9,ref]),0,255).astype('uint8'); Image.fromarray(t).resize((t.shape[1]*3,t.shape[0]*3),0).save('results/art_halo_match.png')
