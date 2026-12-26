"""Directions of the faint thin rays over blank paper (source 4-26 px from its ink; page not flattened, not black). At each pixel the
best of 60 line directions (3 deg apart, 11 px long) is found on the high-passed art; directions are weighted by line strength.
Calibration: identical measurement on the source passed through three recipes with KNOWN angular steps. Then: which known step
gives the page's direction histogram? 10 px block bootstrap. argv: plate.jpg"""
import sys, os, json, numpy as np
import art_recipe_search as A
from scipy import ndimage as N
S=os.environ['SCRATCH']; x0=np.clip(A.x0,0,255); x0=np.where(x0<6,0,x0); D=N.distance_transform_edt(~N.binary_opening(x0>=14,np.ones((2,2)))); paper=(D>=4)&(D<=26)&A.Z
TH=np.arange(0,180,3); bl=(A.yy//10*100+A.xx//10)
K=[]
for t in TH:
    k=np.zeros((13,13)); q=np.linspace(-5,5,41); a=np.radians(t)
    for s in q:   # bilinear line
        Y,X=6-s*np.sin(a),6+s*np.cos(a); i,j=int(Y),int(X); f,g=Y-i,X-j
        for di,dj,w in ((0,0,(1-f)*(1-g)),(0,1,(1-f)*g),(1,0,f*(1-g)),(1,1,f*g)): k[min(i+di,12),min(j+dj,12)]+=w
    K.append(k/k.sum())
def meas(m):
    ok=paper&(N.maximum_filter(m,5)>=3)&(N.maximum_filter(m,3)<200); d=np.log1p(np.minimum(m,30.)); d=d-N.gaussian_filter(d,2)
    r=np.array([N.convolve(d,k) for k in K]); w=np.clip(r.max(0)-np.median(r,0),0,None)*ok; return r.argmax(0),w
B=np.unique(bl[paper]); lab=np.searchsorted(B,bl); 
def hist(a,w): h=np.zeros((len(B),60)); np.add.at(h,(np.clip(lab,0,len(B)-1)[paper],a[paper]),w[paper]); return h
nz=lambda h:(lambda v:v/v.sum())(N.gaussian_filter1d(h.sum(0),.7,mode='wrap'))
page=hist(*meas(A.y)); st=(15,20,22.5,25,30,36,45,60)
mod=lambda h,s:float((nz(h)*np.cos(2*np.pi*TH/s)).sum())
REC={'sharpen+smooth':(1,8,[53.36,.5,.3,2.32,2.,.8]),'smooth only':(1,0,[245.17,.84,.24,1.,2.48,.8]),'mild sharpen+smooth':(2.71,1.03,[73.62,.58,.49,2.74,1.27,.8])}
H={n:{d:hist(*meas(np.ceil(A.sm(A.us(x0,r,q),s+[d])-2e-3))) for d in st} for n,(r,q,s) in REC.items()}
print('locking of ray directions to multiples of 22.5 / 30 / 36 / 45 deg'); print('  page            ',*(f'{mod(page,s):+.2f}' for s in (22.5,30,36,45)))
for n in REC:
    for d in (22.5,30,36,45): print(f'  {n:20s} da={d:4}',*(f'{mod(H[n][d],s):+.2f}' for s in (22.5,30,36,45)))
print('page direction histogram, 6-deg bins (percent):',' '.join(f'{int(TH[i])}:{100*(nz(page)[i-1]/2+nz(page)[i]+nz(page)[(i+1)%60]/2):.1f}' for i in range(0,60,2)))
r=np.random.default_rng(0); wins={n:{d:0 for d in st} for n in REC}; bs=[]
for _ in range(1000):
    i=r.integers(len(B),size=len(B)); p=nz(page[i]); bs.append(mod(page[i],30))
    for n in REC: wins[n][max(st,key=lambda d:np.corrcoef(p,nz(H[n][d]))[0,1])]+=1
for n in REC: print(f'{n}: correlation of page histogram with known step',{d:round(float(np.corrcoef(nz(page),nz(H[n][d]))[0,1]),2) for d in st},'| best step in bootstrap (%)',{d:v/10 for d,v in wins[n].items() if v})
print(f'30-deg locking on the page: {mod(page,30):+.3f}, 95% {np.percentile(bs,2.5):+.3f} to {np.percentile(bs,97.5):+.3f}')
