"""Local refinement of the recipe families of art_recipe_search.py. argv: plate.jpg family da seconds. Same split. Prints score,
settings, and mean darkness by distance from solid ink (halo check, capped at 40); saves the output for the figure."""
import sys, json, glob, copy, time
import art_recipe_search as A
import numpy as np, os
from scipy import ndimage as N
fam,da,sec=sys.argv[2],float(sys.argv[3]),float(sys.argv[4]); S=os.environ['SCRATCH']
R=[q for f in glob.glob(S+'/rec[1-4].json') for q in json.load(open(f)) if q[4]==fam]; R.sort(key=lambda q:-q[0]); r=np.random.default_rng(5)
P=[copy.deepcopy(q[5]) for q in R[:4]]
for p in P: p['s'][6]=da
f=lambda p:(sum(A.sc(A.run(fam,p),A.left))/2)
C=[[f(p),p] for p in P]; T=time.time(); hi=[1000,2,1,8,8,.8,da]
while time.time()-T<sec:
    i=int(r.integers(len(C))) if time.time()-T<sec*.5 else int(np.argmax([c[0] for c in C])); q=copy.deepcopy(C[i][1])
    for kk in q:
        if kk=='s':
            for j in range(5):
                if r.random()<.4: q['s'][j]=float(np.clip(q['s'][j]*np.exp(r.normal(0,.35))+(r.normal(0,.05) if j in(1,2) else 0),.001,hi[j]))
        elif r.random()<.4: q[kk]=float(np.clip(q[kk]*np.exp(r.normal(0,.3))+(r.normal(0,1) if kk=='w' else 0),0 if kk=='w' else .1,60))
    v=f(q)
    if v>C[i][0]: C[i]=[v,q]
v,p=max(C,key=lambda c:c[0]); m=A.run(fam,p); B=A.sc(m,~A.left); D=N.distance_transform_edt(A.y<=100)
used={k:([round(z,3) for z in w] if k=='s' else round(w,2)) for k,w in p.items() if (k=='s' and 'S' in fam) or k in 'wk' or (k=='g' and 'G' in fam) or (k[0] in 'rq' and int(k[1])<fam.count('U'))}
print(f'{fam:4s} da={da:g}: fit {v:.3f} held-out {sum(B)/2:.3f} (all {B[0]:.3f}, faint {B[1]:.3f}) {used}')
pr=lambda u:' '.join(f'{np.minimum(u,40)[(D>=k)&(D<k+1)&A.Z].mean():.1f}' for k in range(1,27))
print('     recipe:',pr(m)); np.save(f'{S}/out_{fam}_{da:g}.npy',m)
if fam=='USL' and da==30: print('     page  :',pr(A.y))
