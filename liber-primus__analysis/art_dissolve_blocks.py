"""Follow-up to the block test: where does each block match, with proper nulls. Null 1: genuinely random dots of the same density (not GIMP).
Null 2: page blocks against the threshold map with its rows shuffled. Reported per block: z, orientation, offset in GIMP's map minus block
position (constant = one coherent pattern), and agreement: share of pixels whose dot/no-dot state fits a threshold rule."""
import os, numpy as np
from scipy import ndimage as N
S=os.environ['SCRATCH']; E_=np.load(S+'/d74exact.npy'); T=np.load(S+'/dis/T.npy'); M=len(T); t=(T-T.mean())/T.std(); FT=np.fft.rfft2(t); r=np.random.default_rng(3); FS=np.fft.rfft2(t[r.permutation(M)])
dens=lambda D:np.clip(N.gaussian_filter(D.astype(float),2.5),.0005,.98); W=dens(E_)
def z(D,w,F=FT):
    A=np.zeros((M,M)); A[:D.shape[0],:D.shape[1]]=(D-w)/np.sqrt(np.maximum(w*(1-w),.02)); C=np.fft.irfft2(np.conj(np.fft.rfft2(A))*F,s=(M,M))[:M-300,:M-300]; i=np.unravel_index(C.argmax(),C.shape); q=C.copy(); q[max(i[0]-2,0):i[0]+3,max(i[1]-2,0):i[1]+3]=0; return (C.max()-C.mean())/C.std(),i,(q.max()-C.mean())/C.std()
rnd=r.random(E_.shape)<W; n=0
for y0 in range(0,E_.shape[0]-59,30):
    for x0 in range(0,E_.shape[1]-59,30):
        s=(slice(y0,y0+60),slice(x0,x0+60)); D=E_[s]
        if D.sum()<80 or n>=16: continue
        n+=1; L=[]
        for fl in (1,-1):
            for k in range(4): a,i,q=z(np.rot90(D[:,::fl],k),np.rot90(W[s][:,::fl],k)); L.append((a,fl,k,i,q))
        a,fl,k,i,q=max(L,key=lambda v:v[0]); n1=z(rnd[s],W[s]); n2=z(D,W[s],FS)
        print(f'block y{y0:3d} x{x0:3d} dots {int(D.sum()):4d}: z {a:5.1f} (next {q:.1f}) {"mirror" if fl<0 else "plain "} turn {90*k:3d} map {i[0]:4d},{i[1]:4d} minus block {i[0]-y0:5d},{i[1]-x0:5d} | random dots z {n1[0]:.1f} (next {n1[2]:.1f}) | shuffled map z {n2[0]:.1f}',flush=True)
