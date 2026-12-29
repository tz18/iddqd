"""Signposts (images 17-19, both margins, and 39): same source pixels? Native grid of 39 is fitted, then every copy is registered to 17-left (8 orientations,
free scale/rotation) and compared; agreement on clearly black/white pixels; midtone share; isolated dots listed."""
import os, numpy as np, art_native_grid as G
from PIL import Image
from scipy import ndimage as N, optimize as O
S=os.environ['SCRATCH']; g=lambda n:255-np.load(f'native_art/{n}.npy').astype(float); A=g('crossL17')
a=G.load(39)[1980:2700,560:1900]; best=None
for s in (1.67,1.8,2.0,2.083,2.222,2.4,2.6,2.78,3.0,3.33,3.7,4.17):
    fx,fy=G.fit(a,1,s),G.fit(a,0,s); q=(fx[0]-fx[3])/(1-fx[3])+(fy[0]-fy[3])/(1-fy[3]); best=max(best or (-9,),(q,fx[1:3],fy[1:3],fx[0],fx[3],fy[0],fy[3]),key=lambda v:v[0])
print('39 native grid: x %.4f (%.0f dpi) energy %.2f chance %.2f | y %.4f energy %.2f chance %.2f'%(best[1][0],400/best[1][0],best[3],best[4],best[2][0],best[5],best[6])); C39=255-G.native(a,best[1][0],best[1][1],best[2][0],best[2][1]); np.save('native_art/cross39.npy',255-C39)
c=lambda a,b:float(np.corrcoef(a.ravel(),b.ravel())[0,1])
def reg(T,B):  # B sampled into T's frame
    gy,gx=np.mgrid[:T.shape[0],:T.shape[1]].astype(float); r=None; st=6; Ts=N.gaussian_filter(T,4)[::st,::st]
    def W(im,p,order=1,s_=1): y,x=gy[::s_,::s_]-T.shape[0]/2,gx[::s_,::s_]-T.shape[1]/2; k,t=p[0],p[1]; return N.map_coordinates(im,[im.shape[0]/2+p[2]+k*(np.cos(t)*y-np.sin(t)*x),im.shape[1]/2+p[3]+k*(np.sin(t)*y+np.cos(t)*x)],order=order)
    for fl in (0,1):
        for rot in range(4):
            im=np.rot90(B[:,::-1] if fl else B,rot); b_=N.gaussian_filter(im,4)
            k0=max(im.shape)/T.shape[0]
            for k in k0*np.array([.75,.85,.95,1.05]):
                for t in (-.06,0,.06):
                    for dy in range(-60,61,20):
                        for dx in range(-40,41,20):
                            v=c(W(b_,(k,t,dy*k,dx*k),1,st),Ts); r=max(r or (-9,),(v,fl,rot,(k,t,dy*k,dx*k)),key=lambda q:q[0])
    im=np.rot90(B[:,::-1] if r[1] else B,r[2]); p=np.array(r[3])
    for bl in (3,1.2,.5):
        u=np.array([.01,.01,2,2])*bl/3; bb=N.gaussian_filter(im,bl); tt=N.gaussian_filter(T,bl); z=O.minimize(lambda e:-c(W(bb,p+e*u,1,2),tt[::2,::2]),np.zeros(4),method='Powell',options=dict(maxfev=250)); p=p+z.x*u
    return W(im,p),r[1],r[2],p
print('midtone share (16-239 of non-white): 17 %.2f, 39 %.2f'%tuple(((q>16)&(q<239)).sum()/(q>16).sum() for q in (A,C39)))
R={}
for n,B in [(n,g(n)) for n in('crossR17','crossL19','crossR19')]+[('cross39',C39)]:
    m,fl,rot,p=reg(A,B); R[n]=m; k=((A<30)|(A>225))&((m<30)|(m>225)); print(f'{n:9s} onto 17-left: {"mirrored " if fl else ""}turn {90*rot}, scale {1/p[0]:.4f}, extra rotation {np.degrees(p[1]):+.2f} deg, r {c(m,A):.3f}, clear pixels that agree {((m>128)==(A>128))[k].mean():.3f}',flush=True)
lab,n=N.label(A>60); sz=N.sum(A>60,lab,range(1,n+1)); dots=[(i+1,int(sz[i])) for i in range(n) if 8<=sz[i]<=90]
print('isolated small marks on 17-left (row,col,size): darkness there in 39'); 
for i,s_ in dots: y,x=map(int,N.center_of_mass(lab==i)); print('  ',(y,x,s_),'17: %.0f 39: %.0f'%(A[max(y-1,0):y+2,max(x-1,0):x+2].mean(),R['cross39'][max(y-1,0):y+2,max(x-1,0):x+2].mean()))
o=np.dstack([255-A,255-R['cross39'],255-R['cross39']]).clip(0,255); f=np.dstack([np.clip(255-R['cross39']*1.,0,255)]*3); e=np.dstack([255-A]*3); im=np.hstack([e,f,o]).clip(0,255).astype('uint8'); Image.fromarray(im).resize((im.shape[1]*2,im.shape[0]*2),0).save(S+'/post.png'); np.savez(S+'/post.npz',A=A,**R)
