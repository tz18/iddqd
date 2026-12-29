"""The isolated star of image 41 (native pixels) against real output of G'MIC 'smooth' = CImg blur_anisotropic = GREYCstoration.
Its line-integral step visits directions 0, da, 2da.. ; default da = 30 degrees = 12 rays. Scans angular step, amplitude and
the size/darkness of the dot; score = intersection/union of the pixels that are >=1 level below white."""
import numpy as np, subprocess, tempfile, os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
W=tempfile.mkdtemp(dir=os.environ.get('SCRATCH'))
c=np.round(255-np.load('native_art/dragon41L.npy')); y,x=274,39; P=c[y-26:y+27,x-26:x+27]>=1
yy,xx=np.mgrid[-26:27,-26:27]; m=~((xx>14)&(yy<-6))
Y,X=np.mgrid[-40:41,-40:41]
def dot(sz,dark):
    a=np.full((81,81),255,'uint8'); s=40-sz//2; a[s:s+sz,s:s+sz]=255-dark; f=f'{W}/d{sz}_{dark}.png'
    if not os.path.exists(f): Image.fromarray(a).save(f)
    return f
def run(p):
    sz,dark,amp,da,sh,an,al,si=p; f=f'{W}/'+'_'.join(map(str,p))+'.png'
    subprocess.run(['gmic',dot(sz,dark),'smooth',f'{amp},{sh},{an},{al},{si},0.8,{da}','round','c','0,255','o',f],stderr=subprocess.DEVNULL,timeout=20,env={**os.environ,'OMP_NUM_THREADS':'1'})
    r=255-np.asarray(Image.open(f).convert('L')).astype(int); best=(0,)
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            Q=r[14+dy:67+dy,14+dx:67+dx]>=1; u=((Q|P)&m).sum(); best=max(best,(((Q&P&m).sum()/u) if u else 0,))
    h=r[40,40:]; arm=int(np.max(np.where(r[38:43,40:].max(0)>=1)[0],initial=0)); return best[0],arm,int(r.max()),p
def go(L):
    for q in L: dot(q[0],q[1])   # write inputs before the threads start
    with ThreadPoolExecutor(4) as ex: return list(ex.map(run,L))
print('real star: arm 23 px, 1 level deep (2 at a few pixels), 12 rays from 0 deg')
def show(h,r,k=5): r=sorted(r,key=lambda q:-q[0]); print(h); [print(f'   IoU {q[0]:.3f} arm {q[1]} max depth {q[2]}  (dot px, darkness, amplitude, da, sharpness, anisotropy, alpha, sigma) = {q[3]}') for q in r[:k]]; return r[0]
D=(.7,.3,.6,1.1)
show('G\'MIC defaults except amplitude:',go([(s,d,a,30)+D for s in (3,4) for d in (20,40,80) for a in (60,100,150)]),2)
b=show('edge protection/anisotropy free:',go([(s,d,a,30,sh,an,.6,1.1) for s in (3,4) for d in (20,40) for a in (60,100,130,160) for sh in (0,.1,.3) for an in (.001,.3)]))
p=b[3]; print('angular step, other settings as best:'); [print(f'   da={q[3][3]:5}: IoU {q[0]:.3f}') for q in go([p[:3]+(da,)+p[4:] for da in (15,20,22.5,25,30,36,40,45,60,90)])]
# refinement: dot shape and amplitude (edge protection 0.1), then a pixel-level look at the residue
SH={'3x3':(3,3),'3x4':(3,4),'4x3':(4,3),'4x4':(4,4),'5x5':(5,5),'3x5':(3,5),'5x3':(5,3)}
def dot2(k,dark):
    w,hh=SH[k]; a=np.full((81,81),255,'uint8'); a[40-hh//2:40-hh//2+hh,40-w//2:40-w//2+w]=255-dark; f=f'{W}/s{k}_{dark}.png'
    if not os.path.exists(f): Image.fromarray(a).save(f)
    return f
def run2(p):
    k,dark,amp,da=p; f=f'{W}/r_{k}_{dark}_{amp}_{da}.png'
    subprocess.run(['gmic',dot2(k,dark),'smooth',f'{amp},0.1,0.001,0.6,1.1,0.8,{da}','round','c','0,255','o',f],stderr=subprocess.DEVNULL,timeout=20,env={**os.environ,'OMP_NUM_THREADS':'1'})
    r=255-np.asarray(Image.open(f).convert('L')).astype(int); b=(0,None)
    for T in (1,2,3):
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                Q=r[14+dy:67+dy,14+dx:67+dx]>=T; v=((Q&P&m).sum()/((Q|P)&m).sum()); b=max(b,(v,T,Q.tobytes()),key=lambda q:q[0])
    return b[0],p,b[1],np.frombuffer(b[2],bool).reshape(53,53) if len(b)>2 else None
[dot2(k,d) for k in SH for d in (15,30,60)]
with ThreadPoolExecutor(4) as ex:
    r=sorted(ex.map(run2,[(k,d,a,30) for k in SH for d in (15,30,60) for a in (60,75,90,105,120)]),key=lambda q:-q[0])
    print('refined (dot shape, darkness, amplitude, da):'); [print(f'   IoU {q[0]:.3f} {q[1]} threshold {q[2]}') for q in r[:4]]
    best={}
    for da in (15,20,22.5,25,30,36,40,45,60,90):
        best[da]=max(q[0] for q in ex.map(run2,[(k,d,a,da) for k in ('3x3','4x4','3x5') for d in (30,60) for a in (75,90,105)]))
print('   best IoU by angular step, each refitted:',{k:round(float(v),3) for k,v in best.items()})
print('real star / best model (# both, r real only, m model only)')
for u,v in zip(P[2:-2],r[0][3][2:-2]): print('   '+''.join('#' if a and b else 'r' if a else 'm' if b else '.' for a,b in zip(u[2:-2],v[2:-2])))
