"""Did JPEG specks around the source insect seed the page's extra rays and halo texture? argv: plate.jpg part
where: fixed final recipe with/without the source's specks (darkness 3-40, > 2.5 px from ink) added at several strengths; the CHANGE the specks
cause is correlated with what the page has and the speck-free remake lacks (both high-passed, blank paper only). Controls: the same specks
shifted by 6-20 px in 8 directions, or mirrored left-right. search N: speck strength/threshold free in the recipe, fit left, test right."""
import sys; P0,part=sys.argv[1:3]; sys.argv=['x',P0,'0','0','pre']+sys.argv[3:]
from art_mayfly28 import *
b=max((v[0],s,f) for s in (1,2,3,4) for f,v in json.load(open(f'{S}/fin_{s}.json')).items() if f=='LGS'); P=json.load(open(f'{S}/fin_{b[1]}.json'))['LGS'][1]
lk=LOCK[:4]+[P['T'][0]]+LOCK[5:]; pre=step(x0,'LG',P); near=N.distance_transform_edt(~N.binary_opening(x0>=14,np.ones((2,2))))
sp=np.where((near>2.5)&A.Z&(x0>=3)&(x0<=40),x0,0.); test=(near>4)&(near<=26)&A.Z
def rem(s,k,w=3,l=lk): return smooth(np.clip(np.maximum(pre,np.where(s>=w,s*k,0)),0,255),l)
H=lambda m:(lambda v:v-N.gaussian_filter(v,3))(np.minimum(m,8.))
if part=='where':
    r0=rem(sp*0,1); print('speck pixels',int((sp>0).sum()),'| marked paper: page %.2f, remake %.2f'%((y[test]>0).mean(),(r0[test]>0).mean())); D0=H(y)-H(r0)
    print('page darkness at speck pixels %.2f, on other paper at the same distances %.2f'%(y[test&(sp>0)].mean(),np.mean([y[test&(sp==0)&(np.round(near)==q)].mean() for q in range(5,27)])))
    sh=[(int(round(d*np.sin(t))),int(round(d*np.cos(t)))) for d in (6,10,15,20) for t in np.arange(8)*np.pi/4]
    for k in (1,3,8):
        f=lambda s:c(H(rem(np.where((near>2.5)&A.Z,s,0),k))-H(r0),D0,test)
        t=f(sp); C=[f(np.roll(sp,q,(0,1))) for q in sh]; print(f'  strength x{k}: true positions r {t:+.3f} | shifted: mean {np.mean(C):+.3f}, sd {np.std(C):.3f}, max {max(C):+.3f} | mirrored {f(sp[:,::-1]):+.3f} | z {(t-np.mean(C))/np.std(C):.1f}')
else:
    seed,sec,ctl=int(sys.argv[5]),float(sys.argv[6]),sys.argv[7]; rg=np.random.default_rng(seed); T=time.time(); R=~left
    Q=sp if ctl=='true' else np.where((near>2.5)&A.Z,np.roll(sp,(9,-9),(0,1)),0); best=(-1,); n=0
    p0=dict(k=2.,w=5.,cut=P['L0'][0],gain=P['L0'][1],gam=P['L0'][2],g=P['G0'][0],t=P['T'][0])
    def go(p):
        z=step(x0,'LG',{'L0':[p['cut'],p['gain'],p['gam']],'G0':[p['g']]}); z=np.maximum(z,np.where(Q>=p['w'],(Q-p['w']+1)*p['k'],0)); return smooth(np.clip(z,0,255),LOCK[:4]+[p['t']]+LOCK[5:])
    while time.time()-T<sec:
        q=dict(best[1] if n else p0)
        if n:
            for u_ in q:
                if rg.random()<.5: q[u_]=float(np.clip(q[u_]*np.exp(rg.normal(0,.25)),.05,120))
        s=sc(go(q),left); n+=1
        if s>best[0]: best=(s,q)
    m=go(best[1]); q=parts(m,R); print(f'{ctl:7s} seed {seed} ({n} runs) fit {best[0]:.3f} test {np.mean(q):.3f} (insect {q[0]:.2f} detail {q[1]:.2f} paper {q[2]:.2f}) marked {(m[pap&R]>0).mean():.2f}',{a:round(v,2) for a,v in best[1].items()}); np.save(f'{S}/speck_{ctl}{seed}.npy',m)
