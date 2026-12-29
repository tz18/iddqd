"""Which mayfly of the source plate (argv[1], not committed) is the insect of images 41-43? Fits each to the top half of
native_art/dragon41L with a similarity transform + optional mirror (blurred darkness correlation), several starts."""
import numpy as np, sys, os
from PIL import Image
from scipy import ndimage as N, optimize as O
from concurrent.futures import ProcessPoolExecutor
pl=255.-np.asarray(Image.open(sys.argv[1]).convert('L')).astype(float); pl=np.clip(pl-8,0,None)
y=np.round(255-np.load('native_art/dragon41L.npy'))[:215].astype(float); T=np.minimum(y,200)
# head-ish centre (x,y) of each insect on the plate: thorax
C={'1':(151,520),'2':(136,285),'3':(278,425),'5':(381,100),'6':(292,610),'7':(374,285),'8':(158,95)}
H,Wd=T.shape; yy,xx=np.mgrid[:H,:Wd]; cx,cy=121,86
def warp(img,p,mir):
    s,sy,a,tx,ty,k=p; ca,sa=np.cos(a),np.sin(a); u=(xx-cx-tx)*(-1 if mir else 1); v=yy-cy-ty
    X=(ca*u+sa*v)/s+k*v; Y=(-sa*u+ca*v)/sy; return X,Y
def job(q):
    n,mir=q; X0,Y0=C[n]; best=(-1,None)
    for sig in (0,):
        a3=N.gaussian_filter(np.sqrt(T),3); i3=N.gaussian_filter(np.sqrt(pl),2)
        def f(p,A=a3,I=i3):
            X,Y=warp(I,p,mir); m=N.map_coordinates(I,[Y+Y0,X+X0],order=1); return -np.corrcoef(m.ravel(),A.ravel())[0,1]
        for s in (.7,.85,1.,1.2):
            r=O.minimize(f,[s,s,0,0,0,0],method='Nelder-Mead',options=dict(maxiter=500,initial_simplex=np.array([[s,s,0,0,0,0]]+[[s+d[0],s+d[1],d[2],d[3],d[4],d[5]] for d in np.diag([.15,.15,.08,6,8,.05])])))
            if -r.fun>best[0]: best=(-r.fun,r.x)
        a1=N.gaussian_filter(np.sqrt(T),1); i1=N.gaussian_filter(np.sqrt(pl),.8)
        r=O.minimize(lambda p:f(p,a1,i1),best[1],method='Nelder-Mead',options=dict(maxiter=600)); 
    return n,mir,best[0],-r.fun,r.x
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: R=sorted(ex.map(job,[(n,m) for n in C for m in (0,1)]),key=lambda q:-q[3])
    for q in R: print(f'mayfly {q[0]} mirror {q[1]}: coarse r={q[2]:.3f} fine r={q[3]:.3f} scale x {q[4][0]:.3f} y {q[4][1]:.3f} angle {np.degrees(q[4][2]):.1f} deg skew {q[4][5]:.3f}')
    n,mir,_,_,p=R[0]; X,Y=warp(pl,p,mir); m=N.map_coordinates(pl,[Y+C[n][1],X+C[n][0]],order=1)
    np.save('native_art/mayfly_fit.npy',m); np.save('native_art/mayfly_param.npy',np.array([float(n),mir,*p]))
    if os.environ.get('PNG'): Image.fromarray(np.hstack([np.clip(255-v,0,255) for v in (m,y)]).astype('uint8')).resize((Wd*8,H*4)).save(os.environ['PNG'])
