"""Search for the recipe source insect -> page art. argv: plate.jpg shard seconds. Families (steps in order; U = unsharp,
S = G'MIC smooth, G = Gaussian blur, L = levels: gain and white cut): L, UL, GL, GUL, SL, USL, SUL, USUL. Random settings; chosen on the left
half, scored on the right half. Score = mean of correlations of sqrt(darkness), on the whole insect and off the solid ink."""
import numpy as np, subprocess, sys, os, tempfile, time, json
from PIL import Image
from scipy import ndimage as N
W=tempfile.mkdtemp(dir=os.environ.get('SCRATCH')); _,mir,s,sy,a,tx,ty,k=np.load('native_art/mayfly_param.npy')
y=np.round(255-np.load('native_art/dragon41L.npy'))[:215]; H,Wd=y.shape; yy,xx=np.mgrid[:H,:Wd]
g=np.asarray(Image.open(sys.argv[1]).convert('L')).astype(float); x0=255-N.map_coordinates(g,[100+(yy-86-ty)/sy,381-(xx-121-tx)/s],order=1,cval=255)
x0[38:62,112:130]=0; yb=yy>192; x0[yb&(np.abs(xx-120)>16)]=0   # label and neighbour removed
Z=(yy<188)&~((yy>36)&(yy<64)&(xx>110)&(xx<132)); far=Z&(N.distance_transform_edt(y<=100)>3); left=xx<120; t=np.sqrt(y)
def sm(x,p):
    Image.fromarray((255-x).astype('float32')).save(W+'/a.tiff')
    subprocess.run(['gmic',W+'/a.tiff','smooth',','.join(f'{v:g}' for v in p),'o',W+'/b.tiff,float'],stderr=subprocess.DEVNULL,check=True,timeout=10,env={**os.environ,'OMP_NUM_THREADS':'1'})
    return np.clip(255-np.asarray(Image.open(W+'/b.tiff')).astype(float).reshape(x.shape),0,255)
def us(x,r,q): return np.clip(x+q*(x-N.gaussian_filter(x,r)),0,255)
def run(fam,p):
    x=x0; nu=0
    for c in fam:
        if c=='U': x=us(x,p['r'+str(nu)],p['q'+str(nu)]); nu+=1
        elif c=='G': x=N.gaussian_filter(x,p['g'])
        elif c=='S': x=sm(x,p['s'])
        else: x=np.clip((x-p['w'])*p['k'],0,255)
    return np.ceil(x-2e-3)
def sc(m,side):
    m=np.sqrt(m); o=[]
    for q in (Z&side,far&side):
        o.append(float(np.corrcoef(m[q],t[q])[0,1]) if m[q].std()>0 else 0)
    return o
FAM=['L','UL','GL','GUL','SL','USL','SUL','USUL']
def draw(r):
    return dict(r0=float(r.choice([1,2,3,5,8,12])),q0=float(r.choice([.5,1,2,4,8])),r1=float(r.choice([1,2,3,5,8,12])),q1=float(r.choice([.5,1,2,4,8])),g=float(r.choice([.7,1,1.5,2,3])),
      s=[float(r.choice([20,40,60,100,150,200])),float(r.choice([0,.1,.3,.5,.7,.9])),float(r.choice([.001,.3,.6,.9,1])),float(r.choice([.3,.6,1,2,3])),float(r.choice([.5,1.1,2,4])),.8,30],w=float(r.choice([0,1,3,8,15,30])),k=float(r.choice([1,1.5,2,3,5])))
if __name__=='__main__':
    r=np.random.default_rng(int(sys.argv[2])); T=time.time(); out=[]; i=0
    while time.time()-T<float(sys.argv[3]):
        f=FAM[i%8]; i+=1; p=draw(r); m=run(f,p); A,B=sc(m,left),sc(m,~left); out.append((sum(A)/2,sum(B)/2,B[0],B[1],f,p))
    json.dump(out,open(f"{os.environ['SCRATCH']}/rec{sys.argv[2]}.json",'w'))
