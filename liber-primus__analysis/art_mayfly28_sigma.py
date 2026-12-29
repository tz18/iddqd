"""Tensor smoothness (sigma) and gradient smoothness (alpha), other settings at menu defaults: do star and mayfly agree? Star: speck beside
the insect as in art_star_context.py. Mayfly: fixed recipes of art_mayfly28.py, right half. Then other settings and angle at the
best sigma. argv: plate.jpg part(star|fly|rest)"""
import sys; P0,part=sys.argv[1:3]; sys.argv=['x',P0,'0','0','pre']
if part=='star':
    src=open('art_star_context.py').read(); src=src[:src.index("show('ALL MENU")].replace("P0=sys.argv[1];","").replace("sys.argv=['x',P0,'0','0']",""); exec(src)
    for al in (0,.6,1.5,3):
        L=[(si,(base,d,z,[60,.7,.3,al,si,.8,30])) for si in (.6,1.1,1.5,2,2.5,3,4,6) for d,z in ((4,3),(7,3),(12,3),(7,4))]; r=list(ex.map(one,[l[1] for l in L])); b={}
        for l,v in zip(L,r): b[l[0]]=max(b.get(l[0],(0,)),v)
        print(f'star  alpha {al}: overlap by sigma',{k:v[0] for k,v in b.items()})
else:
    from art_mayfly28 import *
    B=[]
    for s in (3,2): d=json.load(open(f'{S}/m28_{s}.json')); f=max(d,key=lambda f:d[f][0]); B.append((f,d[f][1]))
    PRE=[step(x0,f[:-1],p) for f,p in B]; R=~left; t=lambda l:round(float(np.mean([sc(smooth(x,l),R) for x in PRE])),3)
    if part=='fly':
        for al in (0,.6,1.5,3): print(f'mayfly alpha {al}: score by sigma',{si:t([60,.7,.3,al,si,.8,30]) for si in (.6,1.1,1.5,2,2.5,3,4,6,10)})
    else:
        l0=[60,.7,.3,.6,3,.8,30]
        for i,(n,V) in enumerate((('amplitude',(30,45,60,80,100,150)),('sharpness',(.3,.5,.7,.9,1.2)),('anisotropy',(0,.15,.3,.5,.7,.9)))): print(f'mayfly at sigma 3, {n}:',{v:t(l0[:i]+[v]+l0[i+1:]) for v in V})
        print('mayfly at sigma 3, angle step:',{v:t(l0[:6]+[v]) for v in (15,20,22.5,25,30,36,45,60,90)})
        m=smooth(PRE[0],l0); print('parts (insect, detail, paper):',np.round(parts(m,R),3),'marked paper',(m[pap&R]>0).mean().round(2),'page',(y[pap&R]>0).mean().round(2))
        f=lambda q,g:np.clip(255-q*g,0,255)[8:190]; im=np.vstack([np.hstack([f(q,g) for q in (x0,m,y)]) for g in (1,40)]).astype('uint8'); Image.fromarray(im).resize((im.shape[1]*2,im.shape[0]*2),0).save('results/art_mayfly28.png')
