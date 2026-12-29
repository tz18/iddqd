"""Image 74 (insect in dots): made from the filtered art of image 41 or from the original plate? Dots are mapped to the native frame of image
41 (affine fit on the upper insect, separately for each candidate, 3 blur scales), then the dot density is modelled as a free smooth function
of the candidate's darkness (isotonic by bins) and candidates are compared by cross-validated log-likelihood (block folds).
Dissolve test: chance of a dot against darkness/255. argv: plate.jpg"""
import sys; P0=sys.argv[1]; sys.argv=['x',P0,'0','0','pre']
from art_mayfly28 import *
from scipy import optimize as O
import art_native_grid as G
a=G.load(74)[2009:3140,650:1800]<128; r=np.diff(np.pad(a.astype(int),((0,0),(1,1))),axis=1); L=(np.argwhere(r==-1)[:,1]-np.argwhere(r==1)[:,1]); v,k=np.unique(L,return_counts=True); print('horizontal run lengths of black (page px):',dict(zip(v[:16].tolist(),k[:16].tolist())))
lab,n=N.label(a); sz=np.bincount(lab.ravel())[1:]; v,k=np.unique(sz,return_counts=True); o_=np.argsort(-k)[:5]; print('commonest blob areas:',{int(v[i]):int(k[i]) for i in o_},'blobs',n)
x=np.nonzero(r==1)[1]; best=max((abs(np.exp(2j*np.pi*x/s).mean()),s) for s in np.arange(2,12,.002)); print('dot grid spacing %.3f page px = %.0f dpi, phase lock %.2f'%(best[1],400/best[1],best[0])); s_=best[1]
sy=max((abs(np.exp(2j*np.pi*np.nonzero(np.diff(np.pad(a.astype(int),((1,1),(0,0))),axis=0)==1)[0]/s).mean()),s) for s in np.arange(s_*.98,s_*1.02,.001))[1]
ph=lambda z,s:(np.angle(np.exp(2j*np.pi*z/s).mean())/(2*np.pi)*s)%s
gx=ph(x,s_); gy=ph(np.nonzero(np.diff(np.pad(a.astype(int),((1,1),(0,0))),axis=0)==1)[0],sy)
nx,ny=int((a.shape[1]-gx)//s_),int((a.shape[0]-gy)//sy); cx=gx+(np.arange(nx)+.5)*s_; cy=gy+(np.arange(ny)+.5)*sy; d=a[np.ix_(cy.astype(int),cx.astype(int))]; print('dot picture',d.shape,'dots',int(d.sum()))
CY,CX=np.meshgrid(cy,cx,indexing='ij')
C={'image 41 art':y,'original plate':x0,'remake (final recipe)':np.load(S+'/fin_2.npy')}
def val(img,p): V=p[4]+p[0]*CY+p[1]*CX; U=p[5]+p[2]*CY+p[3]*CX; return N.map_coordinates(img,[V,U],order=1,cval=0),V,U
F={}
for n_,img in C.items():
    b=None; g=lambda q,t:N.gaussian_filter(q.astype(float),t)
    ty,tx=N.center_of_mass(a[:480]*1.); 
    for sc_ in np.arange(.20,.29,.01):   # native px per page px
        for dy in range(-40,41,8):
            p=[sc_,0,0,sc_,80-sc_*ty+dy,120-sc_*tx]; q,V,U=val(np.sqrt(img),p); w=(V>5)&(V<180); s0=np.corrcoef(g(q,3)[w],g(d,3)[w])[0,1]
            if b is None or s0>b[0]: b=(s0,p)
    p=np.array(b[1])
    for t in (4,2,1.2,1.2):
        T=g(d,t); u_=np.array([.003,.003,.003,.003,2,2]); f=lambda e:-(lambda q:np.corrcoef(g(q[0],t)[(q[1]>5)&(q[1]<180)],T[(q[1]>5)&(q[1]<180)])[0,1])(val(np.sqrt(img),p+e*u_)); z=O.minimize(f,np.zeros(6),method='Powell',options=dict(maxiter=6,maxfev=700)); p=p+z.x*u_
    F[n_]=p; print(f'{n_:22s} fit r {-z.fun:.3f}, scale {p[0]:.3f} {p[3]:.3f} native px per page px, shear {p[1]:+.3f} {p[2]:+.3f}')
p=F['image 41 art']; _,V,U=val(y,p); w=(V>3)&(V<186)&(U>2)&(U<224); blk=((V//12).astype(int)*31+(U//12).astype(int))%5
def ll(m):
    if m.max()<=0: D=d[w]; return np.where(D,np.log(D.mean()),np.log(1-D.mean())).sum()
    m=m[w]; D=d[w]; bl=blk[w]; t=0; e=np.unique(np.quantile(m[m>0],np.linspace(0,1,13))); i=np.where(m<=0,0,np.digitize(m,e)); 
    for f in range(5):
        tr=bl!=f; h=np.bincount(i[tr],D[tr],20); c_=np.bincount(i[tr],minlength=20); q=((h+D.mean()*2)/(c_+2))[i[~tr]]; t+=np.where(D[~tr],np.log(q),np.log(1-q)).sum()
    return t
B0=ll(np.zeros_like(V)); print('gain in log-likelihood over a constant density:',{n_:round(ll(val(img,F[n_])[0])-B0,1) for n_,img in C.items()})
m=val(y,p)[0]; X=val(x0,F['original plate'])[0]; print('chance of a dot by darkness of image 41 (dissolve predicts darkness/255):')
for lo,hi in ((-1,.01),(.5,1.5),(1.5,3.5),(3.5,8),(8,20),(20,50),(50,100),(100,180),(180,256)):
    k=w&(m>lo)&(m<=hi); print(f'   darkness {max(lo,0):5.1f}-{hi:5.1f}: {d[k].mean():.4f}  predicted {m[k].mean()/255:.4f}  ({int(d[k].sum())} dots of {k.sum()})')
nr=val(near:=N.distance_transform_edt(~N.binary_opening(x0>=14,np.ones((2,2)))),F['original plate'])[0]; k=w&(nr>4)&(X<3); q=[(m[k]>.5),(m[k]<=.5)]; print('blank paper in the plate: dot chance where 41 has halo %.4f (%d dots), where 41 is white %.4f (%d dots)'%(d[k][q[0]].mean(),d[k][q[0]].sum(),d[k][q[1]].mean(),d[k][q[1]].sum()))
np.save(S+'/d74.npy',np.stack([d*255.,m,X])); im=np.hstack([255-d*255.,np.clip(255-m*20,0,255),np.clip(255-X*20,0,255)]).astype('uint8'); Image.fromarray(im).resize((im.shape[1]*2,im.shape[0]*2),0).save(S+'/d74.png')
