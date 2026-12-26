"""Recovers the native pixel grid of the raster artwork embedded in the pages. Ghostscript enlarged it by nearest
neighbour (no interpolation), so page-pixel steps occur only at native cell boundaries round(o + k*s). For each art box:
fit scale s and offset o by maximising the share of gradient energy that falls on predicted boundaries, then average the
interior of each cell -> native image, saved as .npy/.png for the later scripts (native_art/)."""
import numpy as np, os
from PIL import Image
D='../liber-primus__images--full/'; OUT='native_art/'
BOX={ # name: image, x0,y0,x1,y1 (page pixels), approximate scale
 'dragon41L':(41,0,1130,590,2420,2.597),'dragon41R':(41,1790,1130,2400,2420,2.597),'dragon42L':(42,0,1130,590,2420,2.597),
 'dragon43L':(43,0,1130,590,2420,2.597),'tree25':(25,30,600,590,3010,2.222),
 'crossL17':(17,40,1650,590,2980,2.225),'crossR17':(17,1830,620,2380,1930,2.225),
 'crossL19':(19,40,1650,590,2980,2.225),'crossR19':(19,1830,620,2380,1930,2.225),'cicada19':(19,870,2620,1570,2900,2.0)}
def load(i): return np.asarray(Image.open(D+f'{i:02d}.jpg').convert('L')).astype(float)
def fit(a,ax,s0):
    d=np.minimum(np.abs(np.diff(a,axis=ax)),40).sum(axis=1-ax); d=d/d.sum(); n=len(d); best=(-1,)
    for ds,no in ((np.arange(-.03,.03,.0002),40),):
        for s in s0+ds:
            for o in np.arange(no)/no*s:
                b=np.floor(o+np.arange(0,int(n/s)+2)*s+.5).astype(int)-1; b=b[(b>=0)&(b<n)]
                e=d[b].sum(); 
                if e>best[0]: best=(e,s,o,len(b)/n)
    return best
def native(a,sx,ox,sy,oy):
    def cells(n,s,o):
        b=np.floor(o+np.arange(-1,int(n/s)+2)*s+.5).astype(int); b=np.clip(b,0,n); return [(p,q) for p,q in zip(b[:-1],b[1:]) if q-p>=int(s)]
    X=cells(a.shape[1],sx,ox); Y=cells(a.shape[0],sy,oy)
    c=np.array([[a[y0:y1,x0:x1].mean() for x0,x1 in X] for y0,y1 in Y]); return c
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    print('energy = share of gradient on predicted cell boundaries; chance = share of positions that are boundaries')
    for n,(i,x0,y0,x1,y1,s) in BOX.items():
        a=load(i)[y0:y1,x0:x1]; fx=fit(a,1,s); fy=fit(a,0,s); c=native(a,fx[1],fx[2],fy[1],fy[2])
        np.save(OUT+n+'.npy',c.astype('float32')); Image.fromarray(np.clip(c+.5,0,255).astype('uint8')).save(OUT+n+'.png')
        print(f'{n:10s} x: s={fx[1]:.4f} ({400/fx[1]:.1f} dpi) energy {fx[0]:.2f} chance {fx[3]:.2f} | y: s={fy[1]:.4f} ({400/fy[1]:.1f} dpi) energy {fy[0]:.2f} chance {fy[3]:.2f} | native {c.shape[1]}x{c.shape[0]}')
