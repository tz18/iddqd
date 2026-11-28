from load import *
import numpy as np
for name,cl in [('R2',CT),('UNS',UC)]:
    W=words(cl); F=flat(cl); wid=[k for k,w in enumerate(W) for _ in w]
    # only within clause
    cid=[ci for ci,c in enumerate(cl) for w in c for _ in w]
    print(name)
    for L in range(1,9):
        row=[]
        for g in range(0,4):
            e=m=0
            for i in range(len(F)-L):
                if cid[i]!=cid[i+L]: continue
                if wid[i+L]-wid[i]==g: m+=1; e+=F[i]==F[i+L]
            row.append('%5.2f%%(%d)'%(100*e/m if m else 0,m))
        print(' L',L,' '.join(row))
