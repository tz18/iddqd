"""Is the plate file the artist's own source scan? Plate -> image 41 as (a) similarity transform, (b) free affine, then local block
displacements left over. One scan rescaled by an editor leaves none; another scan leaves smooth bends. Matching on blurred edges, so filter
detail does not matter. argv: plate [control]"""
import sys; P1=list(sys.argv); P0=sys.argv[1]; sys.argv=['x',P0,'0','0','pre']
from art_mayfly28 import *
from scipy import optimize as O
CTRL=len(P1)>2
PL=255-np.asarray(Image.open(P0).convert('L')).astype(float); print('plate',PL.shape)
if CTRL:  # control target: the plate itself, same place and scale, through the recipe (no bends)
    p=json.load(open(S+'/fin_2.json'))['LGS'][1]; gx,gy=np.meshgrid(np.arange(y.shape[1]),np.arange(y.shape[0])); base=N.map_coordinates(PL[:,::-1],[35+(gy-30)/1.0105,42+(gx-20)/1.0105],order=1); y=np.ceil(step(base,'LGS',p,LOCK[:4]+[p['T'][0]]+LOCK[5:])-2e-3); print('CONTROL: page replaced by a remake from the plate')
g=lambda a,s=1.5:N.gaussian_filter(np.sqrt(np.clip(a,0,255)),s); Y=g(np.where(y>0,y,0)); 
import inspect; src=open('art_source_plate.py').read() if os.path.exists('art_source_plate.py') else ''
gx,gy=np.meshgrid(np.arange(y.shape[1]),np.arange(y.shape[0])); W=np.s_[35:185,8:222]
# start: locate by the aligned plate raw -> plate coordinates through template match at scale 1/1.02, mirrored
best=(-1,)
from scipy.signal import fftconvolve
PB=g(PL[:,::-1])
for s in np.arange(.9,1.12,.01):
    T=N.zoom(Y[30:185,20:215],1/s,order=1); T=T-T.mean(); C=fftconvolve(PB,T[::-1,::-1],'valid'); n_=T.size; mu=N.uniform_filter(PB,T.shape); v=N.uniform_filter(PB**2,T.shape)-mu**2; h2,w2=T.shape; v=v[h2//2:h2//2+C.shape[0],w2//2:w2//2+C.shape[1]]; r=C/np.sqrt(np.maximum(v,1e-3)*n_*(T**2).sum()); i=np.unravel_index(r.argmax(),r.shape); best=max(best,(r.max(),s,int(i[0]),int(i[1])))
print('found: r %.3f scale %.2f at'%best[:2],best[2:]); s=best[1]
def warp(p): return N.map_coordinates(PB,[p[4]+p[0]*(gy-30)+p[1]*(gx-20),p[5]+p[2]*(gy-30)+p[3]*(gx-20)],order=1)
cc=lambda a,b:np.corrcoef(a.ravel(),b.ravel())[0,1]
u=np.array([.005]*4+[1,1]); p0=np.array([1/s,0,0,1/s,best[2],best[3]])
fs=lambda e:-cc(warp(p0+np.array([e[0],e[1],-e[1],e[0],e[2],e[3]])*u)[W],Y[W]); a=O.minimize(fs,np.zeros(4),method='Powell').x; ps=p0+np.array([a[0],a[1],-a[1],a[0],a[2],a[3]])*u
fa=lambda e:-cc(warp(ps+e*u)[W],Y[W]); b=O.minimize(fa,np.zeros(6),method='Powell').x; pa=ps+b*u
for n_,p in (('similarity',ps),('affine',pa)):
    V=warp(p); print(f'{n_}: r {cc(V[W],Y[W]):.4f}, page px per plate px: down {1/p[0]:.4f} across {1/p[3]:.4f}, rotation {np.degrees(p[1]/p[0]):+.2f}, {np.degrees(-p[2]/p[3]):+.2f} deg'); 
    for r in range(35,185,30):
        row=[]
        for q in range(10,215,35):
            A_=Y[r:r+30,q:q+35]
            if A_.std()<1.2: row.append('     -     '); continue
            f=lambda d:-cc(N.shift(V,d,order=1)[r:r+30,q:q+35],A_); d=O.minimize(f,[0,0],method='Powell',bounds=[(-6,6)]*2).x; row.append('%+5.2f,%+5.2f'%tuple(d))
        print('   left-over shift (down,across) row',r,' '.join(row))
