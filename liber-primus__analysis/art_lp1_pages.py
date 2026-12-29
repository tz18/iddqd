"""Whole LP1 pages with the smoothing undone, each page from its own pixels only: nothing mirrored, blanked or borrowed. Every element is solved on its native grid (art_lp1_fit2.py; the lying figure and the image-5
cicada at page resolution) and only the CORRECTION is added to the original page, so whatever the grid does not describe stays as printed. Text is left untouched. argv: image rounds element..."""
import sys,os,json,subprocess,tempfile,numpy as np; from PIL import Image; from scipy import ndimage as N
S=os.environ['S']; W=tempfile.mkdtemp(dir=S); ENV={**os.environ,'OMP_NUM_THREADS':'1'}; i,R=int(sys.argv[1]),int(sys.argv[2]); T=2.3
def smooth(x):
    Image.fromarray(np.round(255-x).clip(0,255).astype('uint8')).save(W+'/a.png'); subprocess.run([S+'/g28.sh','gmic',W+'/a.png','-smooth',f'60,0.7,0.3,0.6,{T},0.8,30','-o',W+'/b.tiff,float'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,env=ENV,check=True)
    return np.ceil(255-np.clip(np.asarray(Image.open(W+'/b.tiff')).astype(float).reshape(x.shape),0,255)-2e-3)
page=255-np.asarray(Image.open(f'../liber-primus__images--full/{i:02d}.jpg').convert('L')).astype(float); out=page.copy(); el=[]
rect={1:(620,2560,560,1900),3:(620,3090,560,1880),4:(620,3090,560,1880),5:(0,3600,0,2400),14:(0,2930,0,2400),15:(0,2930,0,2400),16:(0,2930,0,2400)}.get(i,(590,3030,570,1880) if 6<=i<=9 else (600,3030,590,1815)); cic={5:(1500,1820,900,1500),9:(1850,2150,750,1700),13:(950,1250,750,1700),15:(1850,2650,850,1600),16:(1300,1650,750,1700)}.get(i)
l,k=N.label(page>70,np.ones((3,3))); text=np.zeros(page.shape,bool)
for j,o in enumerate(N.find_objects(l)):
    y,x=o; cy,cx=(y.start+y.stop)/2,(x.start+x.stop)/2
    if y.start>=rect[0] and y.stop<=rect[1] and x.start>=rect[2] and x.stop<=rect[3] and (l[o]==j+1).sum()>40 and not(cic and cic[0]<=y.start and y.stop<=cic[1] and cic[2]<=x.start and x.stop<=cic[3]): text[o]|=l[o]==j+1
text=N.binary_dilation(text,np.ones((3,3)),iterations=5); done=np.zeros(page.shape,bool); log=[]
for n in sys.argv[3:]:
    if n=='body': b=[2950,3600,0,2400]
    elif n=='cicada' and i==5: b=list(cic)
    else: m=json.load(open(f'{S}/fit/m_{i:02d}_{n}.json')); b=m['box']
    y0,y1,x0,x1=b; a=page[y0:y1,x0:x1].copy(); tx=text[y0:y1,x0:x1]; ix,iy=(np.arange(x1-x0),np.arange(y1-y0)) if n=='body' or i==5 else (np.array(m['ix'])-m['ix'][0],np.array(m['iy'])-m['iy'][0]); ix=np.unique(ix,return_inverse=True)[1]; iy=np.unique(iy,return_inverse=True)[1]
    s=np.zeros((iy[-1]+1,ix[-1]+1)); k=s.copy(); np.add.at(s,(iy[:,None],ix[None]),a); np.add.at(k,(iy[:,None],ix[None]),1); t=s/k; up=lambda z:z[iy][:,ix]
    tn=np.zeros_like(k); np.add.at(tn,(iy[:,None],ix[None]),tx); ink=(N.gaussian_filter(t,4)>6)&(tn==0); x=t.copy(); r=smooth(x); e0=np.abs(r-t)[ink].mean(); best=(e0,x)
    for _ in range(R): x=np.clip(x+(t-r),0,255); r=smooth(x); e=np.abs(r-t)[ink].mean(); best=min(best,(e,x.copy()),key=lambda v:v[0])
    w=np.clip(1-(np.abs(a-up(t))-12)/25,0,1)*~tx; own=~done[y0:y1,x0:x1]
    if n!='cicada' and cic: q=np.zeros(page.shape,bool); q[cic[0]:cic[1],cic[2]:cic[3]]=True; own&=~q[y0:y1,x0:x1]
    cor=up(best[1]-t)*w*own; out[y0:y1,x0:x1]=np.clip(a+cor,0,255); z=(a>4)&~tx; log.append(f'{n}: misfit {e0:.2f} -> {best[0]:.2f}, mean change on ink {np.abs(cor)[z].mean():.1f} levels, correction withheld on {((w<.5)&z).sum()/z.sum():.3f} of art ink')
Image.fromarray((255-out).round().astype('uint8')).save(f'results/lp1_reversed/{i:02d}.png',optimize=True); print(f'image {i}: '+' | '.join(log)+f'; text pixels untouched {np.abs(out-page)[text].max() if text.any() else 0:.0f}',flush=True)
