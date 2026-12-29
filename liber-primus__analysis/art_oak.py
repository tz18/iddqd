"""The oak of images 49 (soft) and 72 (outline). (1) native grid; (2) affine registration to the Commons photo DeadTree.jpg (part-dead
oak, Earls Barton, R Neil Marshman, CC BY-SA 3.0; path = argv[1], not committed), mirrored and unmirrored, many starts; (3) is 49 a
blur of the 72 silhouette? (4) faint levels: rays or plain fall-off? Writes results/art_oak.png."""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as N, optimize as O
import art_native_grid as G
def get(i,x0,y0,x1,y1):
    a=G.load(i)[y0:y1,x0:x1]; best=None
    for s in (2.0,2.222,2.597,3.0,4.0,5.0,5.555):
        fx=G.fit(a,1,s); g=(fx[0]-fx[3])
        if best is None or g>best[0]: best=(g,s,fx)
    fy=G.fit(a,0,best[1]); fx=best[2]; print(f'image {i}: x scale {fx[1]:.3f} ({400/fx[1]:.0f} dpi) energy {fx[0]:.2f} chance {fx[3]:.2f}; y scale {fy[1]:.3f} energy {fy[0]:.2f} chance {fy[3]:.2f}')
    return 255-G.native(a,fx[1],fx[2],fy[1],fy[2]),fx[1]
soft,s49=get(49,600,2000,1950,3180); out,s72=get(72,640,1440,1800,2480)
np.save('native_art/oak49.npy',soft); np.save('native_art/oak72.npy',out)
print('levels: 49 max dark',soft.max(),'| 72 darkness histogram',{int(k):int(v) for k,v in zip(*np.unique(np.round(out),return_counts=True)) if v>150})
# silhouettes on a common 300-px-wide frame, page pixels / 4
def frame(m,s): return N.zoom(m,s/4,order=1)
line=frame(out,s72); L=line>8; bg,_=N.label(~N.binary_dilation(L)); edge=np.unique(np.r_[bg[0],bg[-1],bg[:,0],bg[:,-1]]); sil=~np.isin(bg,edge[edge>0]); sil=sil.astype(float)
S49=frame(soft,s49)/255
P=np.asarray(Image.open(sys.argv[1]).convert('L').resize((320,440),Image.LANCZOS)).astype(float); sky=N.gaussian_filter(P,25); ph=np.clip((sky-P-12)/40,0,1); ph[322:]=0
tr=np.zeros_like(ph); tr[322:398,176:205]=1; ph=np.maximum(ph,tr)       # trunk below the horizon drawn by hand
ph[:,308:]=0
cc=lambda a,b:float(np.corrcoef(a.ravel(),b.ravel())[0,1])
def fitp(src,dst,sg):
    a=N.gaussian_filter(src,sg); b=N.gaussian_filter(dst,sg); cy,cx=N.center_of_mass(dst); py,px=N.center_of_mass(src); yy,xx=np.mgrid[:dst.shape[0],:dst.shape[1]].astype(float)
    def W(p,im): return N.map_coordinates(im,[py+p[1]+p[4]*(xx-cx)+p[5]*(yy-cy),px+p[0]+p[2]*(xx-cx)+p[3]*(yy-cy)],order=1)
    st=max(((cc(W((dx,dy,k,0,0,k),a),b),(dx,dy,k,0,0,k)) for k in (.9,1.05,1.2,1.4,1.6) for dx in range(-40,41,10) for dy in range(-40,41,10)))[1]
    r=O.minimize(lambda p:-cc(W(p,a),b),st,method='Powell',options=dict(maxiter=15,maxfev=2500)); return r.x,W
fig=[]
for n,d in (('72 silhouette',sil),('49 soft',S49)):
    for m,src in (('mirrored',ph[:,::-1]),('as is',ph),('mirrored, upside down (control)',ph[::-1,::-1])):
        p,W=fitp(src,d,5); w=W(p,src); print(f'{n:14s} photo {m:32s} r blurred5 {cc(N.gaussian_filter(w,5),N.gaussian_filter(d,5)):.3f}  blurred2 {cc(N.gaussian_filter(w,2),N.gaussian_filter(d,2)):.3f}  fine {cc(w,d):.3f}  matrix {np.round(p[2:],2)}')
        if m=='mirrored': fig.append(np.dstack([1-d,1-np.maximum(d*.5,w*.5),1-w]))
# 49 from 72?
p,W=fitp(sil,S49,3); w=W(p,sil); k=W(p,sil)
r=[(cc(N.gaussian_filter(k,g),S49),g) for g in np.arange(1,14,.5)]; b=max(r); print(f'49 against Gaussian-blurred 72 silhouette: r {b[0]:.3f} at sigma {b[1]*4:.0f} page px; matrix {np.round(p[2:],3)} (identity = same size)')
b2=np.clip(N.gaussian_filter(k,b[1]),0,1); fig.append(np.dstack([1-S49,1-np.maximum(S49,b2)*.5-np.minimum(S49,b2)*.5,1-b2]))
h=max(f.shape[0] for f in fig); fig=[np.pad(f,((0,h-f.shape[0]),(0,6),(0,0)),constant_values=1) for f in fig]; im=(np.clip(np.hstack(fig),0,1)*255).astype('uint8'); Image.fromarray(im).resize((im.shape[1]*2,im.shape[0]*2)).save('results/art_oak.png')
# faint zone
for n,m in (('49',soft),('72',out)):
    q=(m>=.5)&(m<=2.5); ink=m>=8; D=N.distance_transform_edt(~ink); v=D[q&(D>0)]; print(f'{n}: faint (1-2 level) pixels {q.sum()}, distance from ink median {np.median(v) if len(v) else 0:.1f} max {v.max() if len(v) else 0:.1f} native px; share of ring marked by distance 1..14:',[round(float(q[(D>d-1)&(D<=d)].mean()),2) for d in range(1,15)])
