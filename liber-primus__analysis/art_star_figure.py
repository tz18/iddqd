"""Figure: real star of image 41 (native pixels, contrast x100) beside G'MIC 'smooth 60,0.1,0.001' (da = 30) on a 3x3 dot and
the same filter at da = 45. Output results/art_star_match.png."""
import numpy as np, subprocess, tempfile, os
from PIL import Image
W=tempfile.mkdtemp(dir=os.environ.get('SCRATCH'))
c=np.round(255-np.load('native_art/dragon41L.npy'))[248:301,13:66]; a=np.full((81,81),255,'uint8'); a[39:42,39:42]=195; Image.fromarray(a).save(W+'/d.png')
o=[c]
for da in (30,45):
    subprocess.run(['gmic',W+'/d.png','smooth',f'60,0.1,0.001,0.6,1.1,0.8,{da}','round','c','0,255','o',f'{W}/{da}.png'],stderr=subprocess.DEVNULL,check=True)
    o.append(255.-np.asarray(Image.open(f'{W}/{da}.png').convert('L'))[14:67,14:67])
g=np.full((53,4),128); t=np.hstack([v for p in o for v in (np.where(p>=1,60,255),g)][:-1]).astype('uint8')
Image.fromarray(t).resize((t.shape[1]*8,t.shape[0]*8),0).save('results/art_star_match.png')
