"""Recipe-free ceiling: gradient-boosted trees / forest predict sqrt(page) from the plate patch around each pixel (9x9, blurs, best remakes), trained on one half,
tested on the other. known = same learner when the 'page' is a remake with a known recipe (what the method can reach). argv: plate"""
import sys; A_=list(sys.argv); sys.argv=['x',A_[1],'0','0']
exec(open('art_order_exact.py').read().split("if __name__=='__main__'")[0]); from sklearn.ensemble import ExtraTreesRegressor as ET
rm=np.load(S+'/tl_pre_unsharp.npy'); rk=np.load(S+'/tl_base_LGS.npy'); k=(Q.ins|pap); k[:14]=0; r4=4
def feats(withrm):
    F=[np.roll(np.sqrt(X),(i,j),(0,1)) for i in range(-r4,r4+1) for j in range(-r4,r4+1)]+[N.gaussian_filter(lev(X),s) for s in (.7,1,1.5,2,3,5,8)]+[N.gaussian_filter(X,s) for s in (1,2,4,8)]
    if withrm: F+=[np.roll(np.sqrt(q),(i,j),(0,1)) for q in (rm,) for i in range(-2,3) for j in range(-2,3)]
    return np.stack(F,-1)
lev=lambda x:255*np.clip((x-40)*4/255,0,1)**2
def dots2(a,side):
    o=np.full((h,w),-1.); r,c_=np.mgrid[:h,:w]; r=r+12; c_=c_-15; g=(r<H)&(c_>=0)&(c_<W_); o[g]=a[r[g],c_[g]]; v=np.zeros((h,w),bool); v[g]=(side&k)[r[g],c_[g]]; P=o>=t; q=v&~B&(np.arange(h)[:,None]<178); u=(P&E&q).sum(); return u/(E&q).sum(),u/(P&q).sum()
gap=np.abs(xx-120)>5
for n,T_,wr in (('page from plate',y,False),('page from plate + best remake',y,True),('known remake from plate',rk,False)):
    F=feats(wr); o=[]
    for side in (left,~left):
        m=np.zeros_like(y,float); tr=k&~side&gap; M_=ET(80,min_samples_leaf=3,max_features=.35,n_jobs=4,random_state=0).fit(F[tr],np.sqrt(T_[tr])); te=k&side; m[te]=np.round(np.maximum(M_.predict(F[te]),0)**2); z_=te&Q.ins; d_=dots2(m,side) if T_ is y else (np.nan,)*2; o.append((c(np.sqrt(m),np.sqrt(T_),z_),c(hp(np.sqrt(m)),hp(np.sqrt(T_)),z_),*d_))
    o=np.array(o).mean(0); print(f'{n:30s} insect {o[0]:.3f} detail {o[1]:.3f} dots {o[2]:.3f}/{o[3]:.3f}',flush=True)
d=dots2(y,np.ones_like(left)); print('image 41 itself                dots %.3f/%.3f'%d); d=dots2(rm,np.ones_like(left)); print('best recipe, same area         dots %.3f/%.3f'%d)
