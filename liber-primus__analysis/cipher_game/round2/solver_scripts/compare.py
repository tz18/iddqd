from load import *
from stats import S
import numpy as np, random
from scipy import stats as st
random.seed(1)
a=S(CT); nw=a['words']
keys=['dbl_all','dbl_in','dbl_gap','chi2','meanGP','F','ioc','wlmean','lag1','final','firstw','wpc_m','oneword','sp_rate','lag5in','lag5gap','wl2','wl3','wl7+','lag2in']
def vec(o):
    return dict(dbl_all=o['dbl_all'],dbl_in=o['dbl_in'],dbl_gap=o['dbl_gap'],chi2=o['chi2'],meanGP=o['meanGP'],F=o['F'],ioc=o['ioc'],
      wlmean=o['wlmean'],lag1=o['lag1'],final=o['final'],firstw=o['firstw'],wpc_m=o['wpc'][0],oneword=o['oneword'],
      sp_rate=o['short_prime'][0]/max(1,o['short_prime'][1]),lag5in=o['lag5_in'][2],lag5gap=o['lag5_gap'][2],
      wl2=o['wl'][1],wl3=o['wl'][2],**{'wl7+':sum(o['wl'][6:])},lag2in=o['lag_in'][1][0])
blocks=[]
cw=np.cumsum([len(c) for c in UC])
for t in range(400):
    s=random.randrange(len(UC)); acc=[]; j=s; n=0
    while n<nw:
        acc.append(UC[j%len(UC)]); n+=len(UC[j%len(UC)]); j+=1
    blocks.append(vec(S(acc)))
va=vec(a)
print('%-8s %9s %9s %9s %6s %5s'%('stat','R2','blk_mean','blk_sd','z','pct'))
for k in keys:
    xs=np.array([b[k] for b in blocks],float); m,s=np.nanmean(xs),np.nanstd(xs)
    print('%-8s %9.4f %9.4f %9.4f %6.2f %5.1f'%(k,va[k],m,s,(va[k]-m)/s if s else 0,100*np.mean(xs<va[k])))
# binomial / chi2 p-values
print('chi2 p', st.chi2.sf(a['chi2'],28))
print('dbl_in binom p (vs .0063)', st.binomtest(int(round(a['dbl_in']*1597)),1597,.0063).pvalue, 'vs 1/29', st.binomtest(17,1597+603,1/29).pvalue)
print('lag5in vs .049', st.binomtest(6,164,.049).pvalue)
print('short prime 2/19 vs 1/3', st.binomtest(2,19,1/3).pvalue, 'vs .15',st.binomtest(2,19,.15).pvalue)
