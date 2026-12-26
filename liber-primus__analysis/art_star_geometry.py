"""Geometry of the off-white 'stars' in native art pixels (from art_native_grid.py): ray count, spacing, length, width,
level along each ray, and whether the copies of a star are pixel-identical."""
import numpy as np
from scipy import ndimage as N
C={n:np.round(255-np.load(f'native_art/{n}.npy')) for n in ('dragon41L','dragon41R','dragon42L','dragon43L','tree25','crossL17','crossR17','crossL19','crossR19')}
def rays(c,cy,cx,R,rad,name):
    th=np.arange(0,360,1.); 
    g=lambda r,t:N.map_coordinates(c,[cy-r*np.sin(np.radians(t)),cx+r*np.cos(np.radians(t))],order=1,mode='constant')
    p=np.mean([g(r,th) for r in rad],axis=0); ps=N.gaussian_filter1d(p,2,mode='wrap')
    pk=[int(t) for t in range(360) if ps[t]==max(ps[(t+np.arange(-8,9))%360]) and ps[t]>.45*np.percentile(ps,98)]
    F=np.abs(np.fft.rfft(p-p.mean())); 
    print(f'{name}: centre ({cx:.1f},{cy:.1f}); ray angles {pk}; strongest angular harmonics {list(np.argsort(-F)[:3])}')
    for t in range(0,360,30):
        prof=g(np.arange(0,R+6),float(t)); L=np.where(prof>=.5)[0]; run=0
        while run<len(prof) and prof[run]>=.5: run+=1
        u=np.arange(-6,7); r0=.75*R; a=np.radians(t)
        w=N.map_coordinates(c,[cy-r0*np.sin(a)-u*np.cos(a),cx+r0*np.cos(a)-u*np.sin(a)],order=1)
        print(f'   {t:3d} deg: length {run:2d}, width at 3/4 length {(w>=.5).sum()}, levels along ray (255-v): {" ".join(str(int(round(v))) for v in prof[4:R+4:3])}')
def centre(c,y,x,r=6):
    s=(c[y-r:y+r+1,x-r:x+r+1]>=.5); s=N.binary_opening(s,np.ones((5,5))); l,k=N.label(s); yy,xx=np.where(s); return y-r+yy.mean(),x-r+xx.mean()
c=C['dragon41L']
A=centre(c,195+80,39); B=centre(c,195+38,203)
rays(c,*A,23,range(13,21),'isolated star, lower left of 41L'); rays(c,*B,23,range(13,21),'isolated star, upper right of 41L')
print('\nvalue histogram in a 50x50 box round each isolated star (255-v: count)')
for nm,(y,x) in (('lower left',A),('upper right',B)):
    s=c[int(y)-25:int(y)+26,max(0,int(x)-25):int(x)+26]; print('  ',nm,dict(zip(*[q.astype(int).tolist() for q in np.unique(s,return_counts=True)])))
def cut(c,y,x,r=24): y,x=int(round(y)),int(round(x)); s=c[y-r:y+r+1,x-r:x+r+1]; return s
def best(p,c,y,x):
    o=(9,);
    for dy in range(-3,4):
        for dx in range(-3,4):
            q=cut(c,y+dy,x+dx)
            if q.shape==p.shape: o=min(o,((p!=q).mean(),dy,dx))
    return o
P=cut(c,*A); n=(P>0).mean()
print(f'\nshare of differing native pixels, lower-left star of 41L (star covers {n:.2f} of its box)')
for m in ('dragon42L','dragon43L'): print('  same place on',m,best(P,C[m],*A)[0].__round__(4))
for nm,f in (('180-degree turn',lambda q:q[::-1,::-1]),('left-right mirror',lambda q:q[:,::-1]),('top-bottom mirror',lambda q:q[::-1]),('unturned',lambda q:q)):
    print('  other star of 41L,',nm,round(best(f(P),c,*B)[0],4))
print('\nsmall marks near the crosses (255-v), native pixels')
for n in ('crossL17','crossR17','crossL19','crossR19'):
    m=C[n]; far=N.distance_transform_edt(m<15)>14; l,k=N.label(N.binary_dilation((m>=1)&far,iterations=2))
    for i,s in enumerate(N.find_objects(l),1):
        q=((l==i)&(m>=1))[s]
        if q.sum()>=12: print('  ',n,'box',s[1].start,s[0].start,'size',q.shape[1]-4,'x',q.shape[0]-4); print('\n'.join('      '+''.join('.123456789'[int(min(v,9))] for v in r) for r in m[s]))
