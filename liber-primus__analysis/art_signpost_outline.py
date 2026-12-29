"""Are the signposts' outlines made by the smoothing? Input = filled solid shape only (no outline). Chain: blur, G'MIC smoothing (menu defaults except tensor smoothness T),
strong contrast, optional second smoothing. Compared with the page 2-14 px outside the shape. Controls: a constant-distance line drawn round the
shape (best gap/width: what a 'stroke' tool gives) and the prediction from the shape turned by 180 deg. Fitted on the top half, tested on the bottom. argv: plate shard which"""
import sys; A_=list(sys.argv); sys.argv=['x',A_[1],'0','0']
exec(open('art_order_exact.py').read().split("if __name__=='__main__'")[0]); sh=int(A_[2]); w17=A_[3]=='17'
a=np.load(S+'/post.npz')['A'] if w17 else 255-np.load('native_art/cross39.npy').astype(float); n=11 if w17 else 13
o=N.binary_opening(a>128,np.ones((n,n))); l,k=N.label(o); s=N.sum(o,l,range(1,k+1)); b=np.isin(l,1+np.nonzero(s>s.max()*.02)[0]); b=N.binary_fill_holes(b); a=np.pad(a,14); b=np.pad(b,14)
d=N.distance_transform_edt(~b); Z=(d>=2)&(d<=14); top=np.arange(a.shape[0])[:,None]*np.ones(a.shape[1])<a.shape[0]/2 
def con(m,p): return 255*np.clip((m-p[0])*p[1]/255,0,1)
def best(m,h):  # contrast fitted on half h
    r=(9e9,)
    for lo in (0,1,2,3,5,8,12,20):
        for g in (2,4,7,12,20,35,60): e=np.abs(con(m,(lo,g))-a)[Z&h].mean(); r=min(r,(e,lo,g))
    return r
R=[]; 
for bl in ((.3,.6,1.,1.6)[sh],):
    for T_ in (.3,.5,.7,.9,1.1,1.4,1.8):
        for amp in (255,110):
            m=smooth(N.gaussian_filter(b*float(amp),bl),LOCK[:4]+[T_]+LOCK[5:]); r=best(m,top); q=con(m,r[1:]); R.append((r[0],bl,T_,amp,r[1],r[2],np.abs(q-a)[Z&~top].mean(),c(q,a,Z&~top)))
            if amp==255: 
                m2=smooth(q*(d>0)+b*255.,LOCK[:4]+[T_]+LOCK[5:]); R.append((best(m2,top)[0],bl,T_,'2x',*best(m2,top)[1:],np.abs(con(m2,best(m2,top)[1:])-a)[Z&~top].mean(),c(con(m2,best(m2,top)[1:]),a,Z&~top)))
R.sort(key=lambda v:v[0]); 
for v in R[:3]: print(f'{A_[3]} blur {v[1]} T {v[2]} input {v[3]}: contrast cut {v[4]} gain {v[5]} | error fit {v[0]:.1f} test {v[6]:.1f} | r on test half {v[7]:.3f}',flush=True)
v=R[0]; amp=255 if v[3]=='2x' else v[3]; m=smooth(N.gaussian_filter(b*float(amp),v[1]),LOCK[:4]+[v[2]]+LOCK[5:]); 
if sh==2:
    r=min((np.abs(np.where((d>g0)&(d<=g0+w_),lv,0)-a)[Z&top].mean(),g0,w_,lv) for g0 in np.arange(1,9,.5) for w_ in np.arange(1,8,.5) for lv in (120,200,255)); q=np.where((d>r[1])&(d<=r[1]+r[2]),r[3],0.); print(f'{A_[3]} control, line at constant distance (gap {r[1]}, width {r[2]}, darkness {r[3]}): error test {np.abs(q-a)[Z&~top].mean():.1f}, r {c(q,a,Z&~top):.3f}; blank paper: error {a[Z&~top].mean():.1f}')
q=con(m,best(m,top)[1:]); np.save(f'{S}/ol_{A_[3]}_{sh}.npy',np.where(b,255,q)); np.save(f'{S}/ol_{A_[3]}_a.npy',a); print(f'   score {v[0]:.2f} shard {sh}')
