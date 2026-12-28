"""Gap-and-line round the signposts against the mayfly's faint halo. (1) darkness by distance from the solid shape, native pixels. (2) can the G'MIC smoothing
make a gap and a line from a plain silhouette, with or without faint paper specks/texture? (3) what survives: clipped share, pixels with tone. argv: plate"""
import sys; P0=sys.argv[1]; sys.argv=['x',P0,'0','0']
exec(open('art_order_exact.py').read().split("if __name__=='__main__'")[0]); z=np.load(S+'/post.npz'); A=z['A']; C=255-np.load('native_art/cross39.npy').astype(float)
def body(a,th,n): 
    o=N.binary_opening(a>th,np.ones((n,n))); l,k=N.label(o); s=N.sum(o,l,range(1,k+1)); return np.isin(l,1+np.nonzero(s>s.max()*.02)[0])
def prof(a,b,mx=16,mask=None):
    d=N.distance_transform_edt(~b); d2=np.ceil(d).astype(int); ok=np.ones(a.shape,bool) if mask is None else mask; return [float(a[(d2==i)&ok].mean()) for i in range(1,mx+1)]
f=lambda v:' '.join('%5.1f'%q for q in v)
print('(1) mean darkness 1..16 px outside the solid shape'); pr={}
for n,a,b in (('signpost 17',A,body(A,128,11)),('signpost 39',C,body(C,128,13)),('mayfly 41',y,N.binary_opening(y>40,np.ones((3,3))))):
    m_=np.ones(a.shape,bool)
    if n[0]=='m': m_[:14]=0; m_[60:]=0   # antennae, away from the veined wings
    pr[n]=prof(a,b,16,m_); q=pr[n]; i=int(np.argmin(q[:9])); j=i+int(np.argmax(q[i:])); print(f'  {n:12s}',f(q),f'| gap at {i+1} px, line/halo peak at {j+1} px')
print('(2) silhouette of 17 through the chain (blur, smoothing at T): darkness 1..16 px outside'); sil=body(A,128,11)*255.; rg=np.random.default_rng(0); Pn=np.pad(sil,10)
def ringing(q_): 
    import io; t_=io.BytesIO(); Image.fromarray((255-np.clip(N.gaussian_filter(sil,.7),0,255)).astype('uint8')).save(t_,'JPEG',quality=q_); return 255-np.asarray(Image.open(t_).convert('L')).astype(float)
tests={'plain, blur 1':N.gaussian_filter(sil,1),'grey body (150), blur 1':N.gaussian_filter(sil*150/255,1),'faint paper texture':np.clip(N.gaussian_filter(sil,1)+N.gaussian_filter(rg.random(sil.shape)*12,.6)-3,0,255),'JPEG q50 ringing':ringing(50),'JPEG q75 ringing':ringing(75)}
b=sil>0
for n,x in tests.items():
    for T_ in (1.1,2.3): m=smooth(x,LOCK[:4]+[T_]+LOCK[5:]); q=prof(m,b); print(f'  {n:26s} T {T_}: input {f(prof(x,b)[:8])} -> {f(q)}')
U=N.gaussian_filter(sil,1)
for r,a in ((3,2),(5,2),(8,2)): x=np.clip(U+30+a*((U+30)-N.gaussian_filter(U+30,r)),0,255); print(f'  grey paper + unsharp r{r} x{a}     -> {f(prof(x,b))}')
for r in (3,5,8):   # difference of gaussians / local contrast on grey paper: paper near the shape lighter, farther darker
    x=np.clip((U+30-N.gaussian_filter(U+30,r))*2+60,0,255); i=smooth(x,LOCK[:4]+[2.3]+LOCK[5:]); print(f'  local contrast r{r} then smoothing  -> {f(prof(i,b))}')
print('(3) signpost 17: clipped to black %.2f, pure white %.2f, still carrying tone %.3f of all pixels'%((A>=253).mean(),(A<=0).mean(),((A>2)&(A<253)).mean())); print('    mayfly 41: %.2f, %.2f, %.3f'%((y>=253).mean(),(y<=0).mean(),((y>2)&(y<253)).mean()))
