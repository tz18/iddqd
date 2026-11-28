from load import *
import numpy as np
from scipy import stats as st
rng=np.random.default_rng(2)
W=words(CT)
# doublet positions expected given word lengths
exp=np.zeros(3)
for w in W:
    L=len(w)
    for i in range(L-1): exp[0 if i==0 else (2 if i==L-2 else 1)]+=1
obs=np.array([9,4,4]); print('dbl pos obs first/mid/last',obs,'expected share',np.round(exp/exp.sum(),3),'chi2 p',st.chisquare(obs,exp/exp.sum()*obs.sum())[1])
# periodic: max grouped IoC over P=1..100 vs shuffles
def gioc(x,g):
    tot=pairs=0
    for v in np.unique(g):
        c=np.bincount(x[g==v],minlength=29); m=c.sum(); tot+=(c*(c-1)).sum(); pairs+=m*(m-1)
    return tot/pairs*29
F=np.array(flat(CT)); d=np.r_[F[0],(F[1:]-F[:-1])%29]
idx=np.arange(len(F))
for name,x in (('raw',F),('autokey-removed',d)):
    v=[gioc(x,idx%P) for P in range(1,101)]; mx=max(v); Pm=1+int(np.argmax(v))
    nul=[]
    for t in range(30):
        y=rng.permutation(x); nul.append(max(gioc(y,idx%P) for P in range(1,101)))
    print(name,'max IoC %.3f at P=%d; shuffled max mean %.3f sd %.3f; frac>=obs %.2f'%(mx,Pm,np.mean(nul),np.std(nul),np.mean(np.array(nul)>=mx)))
# chi2 per clause halves: frequency drift?
h=len(F)//2
print('first/second half chi2 homogeneity p', st.chi2_contingency(np.vstack([np.bincount(F[:h],minlength=29),np.bincount(F[h:],minlength=29)]))[1])
# word-length lag1 corr null for English-like ordering: sd under shuffle
L=np.array([len(w) for w in W]); r0=np.corrcoef(L[:-1],L[1:])[0,1]
sh=[np.corrcoef(*(lambda y:(y[:-1],y[1:]))(rng.permutation(L)))[0,1] for _ in range(2000)]
print('lag1 %.3f shuffle sd %.3f'%(r0,np.std(sh)))
# clause-final word length vs other words
fin=[len(c[-1]) for c in CT]; oth=[len(w) for c in CT for w in c[:-1]]
print('final mean %.2f other %.2f MW p %.3f'%(np.mean(fin),np.mean(oth),st.mannwhitneyu(fin,oth)[1]))
