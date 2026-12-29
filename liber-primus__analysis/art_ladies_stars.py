"""Stars on images 10-13 (the ladies). (1) is the picture mirrored left-right and the same on all four pages; (2) native pixel size; (3) the eight clearest stars in the text
panel (picked by eye on the left half, plus their mirror images): size, depth, and which angular step their rays keep, rays locked to horizontal; null = same stars turned by random angles."""
import os, numpy as np
from PIL import Image
from scipy import ndimage as N, optimize as O
S=os.environ['S']; D='../liber-primus__images--full/'; P={i:255-np.asarray(Image.open(D+f'{i}.jpg').convert('L')).astype(float) for i in (10,11,12,13)}
A=P[10]; w=A.shape[1]; Lm=np.minimum.reduce(list(P.values())); B=np.median(np.stack(list(P.values())),0)   # text differs between pages, art does not
pan=np.s_[660:2990,640:1760]; c=lambda a,b:float(np.corrcoef(a.ravel(),b.ravel())[0,1])
out=np.r_[0:560]; print('(1) art outside the text panel, image 10 against 11/12/13: r',[round(c(A[:,:560],P[i][:,:560]),4) for i in(11,12,13)]); q4=np.minimum(Lm[::4],30); s=max((c(q4[:,::-1],np.roll(q4,k,1)),k) for k in range(-12,13)); print('    mirrored left-right: r %.3f with axis at x = %.1f'%(s[0],(w-1-s[1])/2))
e=np.abs(np.diff(np.minimum(Lm,40),axis=1)).sum(0); x=np.arange(len(e)); r=max((abs((e*np.exp(2j*np.pi*x/p)).sum())/e.sum(),p) for p in np.arange(2.55,2.8,.001)); e2=np.abs(np.diff(np.minimum(Lm,40),axis=0)).sum(1); y=np.arange(len(e2)); r2=max((abs((e2*np.exp(2j*np.pi*y/p)).sum())/e2.sum(),p) for p in np.arange(2.55,2.8,.001)); print('(2) native pixel across %.3f page px (lock %.2f), down %.3f (lock %.2f)'%(r[1],r[0],r2[1],r2[0])); px=r[1]; Lm=np.minimum(Lm,np.roll(Lm[:,::-1],s[1],1)); LA=np.minimum.reduce(list(P.values()))  # text is not mirrored, the art is: this removes the text
H=[(1450+y_/1.5,620+x_/1.5) for x_,y_ in((405,290),(585,885),(385,970),(160,1050),(132,1270),(690,1455),(245,1525),(505,1735))]; C=[]
for a,b in H:
    r0=int(16*px)
    for _ in range(3): yy,xx=np.mgrid[int(a)-r0:int(a)+r0,int(b)-r0:int(b)+r0]; q=np.minimum(Lm[yy,xx],1); a,b=(yy*q).sum()/q.sum(),(xx*q).sum()/q.sum()
    C+=[(a,b),(a,2*((w-1-s[1])/2)-b)]
an=np.arange(0,360,3.); R_=np.arange(5,13,.5)*px; CAP=np.minimum(Lm,2)
def ang(p): t_=np.radians(an)[:,None]; q=N.map_coordinates(CAP,[p[0]+R_*np.sin(t_),p[1]+R_*np.cos(t_)],order=1).mean(1); return (q-q.mean())/(q.std()+1e-9)
G_=[ang(p) for p in C[::2]]; rg=np.random.default_rng(0); print('(3) stars used:',len(H),'and their mirror images; centre darkness',[round(float(Lm[int(p[0])-3:int(p[0])+4,int(p[1])-3:int(p[1])+4].max())) for p in C[::2]],'; reach of faint marks (native px)',[int(max(i for i in range(4,30) if CAP[int(a)-1:int(a)+2,int(b-i*px)].max()>0 or i==4)) for a,b in C[::2]])
for st in (22.5,30,36,45,60,72,90):
    k=360/st; v=np.array([np.real((g*np.exp(1j*k*np.radians(an))).mean()) for g in G_]); mg=np.array([np.abs((g*np.exp(1j*k*np.radians(an))).mean()) for g in G_]); nul=np.array([np.mean(mg*np.cos(rg.uniform(0,2*np.pi,len(mg)))) for _ in range(4000)]); print(f'    step {st:5}: mean lock {v.mean():+.3f} (chance spread {nul.std():.3f}, p {(nul>=v.mean()).mean():.4f})')
k=int(17*px); im=[np.clip(255-Lm[int(a)-k:int(a)+k,int(b)-k:int(b)+k]*60,0,255) for a,b in C[::2]]; Image.fromarray(np.vstack([np.hstack(im[:4]),np.hstack(im[4:])]).astype('uint8')).resize((1200,600),0).save('results/art_ladies_stars.png')
