"""Off-white specks (values 240-254 on a 255 background) that sit far from any ink: JPEG ringing stays within the 8x8/16x16
block of an edge, so pixels >16 px from anything darker than 240 are in the source image, not compression. Clusters them
per page (images 00-74) and reports size, position, distance to nearest ink. Not cryptographic: about the artwork."""
import numpy as np, sys
from PIL import Image
from scipy import ndimage
rows = []
for im in range(75):
    a = np.asarray(Image.open(f'../liber-primus__images--full/{im:02d}.jpg').convert('L')).astype(int)
    ink = a < 240; dist = ndimage.distance_transform_edt(~ink)
    off = (a >= 240) & (a <= 254) & (dist > 16)
    lab, n = ndimage.label(ndimage.binary_dilation(off, iterations=3))
    for k, sl in enumerate(ndimage.find_objects(lab), 1):
        m = (lab[sl] == k) & off[sl]; npx = int(m.sum())
        if npx < 15: continue
        ys, xs = np.where(m); cy, cx = sl[0].start + ys.mean(), sl[1].start + xs.mean()
        rows.append((im, int(cx), int(cy), sl[1].stop - sl[1].start, sl[0].stop - sl[0].start, npx, int(a[sl][m].min()), float(dist[sl][m].min())))
print(f'{"img":>3s} {"x":>5s} {"y":>5s} {"w":>4s} {"h":>4s} {"px":>5s} {"min val":>7s} {"ink dist":>8s}')
for r in rows: print(f'{r[0]:3d} {r[1]:5d} {r[2]:5d} {r[3]:4d} {r[4]:4d} {r[5]:5d} {r[6]:7d} {r[7]:8.0f}')
from collections import Counter
print('\nclusters per image:', dict(Counter(r[0] for r in rows)))
