"""Undo G'MIC 1.5.7.1 smoothing (menu defaults) on LP1's drawings at native pixels: x += step*(page - smooth(x)), from three starts (the page; page blurred 2 px; page over-sharpened).
Result = mean of the three; a pixel counts as recovered where they lie within 16 levels. Drawing 'known': a public-domain drawing smoothed, enlarged, JPEG-saved and collapsed the same way, so the true
answer is known. argv: drawing strength(T) seconds [strength used to make the control; 0 = control never filtered, -s = only blurred by s px]"""
import sys,os,io,time,subprocess,tempfile,json,numpy as np
from PIL import Image; from scipy import ndimage as N
S=os.environ['SCRATCH']; W=tempfile.mkdtemp(dir=S); ENV={**os.environ,'OMP_NUM_THREADS':'1'}; n,T,SEC=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); LK=[60,.7,.3,.6,T,.8,30]
def smooth(x):
    Image.fromarray(np.round(255-x).clip(0,255).astype('uint8')).save(W+'/a.png'); subprocess.run([S+'/g28.sh','gmic',W+'/a.png','-smooth',','.join(f'{t:g}' for t in LK),'-o',W+'/b.tiff,float'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,env=ENV,check=True)
    return np.ceil(255-np.clip(np.asarray(Image.open(W+'/b.tiff')).astype(float).reshape(x.shape),0,255)-2e-3)
def load(n):
    if n=='ladies': m=np.load('native_art/lp1_ladies.npy').astype(float); m[118:1136,221:]=0; return m[:,:300]
    if n=='tree': m=np.load('native_art/lp1_tree.npy').astype(float); m[158:775,146:]=0; m[775:800,170:]=0; return m[:,:330]
    if n=='man': return np.load('native_art/lp1_man.npy').astype(float)[:166,72:432]
    if n=='cloth': return np.load('native_art/lp1_man.npy').astype(float)[782:943,72:432]
    if n in('body','bodyhalf'):
        m=255-np.asarray(Image.open('../liber-primus__images--full/14.jpg').convert('L')).astype(float); m=m[2990:3600,0:1000]; return m if n=='body' else m[:610,:1000].reshape(305,2,500,2).mean((1,3))
def page(x,p=8/3):  # what the book does to the filtered picture: hard enlargement, JPEG; then collapsed again
    H,Wd=int(x.shape[0]*p),int(x.shape[1]*p); iy=(np.arange(H)/p).astype(int); ix=(np.arange(Wd)/p).astype(int); b=io.BytesIO(); Image.fromarray((255-x[iy][:,ix]).clip(0,255).astype('uint8')).save(b,'JPEG',quality=95); z=255-np.asarray(Image.open(b)).astype(float); s=np.zeros_like(x); k=np.zeros_like(x); np.add.at(s,(iy[:,None],ix[None]),z); np.add.at(k,(iy[:,None],ix[None]),1); return np.round(s/k)
truth=None
if n=='known':
    im=Image.open(S+'/bl/known.png').convert('L'); w,h=im.size; im=im.crop((int(.04*w),int(.06*h),int(.8*w),int(.74*h))); im=im.resize((330,int(330*im.height/im.width)),3); a=255-np.asarray(im).astype(float); truth=np.round(255*np.clip((a-np.percentile(a,30))/(np.percentile(a,99.7)-np.percentile(a,30)),0,1)); TT=float(sys.argv[4]) if len(sys.argv)>4 else 1.1; LK[4]=TT; t=page(smooth(truth) if TT>0 else np.round(N.gaussian_filter(truth,-TT)) if TT<0 else truth); LK[4]=T
else: t=load(n)
hp=lambda m:m-N.gaussian_filter(m,3); c=lambda a,b,k:float(np.corrcoef(a[k],b[k])[0,1]); g2=N.gaussian_filter(t,2); ink=N.gaussian_filter(t,4)>6; X=[]; info=[]
t0=time.time()
for si,s in enumerate((t.copy(),g2.copy(),np.clip(t+1.5*(t-g2),0,255))):
    x=s; r=smooth(x); e0=np.abs(r-t)[ink].mean(); b=(e0,0,x.copy()); i=0
    while time.time()-t0<SEC*(si+1)/3 and i<60:
        i+=1; x=np.clip(x+.8*(t-r),0,255); r=smooth(x); e=np.abs(r-t)[ink].mean(); b=min(b,(e,i,x.copy()),key=lambda v:v[0])
    X.append(b[2]); info.append(f'{e0:.2f}->{b[0]:.2f} ({b[1]} of {i})')
X=np.array(X); m=X.mean(0); sp=X.max(0)-X.min(0); ok=sp<=16; det=ink&ok; txt=f'{n} {t.shape[1]}x{t.shape[0]} T {T}: misfit in inked areas by start {info}; starts agree on {det.sum()/ink.sum():.3f} of inked area; change made: mean {np.abs(m-t)[ink].mean():.1f} levels'
if truth is not None:
    q=lambda k:'none' if k.sum()<20 else f'overall {c(t,truth,k):.3f}->{c(m,truth,k):.3f}, fine detail {c(hp(t),hp(truth),k):.3f}->{c(hp(m),hp(truth),k):.3f}, mean error {np.abs(t-truth)[k].mean():.1f}->{np.abs(m-truth)[k].mean():.1f}'
    txt+=f'\n   against the true answer: where starts agree {q(det)}\n   where they disagree {q(ink&~ok)}'
soft=ink&(g2>8)&(g2<120)&(np.hypot(N.sobel(g2,0),N.sobel(g2,1))<60); gr=lambda a:(a-N.gaussian_filter(a,1))[soft].std()
txt+=f'\n   grain in soft shading (std): page {gr(t):.1f}, undone {gr(m):.1f}'+(f', truth {gr(truth):.1f}; grain undone vs truth r {c(m-N.gaussian_filter(m,1),truth-N.gaussian_filter(truth,1),soft):.3f} (page vs truth {c(t-N.gaussian_filter(t,1),truth-N.gaussian_filter(truth,1),soft):.3f}); control made at T {TT}' if truth is not None else '')
print(txt,flush=True); np.savez_compressed(f'{S}/lp1u_{n}_{T}'+(f'_made{TT}' if truth is not None else '')+'.npz',t=t,m=m,sp=sp,truth=truth if truth is not None else 0)
