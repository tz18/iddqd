"""Exact native pixels of LP1's enlarged drawings: scale and offset fitted per axis so that re-enlarging gives the page back. Writes native_art/lp1_<name>.npy (darkness) and .png"""
import os,numpy as np; from PIL import Image
for n,pg,ws,hs,bx in (('ladies',13,range(896,905),range(1346,1355),(0,3600,0,640)),('tree',4,range(650,670),range(978,1002),(0,3600,0,640)),('man',6,range(620,641),range(934,956),(0,3600,260,1650))):
    a=255-np.asarray(Image.open(f'../liber-primus__images--full/{pg:02d}.jpg').convert('L')).astype(float); r_=[]
    for ax,Ns,L in ((1,ws,2400),(0,hs,3600)):
        z=a[:560] if (n=='man' and ax==1) else a[:,bx[2]:bx[3]] if ax==0 else a[:,:]; 
        if n!='man' and ax==1: z=np.r_[a[:640],a[3050:]]
        if n=='man' and ax==0: z=a[:600,bx[2]:bx[3]]
        q=(np.minimum(np.abs(np.diff(z,axis=ax)),60)).sum(1-ax); o=0; pos=np.arange(1,len(q)+1); v=[]
        for N_ in Ns:
            for ph in np.arange(0,1,.1): e=np.floor(pos*N_/L+ph)!=np.floor((pos-1)*N_/L+ph); v.append((q[e].sum()/q.sum(),N_,ph))
        r_.append(max(v))
    (sx,W,px),(sy,H,py)=r_; ix=np.floor(np.arange(2400)*W/2400+px).astype(int); iy=np.floor(np.arange(3600)*H/3600+py).astype(int); W2,H2=ix[-1]+1,iy[-1]+1
    s=np.zeros((H2,W2)); k=np.zeros((H2,W2)); np.add.at(s,(iy[:,None],ix[None]),a); np.add.at(k,(iy[:,None],ix[None]),1); m=s/k; back=m[iy][:,ix]; z=np.s_[bx[0]:(560 if n=='man' else bx[1]),bx[2]:bx[3]]
    print(f'{n}: page {pg}, grid {W}x{H} ({W/6:.0f} dpi), {sx:.3f}/{sy:.3f} of all changes fall on the grid edges; re-enlarged against page: mean error {np.abs(back-a)[z].mean():.2f}, within 3 levels {(np.abs(back-a)[z]<=3).mean():.3f}'); np.save(f'native_art/lp1_{n}.npy',m.round().astype('uint8')); Image.fromarray((255-m).round().astype('uint8')).save(f'native_art/lp1_{n}.png')
