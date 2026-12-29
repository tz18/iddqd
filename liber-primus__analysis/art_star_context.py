"""Star of image 41 with an insect in the same picture. A 3x3 speck is placed at the star's real position beside the source mayfly
(paper whitened below 20) and G'MIC 1.5.7.1 smooth is run; overlap with the real star as in art_star_depth.py. argv: plate.jpg"""
import sys; P0=sys.argv[1]; sys.argv=['x',P0,'0','0']
from art_mayfly28 import *
from concurrent.futures import ThreadPoolExecutor
c=np.round(255-np.load('native_art/dragon41L.npy')).astype(int); R=c[248:301,13:66]; Y,X=np.mgrid[-26:27,-26:27]; m=~((X>14)&(Y<-6))
base=np.zeros((420,227)); base[:190]=np.where(x0[:190]<20,0,x0[:190]).clip(0,255); alone=np.zeros_like(base); block=alone.copy(); block[60:120,100:130]=255
def one(a):
    b,d,sz,p=a; z=b.copy(); z[274-sz//2:274-sz//2+sz,39-sz//2:39-sz//2+sz]=d; t=f'{W}/{os.urandom(5).hex()}'; Image.fromarray(np.round(255-z).astype('uint8')).save(t+'.png')
    subprocess.run([S+'/g28.sh','gmic',t+'.png','-smooth',','.join(f'{q:g}' for q in p),'-o',t+'.tiff,float'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,env=ENV); r=np.ceil(255-np.asarray(Image.open(t+'.tiff')).astype(float).reshape(z.shape)-2e-3).astype(int)
    return max((round(float(((Q>0)&(R>0)&m).sum()/(((Q>0)|(R>0))&m).sum()),3),round(float((Q==R)[m].mean()),3),int(Q[24:29,24:29].max())) for i in range(-2,3) for j in range(-2,3) for Q in [r[248+i:301+i,13+j:66+j]])
ex=ThreadPoolExecutor(4); D7=[60,.7,.3,.6,1.1,.8,30]
def show(t,L): print(t); [print('  ',n,'overlap %.3f identical %.3f centre depth %d'%v) for n,v in zip([l[0] for l in L],ex.map(one,[l[1] for l in L]))]
show('ALL MENU DEFAULTS (sharpness 0.7), 3x3 speck:',[(f'{n}, speck {d} levels dark',(b,d,3,D7)) for n,b in (('speck alone',alone),('with insect',base),('with a black block',block)) for d in (1,2,4,10,30,100)])
show('with insect, speck 2, sharpness varied:',[(f'{s:.1f}',(base,2,3,[60,s]+D7[2:])) for s in (0,.1,.3,.5,.7,.9,1.2,2)])
show('with insect, defaults, angular step varied:',[(str(a),(base,2,3,D7[:6]+[a])) for a in (15,20,22.5,25,30,36,45,60)])
show('with insect, defaults, speck darkness:',[(f'{sz} px, {d} levels',(base,d,sz,D7)) for sz in (2,3,4) for d in (3,5,6,7,8,9,12)])
show('with insect, defaults, speck size:',[(f'{z} px',(base,2,z,D7)) for z in (1,2,3,4,5)])
show('with insect, defaults, amplitude varied:',[(str(a),(base,2,3,[a]+D7[1:])) for a in (40,50,55,60,65,70,80,100)])
