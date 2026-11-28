from load import *
import numpy as np
sol=[r for r in R if r.get('p') is not None]
ws=[]; last=None
for r in sol:
    if r['word']!=last: ws.append([]); last=r['word']
    ws[-1].append(r['p'])
SL=[len(w) for w in ws]
W=words(CT); CL=[len(w) for w in W]
# longest common runs of word lengths
best=[]
for i in range(len(CL)):
    for j in range(len(SL)):
        k=0
        while i+k<len(CL) and j+k<len(SL) and CL[i+k]==SL[j+k]: k+=1
        if k>=6: best.append((k,i,j))
best.sort(reverse=True); print(best[:15])
for k,i,j in best[:8]:
    print(k,i,' '.join(''.join(LAT[x] for x in w) for w in ws[j:j+k]))
# null: shuffle CL
import random; random.seed(0); mx=[]
for t in range(20):
    C=CL[:]; random.shuffle(C); m=0
    for i in range(len(C)):
        for j in range(len(SL)):
            k=0
            while i+k<len(C) and j+k<len(SL) and C[i+k]==SL[j+k]: k+=1
            m=max(m,k)
    mx.append(m)
print('null max run', mx)
