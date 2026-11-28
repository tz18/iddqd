from load import *
import numpy as np
from collections import Counter
from scipy import stats as st
isprime = set(PR)
def S(cl):
    W = words(cl); F = flat(cl); n = len(F); o = {}
    o['runes']=n; o['words']=len(W); o['clauses']=len(cl)
    din = sum(w[i]==w[i+1] for w in W for i in range(len(w)-1)); nin = sum(len(w)-1 for w in W)
    # across gaps within clause stream (continuous)
    dg=0; ng=0
    for a,b in zip(W,W[1:]): ng+=1; dg+= a[-1]==b[0]
    o['dbl_all']=(din+dg)/(nin+ng); o['dbl_in']=din/nin; o['dbl_gap']=dg/ng
    pos=Counter()
    for w in W:
        for i in range(len(w)-1):
            if w[i]==w[i+1]:
                pos['first' if i==0 else ('last' if i==len(w)-2 else 'mid')]+=1
    o['dbl_pos']=dict(pos)
    cnt=np.bincount(F,minlength=29); o['chi2']=st.chisquare(cnt)[0]
    o['meanGP']=np.mean([VAL[c] for c in F]); o['F']=cnt[0]/n
    o['ioc']=sum(x*(x-1) for x in cnt)/(n*(n-1))*29
    L=[len(w) for w in W]; lc=Counter(min(l,10) for l in L)
    o['wl']=[round(lc[k]/len(L),3) for k in range(1,11)]; o['wlmean']=np.mean(L)
    o['lag1']=np.corrcoef(L[:-1],L[1:])[0,1]
    o['final']=np.mean([len(c[-1]) for c in cl]); o['firstw']=np.mean([len(c[0]) for c in cl])
    e5=sum(w[i]==w[i+5] for w in W for i in range(len(w)-5)); n5=sum(max(0,len(w)-5) for w in W)
    o['lag5_in']=(e5,n5, e5/max(n5,1))
    # lag 5 across gaps on continuous stream
    pos_w=[]; 
    for wi,w in enumerate(W): pos_w+= [wi]*len(w)
    e=nn=0
    for i in range(n-5):
        if pos_w[i]!=pos_w[i+5]: nn+=1; e+=F[i]==F[i+5]
    o['lag5_gap']=(e,nn,e/nn)
    sh=[c for c in cl if len(flat([c]))<=31]
    o['short_prime']=(sum(sum(VAL[x] for x in flat([c])) in isprime for c in sh), len(sh))
    wpc=[len(c) for c in cl]; o['wpc']=(np.mean(wpc),np.std(wpc)); o['oneword']=sum(x==1 for x in wpc)
    # lag rates in-word 1..8
    o['lag_in']=[]
    for Lg in range(1,9):
        e=sum(w[i]==w[i+Lg] for w in W for i in range(len(w)-Lg)); m=sum(max(0,len(w)-Lg) for w in W)
        o['lag_in'].append((round(e/max(m,1)*100,2),m))
    # exact repeats
    return o
if __name__=='__main__':
    a=S(CT); b=S(UC)
    for k in a: print(k, '| R2:', a[k], '| UNS:', b[k])
