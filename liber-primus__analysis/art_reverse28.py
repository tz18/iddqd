"""Undo the smoothing with the final 2014 recipe by residual correction, scored against the source and against the contrast-boosted, slightly
blurred source that the recipe feeds into the filter. Also a sanity check: the same inversion on the remake itself. argv: plate.jpg step"""
import sys; P0,st=sys.argv[1],float(sys.argv[2]); sys.argv=['x',P0,'0','0','pre']
from art_mayfly28 import *
b=max((v[0],s) for s in (1,2,3,4) for f,v in json.load(open(f'{S}/fin_{s}.json')).items() if f=='LGS'); p=json.load(open(f'{S}/fin_{b[1]}.json'))['LGS'][1]; lk=LOCK[:4]+[p['T'][0]]+LOCK[5:]
pre=step(x0,'LG',p); boost=step(x0,'L',p); z=N.binary_dilation(x0>=12,iterations=4)&A.Z; F=lambda x:smooth(x,lk); T=time.time()
def undo(t):
    x=t.astype(float).copy(); r=F(x); b_=(np.abs(r-t)[z].mean(),0,x.copy()); e0=b_[0]; i=0
    while time.time()-T<undo.end and i<80:
        i+=1; x=np.clip(x+st*(t-r),0,255); r=F(x); e=np.abs(r-t)[z].mean()
        if e<b_[0]: b_=(e,i,x.copy())
    return e0,b_
s=lambda a,t:f'{c(a,t,z):.3f}/{c(hp(a),hp(t),z):.3f}'
for n,t,e in (('page',y,25),('remake (known answer)',F(pre),50)):
    undo.end=e; e0,(e1,i,x)=undo(t); print(f'step {st} {n}: misfit {e0:.2f} -> {e1:.2f} (iteration {i}); overall/detail r with source {s(t,x0)} -> {s(x,x0)}; with boosted source {s(t,boost)} -> {s(x,boost)}; with filter input {s(t,pre)} -> {s(x,pre)}')
    if n=='page': np.save(f'{S}/rev28_{st}.npy',x)
