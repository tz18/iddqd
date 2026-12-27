"""Figures: results/art_mayfly28.png (left remake, right page; normal and contrast x40; the source plate itself is not shown) and
results/art_star_defaults.png (page star | menu defaults, 30 degrees | 45 degrees; speck 4 levels dark beside a black block).
Also checks the public recipe with the installed modern G'MIC. Needs $SCRATCH/fin_*.json|npy from art_mayfly28_final.py."""
import sys; P0=sys.argv[1]; sys.argv=['x',P0,'0','0','pre']
from art_mayfly28 import *
b=max((v[0],s,f) for s in (1,2,3,4) for f,v in json.load(open(f'{S}/fin_{s}.json')).items()); m=np.load(f'{S}/fin_{b[1]}.npy'); f=lambda q,g:np.pad(np.clip(255-q*g,0,255)[8:190],((0,3),(0,3)),constant_values=128)
im=np.vstack([np.hstack([f(q,g) for q in (m,y)]) for g in (1,40)]).astype('uint8'); Image.fromarray(im).resize((im.shape[1]*2,im.shape[0]*2),0).save('results/art_mayfly28.png')
c=np.round(255-np.load('native_art/dragon41L.npy')).astype(int)[248:301,13:66]; Y,X=np.mgrid[-26:27,-26:27]; k=~((X>14)&(Y<-6))
z=np.zeros((200,200)); z[10:40,20:180]=255; z[119:122,99:102]=4; Image.fromarray((255-z).astype('uint8')).save(W+'/dot.png'); L=[c]
for da in (30,45):
    q=smooth(z,LOCK[:6]+[da])[94:147,74:127]; L.append(q); print('2014 G\'MIC, defaults, step',da,'overlap %.3f'%max(((Q>0)&(c>0)&k).sum()/(((Q>0)|(c>0))&k).sum() for i in(-1,0,1) for j in(-1,0,1) for Q in [np.roll(q,(i,j),(0,1))]))
subprocess.run(['gmic',W+'/dot.png','smooth','60,0.7,0.3,0.6,1.1,0.8,30','fill',"'floor(i)'",'o',W+'/star.png'],stderr=subprocess.DEVNULL); q=255-np.asarray(Image.open(W+'/star.png').convert('L')).astype(int)[94:147,74:127]
print('modern G\'MIC command line: overlap %.3f, centre depth %d'%(max(((Q>0)&(c>0)&k).sum()/(((Q>0)|(c>0))&k).sum() for i in(-1,0,1) for j in(-1,0,1) for Q in [np.roll(q,(i,j),(0,1))]),q[24:29,24:29].max()))
im=np.hstack([np.pad(np.clip(255-q*110,0,255),((0,0),(0,4)),constant_values=128) for q in L]).astype('uint8'); Image.fromarray(im).resize((im.shape[1]*8,im.shape[0]*8),0).save('results/art_star_defaults.png')
