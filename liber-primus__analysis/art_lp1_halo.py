"""Did the reversal add halos? Around strong ink (darkness > 100), by distance in native pixels: mean faint darkness and share of marked pixels on the page and after reversal; and the same on the
known-answer control, where the truth is available."""
import os,glob,numpy as np; from PIL import Image; from scipy import ndimage as N
S=os.environ['S']; B=((2,4),(4,7),(7,12),(12,20),(20,40))
def rep(n,arrs,scale,skip=None):
    p=arrs[0][1]; d=N.distance_transform_edt(p<=100)/scale; print(n)
    for nm,a in arrs: print(f'   {nm:9s}',' | '.join(f'{lo}-{hi}px: mean {a[z].mean():.2f}, marked {(a[z]>=1).mean():.2f}, >=6 levels {(a[z]>=6).mean():.3f}' for lo,hi in B for z in [(d>lo)&(d<=hi)&(p<30)]))
    q=arrs[-1][1] if arrs[-1][0]=='reversed' else arrs[1][1]; z=(d>2)&(p<30); print(f'   on paper that was pure white: {((q>=1)&(p==0)&z).sum()/((p==0)&z).sum():.4f} newly marked, {((q>=6)&(p==0)&z).sum()/((p==0)&z).sum():.5f} by 6+; on faintly marked paper mean |change| {np.abs(q-p)[z&(p>0)].mean():.2f}, whitened to 0: {((q==0)&(p>0)&z).sum()/((p>0)&z).sum():.2f}')
for f in sorted(glob.glob(f'{S}/lp1u_known_2.3_made*.npz')):
    v=np.load(f); rep('control '+f.split('_')[-1][:-4]+' (made/undone at 2.3)',[('page',v['t']),('reversed',np.round(v['m'])),('truth',v['truth'])],1)
for i,sc in ((3,3.64),(6,3.81),(13,2.667),(14,1)):
    p=255-np.asarray(Image.open(f'../liber-primus__images--full/{i:02d}.jpg').convert('L')).astype(float); r=255-np.asarray(Image.open(f'results/lp1_reversed/{i:02d}.png')).astype(float); rep(f'image {i}',[('page',p),('reversed',r)],sc)
