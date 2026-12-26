"""Does an oriented line filter explain the marks? Model: darkness at a pixel = max over K directions of the mean darkness on
a straight line of length L centred there, minus nothing else. (a) Fit K, L, dot size and starting angle to the isolated
12-ray star of image 41. (b) Predict from the solid ink alone where faint marks should fall and compare with the real ones."""
import numpy as np
from scipy import ndimage as N
from scipy.signal import fftconvolve
def kern(L,ang):
    h=L//2+1; k=np.zeros((2*h+1,)*2); t=np.linspace(-(L-1)/2,(L-1)/2,4*L); a=np.radians(ang)
    y=np.rint(h-t*np.sin(a)).astype(int); x=np.rint(h+t*np.cos(a)).astype(int); k[y,x]=1; return k/k.sum()
def lines(d,K,L,a0=0,red='max'):
    s=np.array([fftconvolve(d,kern(L,a0+180*i/K),mode='same') for i in range(K)]); return s.max(0) if red=='max' else s.mean(0)
if __name__=='__main__':
    c=np.round(255-np.load('native_art/dragon41L.npy')); y,x=274,39; P=c[y-26:y+27,x-26:x+27]>=1
    yy,xx=np.mgrid[-26:27,-26:27]; m=~((xx>14)&(yy<-6))  # leave out the corner touched by the neighbouring star
    r=[]
    for K in range(2,13):
        for L in range(39,56,2):
            for w in (1,2,3,4):
                for a0 in ((0,) if K not in (6,) else (0,5,10,15,20,25)):
                    d=np.zeros((53,53)); d[26-w//2:26-w//2+w,26-w//2:26-w//2+w]=1
                    M=lines(d,K,L,a0)>1e-6
                    for dy in (-1,0,1):
                        for dx in (-1,0,1):
                            Q=np.roll(M,(dy,dx),(0,1)); r.append(((Q&P&m).sum()/((Q|P)&m).sum(),K,L,w,a0))
    r.sort(reverse=True)
    print('(a) overlap (intersection/union) of model star with the isolated star of image 41')
    print('    best: IoU %.3f  K=%d directions, L=%d px, dot %d px, start angle %d'%r[0])
    for K in range(2,13): print('    best with K=%2d: IoU %.3f L=%d'%((K,)+[(q[0],q[2]) for q in r if q[1]==K][0]))
    print('\n(b) correlation of predicted line response with real darkness, off the ink (native px 6-26 from ink >40; value clipped at 40)')
    for n in ('dragon41L','tree25','crossL17'):
        c=np.round(255-np.load(f'native_art/{n}.npy')); ink=np.where(c>40,c,0)/255; D=N.distance_transform_edt(c<=40); z=(D>=3)&(D<=26); real=np.minimum(c,40)
        o=[]
        for L in range(11,60,4):
            for K in (2,3,4,6,8,12):
                f=lines(ink,K,L); g=f-N.uniform_filter(f,9); 
                o.append((np.corrcoef(f[z],real[z])[0,1],K,L))
        o.sort(reverse=True); iso=max((np.corrcoef(np.exp(-D/s)[z],real[z])[0,1],s) for s in (2,3,5,8,12,20))
        print(f'    {n}: best r={o[0][0]:.3f} (K={o[0][1]}, L={o[0][2]}); best by K:',{K:(round(max(q[0] for q in o if q[1]==K),3),max((q for q in o if q[1]==K))[2]) for K in (2,3,4,6,8,12)},f'| plain distance falloff r={iso[0]:.3f}')
        prof=[real[(D>=k)&(D<k+1)].mean() for k in range(1,30)]; print('      mean darkness by distance from ink 1..29:',' '.join(f'{v:.1f}' for v in prof))
