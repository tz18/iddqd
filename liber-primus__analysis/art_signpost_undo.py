"""Undo test on the signposts. Estimate of the picture before the smoothing = page with everything lighter than a cut removed (rays gone, tones above it kept or made black).
Then G'MIC smoothing: do the removed faint marks come back in the right places? Scored only on pixels that were blanked, >=2 px from ink, r of
capped darkness. Settings chosen on the top half, reported on the bottom. Controls: same prediction shifted; other angle steps. argv: plate 17|39 shard"""
import sys; A_=list(sys.argv); sys.argv=['x',A_[1],'0','0']
exec(open('art_order_exact.py').read().split("if __name__=='__main__'")[0]); w=A_[2]; sh=int(A_[3])
a=(255-np.load('native_art/%s.npy'%('crossL17' if w=='17' else 'cross39')).astype(float)).round(); a=np.pad(np.clip(a,0,255),20); H2=np.arange(a.shape[0])[:,None]*np.ones(a.shape[1])<a.shape[0]/2 if w=='17' else np.arange(a.shape[1])[None]*np.ones((a.shape[0],1))<a.shape[1]/2
fa=np.minimum(a,25); R=[]
def zone(x): d=N.distance_transform_edt(x==0); return (d>=2)&(d<=20)
for cut in ((40,),(80,),(128,),(180,))[sh]:
    l,k=N.label(a>cut); z_=N.sum(a>cut,l,range(1,k+1)); keep=np.isin(l,1+np.nonzero(z_>=4)[0])
    for how in ('keep tones','black'):
        x0_=np.where(keep,a if how=='keep tones' else 255.,0)
        for bl in (0,.5,.9):
            x=np.round(N.gaussian_filter(x0_,bl)) if bl else x0_; Z=zone(x0_)
            for T_ in (.5,.8,1.1,1.6,2.3):
                m=np.minimum(smooth(x,LOCK[:4]+[T_]+LOCK[5:]),25); R.append((c(m,fa,Z&H2),cut,how,bl,T_,c(m,fa,Z&~H2)))
R.sort(key=lambda v:-v[0]); v=R[0]; x0_=np.where((lambda l_:np.isin(l_[0],1+np.nonzero(N.sum(a>v[1],l_[0],range(1,l_[1]+1))>=4)[0]))(N.label(a>v[1])),a if v[2]=='keep tones' else 255.,0); x=np.round(N.gaussian_filter(x0_,v[3])) if v[3] else x0_; Z=zone(x0_)
def ang(da): return np.minimum(smooth(x,LOCK[:4]+[v[4],.8,da]),25)
m=ang(30); d=N.distance_transform_edt(x0_==0); base=np.zeros_like(m)
for i in range(1,24): q=(np.ceil(d)==i)&Z; base[q]=fa[q].mean() if q.any() else 0   # what distance from ink alone predicts
res=lambda q:c(m*0+q-0,fa-base,Z&~H2); mb=np.zeros_like(m)
for i in range(1,24): q=(np.ceil(d)==i)&Z; mb[q]=m[q].mean() if q.any() else 0
sfts=[c(np.roll(m,(i,j),(0,1)),fa,Z&~H2) for i in(-9,0,9) for j in(-9,0,9) if (i,j)!=(0,0)]
print(f'{w}: cut {v[1]} {v[2]} blur {v[3]} T {v[4]}: r fit {v[0]:.3f} test {v[5]:.3f} | distance from ink alone {c(base,fa,Z&~H2):.3f}, beyond distance {c(m-mb,fa-base,Z&~H2):.3f}, shifted max {max(sfts):.3f} | other angle steps',{k:round(c(ang(k),fa,Z&~H2),3) for k in(15,22.5,36,45,60,90)},f'| faint marks removed {int((fa[Z]>0).sum())} px, mean {fa[Z].mean():.2f}, remade mean {m[Z].mean():.2f}')
np.savez(f'{S}/un_{w}_{sh}.npz',a=a,x=x0_,m=smooth(x,LOCK[:4]+[v[4]]+LOCK[5:]),s=v[0])
