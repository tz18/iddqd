"""Are the left and right halves of LP1's symmetric drawings really mirror copies? Page pixels against the mirrored page, best axis, by horizontal band (outside the text panel). argv: image"""
import sys,os,numpy as np; from PIL import Image; from scipy import ndimage as N
S=os.environ['S']; i=int(sys.argv[1]); a=255-np.asarray(Image.open(f'../liber-primus__images--full/{i:02d}.jpg').convert('L')).astype(float); inner=560 if i<14 and i not in(6,7,8,9) else 1200
c=lambda x,y:float(np.corrcoef(x.ravel(),y.ravel())[0,1]) if x.std()>0 and y.std()>0 else 0; f=N.gaussian_filter(a,1.5); r=[]
for k in range(2380,2420):
    x=np.arange(max(0,k-2399),inner); r.append((c(f[::5][:,x],f[::5][:,k-x]),k))
q,k=max(r); x=np.arange(max(0,k-2399),inner); L,R=f[:,x],f[:,k-x]; d=np.abs(L-R); lab,n=N.label(N.binary_opening(d>60,np.ones((5,5)))); sz=N.sum(d>0,lab,range(1,n+1)); ob=N.find_objects(lab)
print(f'image {i}: axis {k/2}, r {q:.4f}; by band of 400 rows',[round(c(L[y:y+400],R[y:y+400]),3) for y in range(0,3600,400)],f'; pixels differing by more than 60 levels {(d>60).mean():.4f}; clear differences (blobs) {n}, largest at (row,col,area)',[(ob[j][0].start,ob[j][1].start+int(x[0]),int(sz[j])) for j in np.argsort(sz)[::-1][:6]])
