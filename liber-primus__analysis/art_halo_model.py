"""(a) Ray directions round the dots and stroke tips of the crosses (17) and tree (25): mean darkness by angle modulo 30, 22.5,
45 degrees, relative to a rotation null. (b) Two-part model of the halo: darkness = max over K line directions of a length-L
mean, minus b x a local surround (Gaussian sigma), clipped at 0. Fitted on the top half of each drawing, scored on the bottom."""
import numpy as np
from scipy import ndimage as N
from art_line_model import lines
def L_(n): return np.round(255-np.load(f'native_art/{n}.npy'))
print('(a) modulation of ray darkness at spacing s: |sum d*exp(2i pi angle/s)|/sum d, and the angle (mod s) of the rays')
S={'crossL17':[(69,166),(68,188),(70,237),(74,285)],'tree25':[(99,35),(82,81),(150,71),(61,108),(190,94),(207,103),(225,113)]}
for n,pts in S.items():
    c=L_(n); ink=c>60; D=N.distance_transform_edt(~ink); acc={}
    for (x0,y0) in pts:
        yy,xx=np.mgrid[:c.shape[0],:c.shape[1]]
        near=ink&((yy-y0)**2+(xx-x0)**2<=16)
        if not near.any(): continue
        # dot centre / tip centre = centroid of ink within 4 px
        cy,cx=yy[near].mean(),xx[near].mean(); r=np.hypot(yy-cy,xx-cx); z=(r>=6)&(r<=13)&(D>=3)
        t=np.degrees(np.arctan2(cy-yy[z],xx[z]-cx))%360; d=np.minimum(c[z],12.)
        for s in (20,22.5,25.7,30,36,45): 
            acc.setdefault(s,[]).append((np.sum(d*np.exp(2j*np.pi*t/s)),d.sum()))
    for s,v in acc.items():
        q=sum(a for a,_ in v)/sum(b for _,b in v); print(f'   {n:9s} spacing {s:5}: modulation {abs(q):.3f}, ray angle mod s = {np.degrees(np.angle(q))/360*s%s:5.1f}')
print('\n(b) halo model, held-out correlation (native px 3-26 from ink), best settings by K')
for n in ('dragon41L','tree25','crossL17'):
    c=L_(n); ink=np.where(c>40,c,0)/255; D=N.distance_transform_edt(c<=40); real=np.minimum(c,40); z=(D>=3)&(D<=26); h=c.shape[0]//2
    up=np.zeros_like(z); up[:h]=1; res={}
    blur={s:N.gaussian_filter(ink,s) for s in (2,3,4,6,8,10)}
    for K in (2,3,4,6,8,12):
        for L in range(11,60,6):
            f=lines(ink,K,L)
            for s,g in blur.items():
                for b in (.25,.5,.75,1,1.5,2,3):
                    m=np.clip(f-b*g,0,None)
                    if m[z&up].std()<1e-9 or m[z&~up].std()<1e-9: continue
                    q=(np.corrcoef(m[z&up],real[z&up])[0,1],np.corrcoef(m[z&~up],real[z&~up])[0,1],L,s,b)
                    if q[0]>res.get(K,(-1,))[0]: res[K]=q
    iso={}
    for s1 in (2,3,4,6,8,10):
        for s2 in (4,6,8,10):
            for b in (.25,.5,1,1.5,2,3):
                if s1<=s2: continue
                m=np.clip(blur[s1]-b*blur[s2],0,None)
                if m[z&up].std()>1e-9 and m[z&~up].std()>1e-9:
                    q=(np.corrcoef(m[z&up],real[z&up])[0,1],np.corrcoef(m[z&~up],real[z&~up])[0,1],s1,s2,b)
                    if q[0]>iso.get(0,(-1,))[0]: iso[0]=q
    print('  ',n); [print(f'      K={K:2d}: fit r={q[0]:.3f}, held-out r={q[1]:.3f} (L={q[2]}, sigma={q[3]}, b={q[4]})') for K,q in res.items()]
    q=iso[0]; print(f'      no directions (difference of Gaussians): fit r={q[0]:.3f}, held-out r={q[1]:.3f}')
