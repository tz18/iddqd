"""Where do the star centres of images 41-43 fall on the source plate? Uses the fit of art_mayfly_register.py (mayfly 5,
mirrored). The page art is one half plus its 180-degree copy, so only the upper-half stars are mapped. Null: random points of
the same tail region (plate y 215-262, |x| within the art) - how often are they on erased insects (darkness > 10)?"""
import numpy as np, sys
from PIL import Image
from scipy import ndimage as N
g=255-np.asarray(Image.open(sys.argv[1]).convert('L')).astype(float); _,mir,s,sy,a,tx,ty,k=np.load('native_art/mayfly_param.npy')
P=lambda x,y:(381-(x-121-tx)/s,100+(y-86-ty)/sy)
ink=g>10; D=N.distance_transform_edt(~ink)
for nm,(x,y) in {'isolated star':(203,232.7),'star touching the halo':(80,250.3)}.items():
    X,Y=P(x,y); q=g[int(Y)-2:int(Y)+4,int(X)-2:int(X)+4]; print(f'{nm}: plate ({X:.1f},{Y:.1f}); darkest within 2-3 px {q.max():.0f}, mean {q.mean():.0f}, distance to ink {D[int(round(Y)),int(round(X))]:.1f} px')
r=np.random.default_rng(0); x=r.uniform(5,235,20000); y=r.uniform(215,252,20000); X,Y=P(x,y); m=np.abs(X-381)>14; d=D[np.round(Y[m]).astype(int),np.round(X[m]).astype(int)]
print(f'random points beside the tails: {(d==0).mean():.2f} on ink, {(d<=2).mean():.2f} within 2 px')
