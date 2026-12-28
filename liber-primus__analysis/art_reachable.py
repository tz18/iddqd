"""Source-free test: for given smoothing settings, can ANY input picture produce the page art? Residual correction, 40 steps; what stays
unexplained is reported over the insect and over faint marks (page <= 8 levels). Same number of steps for every setting. A setting that merely
blurs less explains more trivially, so settings are only comparable within one row: angle (same blur) is the fair test. Control: the remake,
made with known settings. argv: plate.jpg job"""
import sys; P0,job=sys.argv[1:3]; sys.argv=['x',P0,'0','0','pre']
from art_mayfly28 import *
b=max((v[0],s) for s in (1,2,3,4) for f,v in json.load(open(f'{S}/fin_{s}.json')).items() if f=='LGS'); p=json.load(open(f'{S}/fin_{b[1]}.json'))['LGS'][1]; pre=step(x0,'LG',p)
faint=lambda t:A.Z&(t<=8)&(N.maximum_filter(t,25)>0)
def rest(t,l,n=40):
    x=t.astype(float).copy(); B=None
    for i in range(n):
        r=smooth(x,l); e=np.abs(r-t); v=(e[A.Z].mean(),e[faint(t)].mean(),(r!=t)[faint(t)].mean())
        if B is None or v[0]<B[0][0]: B=(v,x.copy())
        x=np.clip(x+.6*(t-r),0,255)
    return B
L={'angle':[(f'step {a}',[60,.7,.3,.6,2.2,.8,a]) for a in (15,22.5,30,36,45,60)],'sigma':[(f'tensor smoothness {q}',[60,.7,.3,.6,q,.8,30]) for q in (.6,1.1,1.6,2.2,3,4)],'angle11':[(f'step {a}, tensor smoothness 1.1',[60,.7,.3,.6,1.1,.8,a]) for a in (15,22.5,30,36,45,60)]}
if job=='control': K=[(f'CONTROL remake (made with 30): step {a}',[60,.7,.3,.6,p['T'][0],.8,a]) for a in (15,22.5,30,36,45,60)]; t=smooth(pre,K[2][1])
else: K=L[job]; t=y
for n,l in K:
    v,x=rest(t,l); print(f'{n:44s} unexplained: all {v[0]:.2f}, faint marks {v[1]:.3f} levels, faint pixels wrong {v[2]:.1%}',flush=True)
    if job!='control': np.save(f'{S}/reach_{n.replace(" ","_").replace(",","")}.npy',x)
