"""Native pixel grid of every element on every LP1 page, each page on its own. argv: name image y0 y1 x0 x1 wmin wmax (page-width equivalent). Appends to $SCRATCH/fit/"""
import sys,os,json,numpy as np; from PIL import Image
S=os.environ['S']; os.makedirs(S+'/fit',exist_ok=True); n=sys.argv[1]; i,y0,y1,x0,x1,lo,hi=map(int,sys.argv[2:9]); a=255-np.asarray(Image.open(f'../liber-primus__images--full/{i:02d}.jpg').convert('L')).astype(float)[y0:y1,x0:x1]; o=[]
for ax,L0,off,full in ((1,x1-x0,x0,2400),(0,y1-y0,y0,3600)):
    d=np.abs(np.diff(a,axis=ax)); q=np.minimum(d,60).sum(1-ax); q=q/(np.convolve(q,np.ones(15)/15,'same')+20); pos=np.arange(off+1,off+1+len(q)); v=[]
    Ns=np.arange(lo,hi+1) if ax==1 else np.arange(int(o[0][1]*1.5)-6,int(o[0][1]*1.5)+7)
    for N_ in Ns:
        for ph in np.arange(0,1,.1):
            e=np.floor(pos*N_/full+ph)!=np.floor((pos-1)*N_/full+ph); v.append(((q[e].mean()-q[~e].mean())/q.std() if 0<e.sum()<len(e) else 0,int(N_),float(ph)))
    v.sort(reverse=True); o.append(v[0]); 
    if ax==1: alt=[(round(float(t[0]),2),t[1]) for t in v[:40:8]]
W,px,H,py=o[0][1],o[0][2],o[1][1],o[1][2]; ix=np.floor(np.arange(x0,x1)*W/2400+px).astype(int); ix-=ix[0]; iy=np.floor(np.arange(y0,y1)*H/3600+py).astype(int); iy-=iy[0]
s=np.zeros((iy[-1]+1,ix[-1]+1)); k=s.copy(); np.add.at(s,(iy[:,None],ix[None]),a); np.add.at(k,(iy[:,None],ix[None]),1); m=s/k; er=np.abs(m[iy][:,ix]-a); z=a>4
print(f'{n:10s} image {i:2d}: {W}x{H} ({W/6:.0f} dpi), edge signal {o[0][0]:.2f}/{o[1][0]:.2f} sd; re-enlarged: mean error on ink {er[z].mean():.1f}; runners-up {alt}'); json.dump([n,i,y0,y1,x0,x1,W,px,H,py,float(o[0][0]),float(o[1][0])],open(f'{S}/fit/{i:02d}_{n}.json','w'))
