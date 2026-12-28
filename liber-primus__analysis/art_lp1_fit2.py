"""Native grid with one or two hard-edged enlargements (native N -> M -> page), chosen by how exactly re-enlarging gives the page back. argv: fit file (from art_lp1_fit.py)"""
import sys,os,json,numpy as np; from PIL import Image
f=sys.argv[1]; S=os.environ['S']; n,i,y0,y1,x0,x1,W,px,H,py=json.load(open(f))[:10]; a=255-np.asarray(Image.open(f'../liber-primus__images--full/{i:02d}.jpg').convert('L')).astype(np.float32)[y0:y1,x0:x1]; maps=[]; t=[]
def err(b,ix):  # b: samples x length; mean abs deviation from the cell mean
    e=np.nonzero(np.r_[True,ix[1:]!=ix[:-1]])[0]; k=np.diff(np.r_[e,len(ix)]); s=np.add.reduceat(b,e,1); q=np.add.reduceat(b*b,e,1); return float(np.sqrt(max(0,(q-s*s/k).sum()/b.size)))
def mp(L,o,l,N_,p,M=None,p2=0): x=np.arange(o,o+l); x=x if M is None else (np.floor(x*M/L+p2)+.5)*L/M-.5; return np.floor((x+.0)*N_/L+p).astype(int)
for ax,L,o,N0,p0 in ((1,2400,x0,W,px),(0,3600,y0,H,py)):
    b=a if ax==1 else a.T
    if n!='cicada': y_,x_=np.arange(y0,y1),np.arange(x0,x1); b=b[(y_<590)|(y_>3090)] if ax==1 else b[(x_<(575 if n=='man' else 555))|(x_>(1880 if n=='man' else 1850))]   # strips without text, which is printed finer than the art
    b=b[np.argsort(-np.abs(np.diff(b,axis=1)).sum(1))[:len(b)//2][::max(1,len(b)//2//160)]]; l=b.shape[1]; ph=np.arange(0,1,.1)
    v=[(err(b,mp(L,o,l,N_,p)),N_,p,None,0) for N_ in range(N0-2,N0+3) for p in ph]; one=min(v,key=lambda z:z[0]); best=one
    if N0<L*.45 and n!='cicada':
        bs=b[::4]; r=[(err(bs,mp(L,o,l,N0,p,M,p2)),N0,p,M,p2) for M in sorted({int(round(m*L/2400)) for m in (1350,1500,1740,1743,1771,1800)}|({int(one[1]*2)})) for p2 in ph[::2] for p in ph[::2]]; r.sort(key=lambda z:z[0])
        c=[(err(b,mp(L,o,l,N_,(p+d)%1,M+dm,(p2+e)%1)),N_,(p+d)%1,M+dm,(p2+e)%1) for _,_,p,M,p2 in r[:2] for N_ in (N0-1,N0,N0+1) for dm in(-1,0,1) for d in(-.1,0,.1) for e in(-.1,0,.1)]; best=min(c+[one],key=lambda z:z[0])
    base=float(np.sqrt(((b[:,1:]-b[:,:-1])**2).mean()/2)); t.append(f'{best[1]}'+(f' via {best[3]}' if best[3] else '')+f' (error {best[0]:.1f}, one step {one[0]:.1f}, neighbours {base:.1f})'); maps.append(mp(L,o,l,*best[1:]).tolist())
print(f'{n:7s} image {i:2d}: across {t[0]}; down {t[1]}',flush=True); json.dump(dict(n=n,i=i,box=[y0,y1,x0,x1],ix=maps[0],iy=maps[1]),open(f.replace('/fit/','/fit/m_'),'w'))
