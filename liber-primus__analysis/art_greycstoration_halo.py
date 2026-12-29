"""Can one pass of G'MIC 'smooth' (GREYCstoration), run on nothing but the solid ink of a drawing, produce its faint gap + halo?
Input: ink darker than 100 levels below white kept, everything else white. 120 random parameter sets (seed 1) at da = 30;
chosen on the top half, scored on the bottom half, 3-26 px from the ink. Then the same settings with other angular steps.
Controls: distance falloff and difference of Gaussians (results/art_halo_model.txt). argv: drawing name."""
import numpy as np, subprocess, tempfile, os, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from scipy import ndimage as N
W=tempfile.mkdtemp(dir=os.environ.get('SCRATCH')); n=sys.argv[1]
c=np.round(255-np.load(f'native_art/{n}.npy'))[:640]; ink=c>100; Image.fromarray(np.where(ink,255-c,255).astype('uint8')).save(W+'/i.png')
D=N.distance_transform_edt(~ink); h=c.shape[0]//2; z=(D>=3)&(D<=26); up=np.zeros_like(z); up[:h]=1; real=np.minimum(c,40)
def run(p):
    f=W+'/'+'_'.join(map(str,p))+'.png'
    try: subprocess.run(['gmic',W+'/i.png','smooth',','.join(map(str,p[:5]))+f',0.8,{p[5]}']+(['unsharp',f'{p[6]},{p[7]}'] if len(p)>6 else [])+['round','c','0,255','o',f],stderr=subprocess.DEVNULL,timeout=20,env={**os.environ,'OMP_NUM_THREADS':'1'}); m=np.minimum(255.-np.asarray(Image.open(f).convert('L')),40)
    except Exception: return (-1,-1,p,None)
    q=[np.corrcoef(m[z&s],real[z&s])[0,1] if m[z&s].std()>0 else -1 for s in (up,~up)]; os.remove(f); return q[0],q[1],p,m
def go(L):
    with ThreadPoolExecutor(int(sys.argv[2]) if len(sys.argv)>2 else 4) as ex: return list(ex.map(run,L))
g=np.random.default_rng(1); P=[(int(g.choice([20,40,60,80,100,150,200])),float(g.choice([0,.1,.2,.3,.5,.7,.9,1.2])),float(g.choice([0,.1,.3,.6,.9])),float(g.choice([.3,.6,1,1.5,2.5,4])),float(g.choice([.5,1.1,2,3,4])),30) for _ in range(120)]
r=sorted(go(P+[(60,.7,.3,.6,1.1,30)]),key=lambda q:-q[0]); print(n,'(amplitude, sharpness, anisotropy, alpha, sigma, da)')
for q in r[:4]: print(f'   fit r={q[0]:.3f} held-out r={q[1]:.3f} {q[2]}')
d=[q for q in r if q[2]==(60,.7,.3,.6,1.1,30)][0]; print(f'   defaults: fit r={d[0]:.3f} held-out r={d[1]:.3f}')
b=r[0]
Q=[(int(g.choice([20,40,60,100,150])),float(g.choice([0,.1,.3,.7])),float(g.choice([.001,.3,.6])),.6,1.1,30,float(g.choice([2,3,4,6])),float(g.choice([1,2,4,8]))) for _ in range(80)]
b2=sorted(go(Q),key=lambda q:-q[0])[0]; print(f'   smooth then unsharp (radius, amount appended): fit r={b2[0]:.3f} held-out r={b2[1]:.3f} {b2[2]}')
print('   two-stage, other angular steps:',{a:(round(float(q[0]),3),round(float(q[1]),3)) for a,q in zip((15,22.5,30,45,90),go([b2[2][:5]+(a,)+b2[2][6:] for a in (15,22.5,30,45,90)]))})
print('   other angular steps at best settings:',{q[2][5]:(round(float(q[0]),3),round(float(q[1]),3)) for q in go([b[2][:5]+(a,) for a in (10,15,20,22.5,30,36,45,60,90)])})
for nm,m in (('real ',real),('model',b[3])): print(f'   {nm} mean darkness at 1..26 px from ink:',' '.join(f'{m[(D>=k)&(D<k+1)].mean():.1f}' for k in range(1,27)))
if os.environ.get('PNG'): Image.fromarray(np.hstack([np.clip(255-20*v,0,255) for v in (real,b[3])]).astype('uint8')).save(os.environ['PNG'])
