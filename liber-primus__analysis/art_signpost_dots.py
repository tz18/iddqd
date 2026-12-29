"""The three free dots of image 39 alone: thresholded dots (rays removed) -> blur 0.9, smoothing T 2.3 as chosen in art_signpost_undo.py -> do ring and rays return?
Scored 2-18 px from the dots, away from the post. Controls: predictions swapped between dots, rotated 15 deg, and distance alone. argv: plate"""
import sys; A_=list(sys.argv); sys.argv=['x',A_[1],'0','0']
exec(open('art_order_exact.py').read().split("if __name__=='__main__'")[0])
a=np.pad((255-np.load('native_art/cross39.npy').astype(float)).round().clip(0,255),20); b=a>128; l,k=N.label(b); s=N.sum(b,l,range(1,k+1)); big=np.isin(l,1+np.nonzero(s>s.max()*.02)[0]); far=N.distance_transform_edt(~big)
ids=[i+1 for i in range(k) if 12<=s[i]<=200 and far[l==i+1].min()>28]; print('free dots:',len(ids),'sizes',[int(s[i-1]) for i in ids])
x=np.round(N.gaussian_filter(np.where(b,255.,0),.9)); D0=np.isin(l,ids); d=N.distance_transform_edt(~D0); dn=N.distance_transform_edt(~(b&~D0)); Z=(d>=2)&(d<=18)&(dn>20); fa=np.minimum(a,25)
def P(T_,da=30): return np.minimum(smooth(x,LOCK[:4]+[T_]+LOCK[5:6]+[da]),25)
def bas(v): 
    o=np.zeros_like(v); r=np.ceil(d)
    for i in range(1,20): q=(r==i)&Z; o[q]=v[q].mean() if q.any() else 0
    return o
m=P(2.3); print('mean darkness by distance 1-18: page  ',' '.join('%.1f'%fa[(np.ceil(d)==i)&(dn>20)].mean() for i in range(1,19))); print('                                 remake',' '.join('%.1f'%m[(np.ceil(d)==i)&(dn>20)].mean() for i in range(1,19)))
print('r %.3f; rays beyond distance alone %.3f'%(c(m,fa,Z),c(m-bas(m),fa-bas(fa),Z)))
C_=[N.center_of_mass(l==i) for i in ids]; W=20; cut=lambda v,p:N.map_coordinates(v,np.mgrid[-W:W+1,-W:W+1].astype(float)+np.array(p)[:,None,None],order=1); rm,rf=m-bas(m),fa-bas(fa); yy_,xx_=np.mgrid[-W:W+1,-W:W+1]; ring=(np.hypot(yy_,xx_)>5)&(np.hypot(yy_,xx_)<17)
print('each dot with its own prediction:',[round(c(cut(rm,p),cut(rf,p),ring),3) for p in C_],'| with another dot\'s:',[round(c(cut(rm,p),cut(rf,q),ring),3) for p in C_ for q in C_ if p!=q],'| own, rotated 15 deg:',[round(c(N.rotate(cut(rm,p),15,reshape=False,order=1),cut(rf,p),ring),3) for p in C_])
print('other settings, rays beyond distance: T',{T_:round((lambda q:c(q-bas(q),rf,Z))(P(T_)),3) for T_ in(.8,1.1,1.6,2.3,3)},'angle step',{da:round((lambda q:c(q-bas(q),rf,Z))(P(2.3,da)),3) for da in(15,22.5,30,36,45,60,90)})
