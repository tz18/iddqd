"""Halo-only recipe search from the real source: zone = paper of the source 3-30 px from its insect. argv: plate da seed seconds.
Families S, SU, US, USU, USUS without white cut, output truncated. Score = rank correlation of the marks in the zone (left half fits,
right half tests). Reports the darkness profile and saves the best output."""
import sys,time,os,json
import art_recipe_search as A
import numpy as np
from scipy import ndimage as N
from scipy.stats import rankdata
da=float(sys.argv[2]); r=np.random.default_rng(int(sys.argv[3])); sec=float(sys.argv[4])
A.x0=np.where(A.x0<6,0,A.x0)            # paper cleaned, as an editor would; specks below 6 levels removed
D=N.distance_transform_edt(A.x0<12); D=N.distance_transform_edt(~(A.x0>=12)); z=(D>=3)&(D<=30)&A.Z
def q(m,side):
    k=z&side; return float(np.corrcoef(rankdata(m[k]),rankdata(A.y[k]))[0,1]) if m[k].std()>0 else 0
best={}; n=0; T=time.time()
def mut(p):
    p=json.loads(json.dumps(p))
    for k in ('r0','q0','r1','q1'):
        if r.random()<.4: p[k]=float(np.clip(p[k]*np.exp(r.normal(0,.4)),.3,40))
    for j,h in enumerate((600,2,1,8,8)):
        if r.random()<.4: p['s'][j]=float(np.clip(p['s'][j]*np.exp(r.normal(0,.4))+(r.normal(0,.05) if j in(1,2) else 0),.001,h))
    return p
while time.time()-T<sec:
    f=('S','SU','US','USU','USUS')[n%5]; n+=1; b=best.get(f); p=A.draw(r) if b is None or time.time()-T<sec*.35 else mut(b[1]); p['s'][6]=da; p['w']=0;p['k']=1
    m=A.run(f,p); v=q(m,A.left)
    if b is None or v>b[0]: best[f]=(v,p,q(m,~A.left),m)
f=max(best,key=lambda k:best[k][0]); v,p,h,m=best[f]
print(f'da={da:g} seed {sys.argv[3]} n={n}: '+', '.join(f'{k} fit {b[0]:.2f}/test {b[2]:.2f}' for k,b in best.items()))
pr=lambda u:' '.join(f'{(u[z&(D>=k)&(D<k+2)]>=1).mean():.2f}' for k in range(3,30,2))
if da==30: print('   best',f,{k:np.round(p[k],2).tolist() for k in ('r0','q0','r1','q1','s')}); print('   share marked by distance 3,5..29: recipe',pr(m)); print('                                     page  ',pr(A.y)); np.save(os.environ['SCRATCH']+'/halo_best.npy',m)
