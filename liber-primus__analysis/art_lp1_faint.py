"""Second step after art_lp1_pages.py: near-blank paper (nothing darker than 15 levels within about 3 native pixels) is put back exactly as printed, so the faint halos and stars are not sharpened into dashes. argv: image native-pixel-size"""
import sys,numpy as np; from PIL import Image; from scipy import ndimage as N
i,sc=int(sys.argv[1]),float(sys.argv[2]); f=f'results/lp1_reversed/{i:02d}.png'; p=np.asarray(Image.open(f'../liber-primus__images--full/{i:02d}.jpg').convert('L')); r=np.asarray(Image.open(f)); k=2*int(round(3*sc))+1
faint=N.maximum_filter(255-p,size=k)<=15; o=np.where(faint,p,r); Image.fromarray(o).save(f,optimize=True); print(f'image {i}: {faint.mean():.3f} of the page is near-blank and now as printed; {((o!=r)).mean():.4f} of pixels put back')
