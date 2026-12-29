"""Best recipes of art_mayfly28.py held fixed; one thing changed at a time; scored on the right half only (not used in fitting).
Then a white cut after smoothing (every level reduced by c), and the resulting picture. argv: plate.jpg"""
import sys; P0=sys.argv[1]; sys.argv=['x',P0,'0','0','pre']
from art_mayfly28 import *
B=[]
for s in (1,2,3,4): d=json.load(open(f'{S}/m28_{s}.json')); f=max(d,key=lambda f:d[f][0]); B.append((f,d[f][1]))
PRE=[(f[:-1],step(x0,f[:-1],p)) for f,p in B if f.endswith('S')]; R=~left
av=lambda L:' '.join(f'{v:.3f}' for v in L)+f'  mean {np.mean(L):.3f}'
base=[sc(smooth(x),R) for _,x in PRE]; print('recipes',[f for f,_ in PRE]); print('smoothing at menu defaults:',av(base)); print('no smoothing at all:       ',av([sc(np.ceil(x-2e-3),R) for _,x in PRE])); print('Gaussian blur instead (best of 0.5-3):',av([max(sc(np.ceil(N.gaussian_filter(x,g)-2e-3),R) for g in (.5,.75,1,1.5,2,3)) for _,x in PRE]))
for i,(n,V) in enumerate((('amplitude',(20,40,50,60,70,80,100,150)),('sharpness',(.1,.3,.5,.7,.9,1.2)),('anisotropy',(0,.15,.3,.5,.7,1)),('alpha',(0,.3,.6,1,2)),('sigma',(.5,.8,1.1,1.5,2.5)),('dl',(.4,.8,1.5)),('angle step',(15,20,22.5,25,30,36,45,60,90)))):
    o={}
    for v in V: l=list(LOCK); l[i]=v; o[v]=round(float(np.mean([sc(smooth(x,l),R) for _,x in PRE[:3]])),3)
    print(f'  {n:11s} (default {LOCK[i]}):',o)
print('white cut after smoothing, test score and share of paper marked (page %.2f):'%(y[pap&R]>0).mean())
for cut in range(7):
    M=[np.maximum(smooth(x)-cut,0) for _,x in PRE]; print(f'  minus {cut}: {av([sc(m,R) for m in M])} | paper part {np.mean([parts(m,R)[2] for m in M]):.3f} | marked {np.mean([(m[pap&R]>0).mean() for m in M]):.2f}')
m=smooth(PRE[2][1]); f=lambda q,g:np.clip(255-q*g,0,255)[8:190]; im=np.vstack([np.hstack([f(q,g) for q in (x0,m,y)]) for g in (1,40)]).astype('uint8'); Image.fromarray(im).resize((im.shape[1]*2,im.shape[0]*2),0).save('results/art_mayfly28.png')
