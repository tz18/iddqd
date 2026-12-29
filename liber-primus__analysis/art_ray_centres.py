"""Where do the page's rays start? Each pixel gets a star score: mean of capped darkness along the 12 star directions minus that midway
between them, radii 5-16, the 4 best neighbouring-independent rays counted, solid ink masked. Local maxima = ray centres. For them: distance to
source ink, source darkness, and distance to line ends / isolated blobs of the source line drawing, against random points at the
same distance from ink. Same for the remake. argv: plate.jpg"""
import sys; P0=sys.argv[1]; sys.argv=['x',P0,'0','0','pre']
from art_mayfly28 import *
from skimage.morphology import skeletonize
rad=np.arange(5,17); near=N.distance_transform_edt(~N.binary_opening(x0>=14,np.ones((2,2))))
def score(m):
    solid=N.binary_dilation(m>=40,iterations=1); q=np.where(solid,np.nan,np.minimum(m,8.)); v=np.nan_to_num(q); w=(~solid).astype(float); A_=[]
    for t in range(0,360,15):
        a=np.radians(t); s_=n_=0
        for r in rad:
            o_=(int(round(r*np.sin(a))),int(round(-r*np.cos(a)))); s_=s_+np.roll(v,o_,(0,1)); n_=n_+np.roll(w,o_,(0,1))
        A_.append(np.where(n_>=8,s_/np.maximum(n_,1),np.nan))
    A_=np.array(A_); d=np.array([A_[i]-(A_[(i-1)%24]+A_[(i+1)%24])/2 for i in range(0,24,2)]); d=np.nan_to_num(d,nan=-9); return np.sort(d,0)[-4:].mean(0),d
sk=skeletonize(x0>=30); nb=N.convolve(sk.astype(int),np.ones((3,3),int))-1; ends=sk&(nb<=1); junc=sk&(nb>=3); de=N.distance_transform_edt(~ends); dj=N.distance_transform_edt(~junc)
b=max((v[0],s,f) for s in (1,2,3,4) for f,v in json.load(open(f'{S}/fin_{s}.json')).items()); rem=np.load(f'{S}/fin_{b[1]}.npy'); rg=np.random.default_rng(0)
for n,m in (('page',y),('remake',rem)):
    s_,d=score(m); pk=(s_==N.maximum_filter(s_,7))&A.Z&(s_>0); P=np.argwhere(pk); P=P[np.argsort(-s_[pk])][:60]; dist=near[tuple(P.T)]; print(f'{n}: 60 strongest ray centres, score {s_[tuple(P.T)].min():.2f}-{s_[tuple(P.T)].max():.2f}; on source ink (0 px) {np.mean(dist==0):.2f}, within 3 px {np.mean(dist<=3):.2f}; median distance {np.median(dist):.1f}')
    al=np.argwhere(A.Z&(near<30)); da=near[tuple(al.T)]; E=[];J_=[]
    pools=[np.flatnonzero(np.abs(da-q)<=.7) for q in dist]
    for _ in range(400): i=[rg.choice(p) for p in pools]; E.append(np.median(de[tuple(al[i].T)])); J_.append(np.median(dj[tuple(al[i].T)]))
    print(f'   median distance to a line END {np.median(de[tuple(P.T)]):.1f} (random {np.mean(E):.1f}, p {np.mean(np.array(E)<=np.median(de[tuple(P.T)])):.3f}); to a JUNCTION {np.median(dj[tuple(P.T)]):.1f} (random {np.mean(J_):.1f}, p {np.mean(np.array(J_)<=np.median(dj[tuple(P.T)])):.3f})')
    print('   page darkness at centres (percentiles 10,50,90)',np.percentile(m[tuple(P.T)],[10,50,90]).round(1),'| source there',np.percentile(x0[tuple(P.T)],[10,50,90]).round(1)); 
    if n=='page': PP=P
g=np.clip(255-np.minimum(y,8)*30,0,255); im=np.dstack([g]*3); h=np.dstack([np.clip(255-x0*2.2,0,255)]*3)
for a,b_ in PP:
    for q in (im,h): q[a-1:a+2,b_]=[230,0,0]; q[a,b_-1:b_+2]=[230,0,0]
o_=np.hstack([im,h])[8:190].astype('uint8'); Image.fromarray(o_).resize((o_.shape[1]*3,o_.shape[0]*3),0).save(S+'/centres.png')
