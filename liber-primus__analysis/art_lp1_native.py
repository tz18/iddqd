"""LP1's four filtered drawings (tree 3-4, bearded man 6-9, ladies 10-13, lying figure 14-16): how much was each enlarged with hard-edged pixels? For every scale and offset, the
share of all column (row) changes that falls on the predicted pixel edges, against the share of columns that are edges (lift). argv: drawing; writes native pixels to $SCRATCH/lp1_<name>.npy"""
import sys,os,numpy as np; from PIL import Image
S=os.environ['S']; n=sys.argv[1]; P={'tree':(3,4),'man':(6,7,8,9),'ladies':(10,11,12,13),'body':(14,15,16)}[n]
A=[255-np.asarray(Image.open(f'../liber-primus__images--full/{i:02d}.jpg').convert('L')).astype(float) for i in P]
box={'tree':(0,3600,0,560),'man':(0,520,100,2300),'ladies':(0,3600,0,560),'body':(2950,3600,0,2400)}[n]; r=[]
B=[a[box[0]:box[1],box[2]:box[3]] for a in A]; print(n,'pages',P,'same drawing: r with first page',[round(float(np.corrcoef(B[0].ravel(),b.ravel())[0,1]),4) for b in B[1:]])
def scan(a,ax,off,L):
    q=np.minimum(np.abs(np.diff(a,axis=ax)),60).sum(1-ax); pos=np.arange(off+1,off+1+len(q)); tot=q.sum(); out=[]
    for N_ in range(int(L/6.2),int(L/1.25)+1):
        for ph in (0,.25,.5,.75):
            e=np.floor(pos*N_/L+ph)!=np.floor((pos-1)*N_/L+ph); s=q[e].sum()/tot; out.append(((s-e.mean())/(1-e.mean()),N_,ph,round(s,3),round(e.mean(),3)))
    return sorted(out,reverse=True)[:3]
for i,b in zip(P,B): print(' image',i,'columns',[(round(t[0],3),t[1],t[2],t[3]) for t in scan(b,1,box[2],2400)],'rows',[(round(t[0],3),t[1],t[2],t[3]) for t in scan(b,0,box[0],3600)])

G={'tree':(1740,2610),'man':(1771,2657),'ladies':(1500,2250),'body':(2400,3600)}[n]; M=np.minimum.reduce(A) if n!='ladies' else np.minimum.reduce(A)  # common part of the pages: text goes, art stays
def cen(N_,L): return np.minimum((np.floor((np.arange(N_)+.5)*L/N_)).astype(int),L-1)
def best(a,N_,L,ax):  # offset of the sampling points that leaves the enlarged copy closest to the page
    r=[]
    for ph in np.arange(-1,1.01,.25):
        k=np.clip(np.floor((np.arange(N_)+.5+ph*.5)*L/N_).astype(int),0,L-1); b=np.take(a,k,ax); back=np.clip(np.floor(np.arange(L)*N_/L-ph*.5+.25).astype(int),0,N_-1); r.append((np.abs(np.take(b,back,ax)-a).mean(),ph,k))
    return min(r,key=lambda t:t[0])
ex,_,kx=best(M,G[0],2400,1); ey,_,ky=best(M,G[1],3600,0); m=M[ky][:,kx]; m[m<=0]=0; np.save(f'{S}/lp1_{n}.npy',m.astype('uint8'))
print(f' first grid {G[0]}x{G[1]}: lost by sampling, mean error {ex:.3f} across, {ey:.3f} down (page mean darkness {M.mean():.2f})')
def scan2(a,ax):
    q=np.minimum(np.abs(np.diff(a,axis=ax)),60).sum(1-ax); L=a.shape[ax]; pos=np.arange(1,len(q)+1); o=[]
    for N_ in range(int(L*.12),int(L*.93)):
        for ph in (0,.25,.5,.75): e=np.floor(pos*N_/L+ph)!=np.floor((pos-1)*N_/L+ph); o.append((round(float((q[e].sum()/q.sum()-e.mean())/(1-e.mean())),3),N_,ph))
    return sorted(o,reverse=True)[:4]
g=m[:, :int(560*G[0]/2400)] if n in('tree','ladies') else m[:int(520*G[1]/3600),int(250*G[0]/2400):int(1900*G[0]/2400)] if n=='man' else m[2950:]
print(' second grid inside it (lift, count, offset): across',scan2(g,1),'of',g.shape[1],'| down',scan2(g,0),'of',g.shape[0])
