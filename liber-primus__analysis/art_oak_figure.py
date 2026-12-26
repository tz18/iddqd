"""Figure: trunk of image 72 | GIMP 2.5 px hard round brush along a pixel path | GIMP Sobel edge filter. Uses files left in
$SCRATCH/oak by art_oak_brush.py and art_oak_outline.py. Contrast x3.9 (25 % grey shown as black)."""
import os, numpy as np
from PIL import Image
W=os.environ['SCRATCH']+'/oak/'; o=np.pad(np.round(np.load('native_art/oak72.npy')),6)
g=lambda f:np.asarray(Image.open(W+f).convert('L')).astype(float)
b=(255-g('br23.png'))*64/255; s=g('g51.png'); s=(255-s if np.median(s)>127 else s)*64/255
im=np.hstack([np.pad(np.clip(255-m[100:190,68:120]*3.9,0,255),((0,0),(0,3)),constant_values=150) for m in (o,b,s)]).astype('uint8')
Image.fromarray(im).resize((im.shape[1]*8,im.shape[0]*8),0).save('results/art_oak_outline.png')
