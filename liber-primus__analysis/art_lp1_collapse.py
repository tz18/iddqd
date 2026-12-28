"""Undo hard-edged enlargement of any number of steps: merge neighbouring page columns (rows) that are the same picture column. A step counts as 'no change' when its mean change is far below
the typical one. Checks: gap between the two groups, regularity of the kept count, and how well re-enlarging gives the page back. argv: drawing; writes $SCRATCH/lp1c_<name>.npy"""
import sys,os,numpy as np; from PIL import Image
S=os.environ['S']; n=sys.argv[1]; P={'tree':(4,),'man':(6,),'ladies':(13,),'body':(14,)}[n]; a=255-np.asarray(Image.open(f'../liber-primus__images--full/{P[0]:02d}.jpg').convert('L')).astype(float)
w={'tree':(slice(0,3600),slice(0,560)),'man':(slice(0,560),slice(280,2200)),'ladies':(slice(0,3600),slice(0,560)),'body':(slice(2980,3600),slice(0,2400))}[n]
def edges(ax,ink):
    b=a[w] if ax==0 else a[w]; d=np.abs(np.diff(b,axis=ax)); q=(d*(d>3)).sum(1-ax)/(np.abs(np.diff(b,axis=1-ax)).sum(1-ax)[1:]*.5+np.abs(np.diff(b,axis=1-ax)).sum(1-ax)[:-1]*.5+50); return q
out={}
for ax,k in ((1,'columns'),(0,'rows')):
    q=edges(ax,0); lo=np.log10(q+1e-3); h,e=np.histogram(lo,30); 
    ts=np.linspace(np.percentile(lo,3),np.percentile(lo,97),200); v=[((lo<t).mean()*(lo>=t).mean()*(lo[lo<t].mean()-lo[lo>=t].mean())**2,t) for t in ts if (lo<t).any() and (lo>=t).any()]; s_,t=max(v)
    ed=lo>=t; runs=np.diff(np.nonzero(np.r_[True,ed,True])[0]); out[k]=ed
    print(f'{n} {k}: separation {s_/lo.var():.2f} of variance, {ed.sum()+1} distinct of {len(ed)+1} -> page scale {(ed.sum()+1)/(len(ed)+1):.4f} (page would be {(ed.sum()+1)/(len(ed)+1)*(2400 if ax==1 else 3600):.0f}); run lengths',dict(zip(*[x.tolist() for x in np.unique(runs,return_counts=True)])),'| histogram',h.tolist())
