"""Untouched plate pixels at (111,141), levels first (and in set B also blurred 0.9 px), then GIMP 2.8.10's own filters, as candidates for the missing step before the G'MIC smoothing. argv: plate"""
import sys, subprocess; P0=sys.argv[1]; sys.argv=['x',P0,'0','0']
exec(open('art_order_exact.py').read().split("if __name__=='__main__'")[0])
W=S+'/pre2/'; LV=255*np.clip((X-44)*3.5/255,0,1)**1.3
for nm,v in (('A',LV),('B',N.gaussian_filter(LV,.9))): Image.fromarray(np.round(255-v).clip(0,255).astype('uint8')).convert('RGB').save(W+f'src{nm}.png')
C={'none':''}
for r in (3,8,20,40):
    for b in (.1,.3,.6): C[f'cartoon_r{r}_b{b}']=f'(plug-in-cartoon 1 i d {r} {b})'
    for s_,b,q in ((.5,.2,.2),(.8,.4,.1),(.8,.2,.5),(1,.6,.2)): C[f'photocopy_r{r}_s{s_}_b{b}_w{q}']=f'(plug-in-photocopy 1 i d {r} {s_} {b} {q})'
for r in (3,10,30): C[f'softglow_r{r}']=f'(plug-in-softglow 1 i d {r} 0.75 0.85)'
for a,b in ((3,1),(5,1),(10,1),(20,2)): C[f'dog_{a}_{b}']=f'(plug-in-dog 1 i d {a} {b} 1 1)'
for n in (1,2): C[f'erode{n}']='(plug-in-erode 1 i d 0 0 1.0 7 0 255)'*n; C[f'dilate{n}']='(plug-in-dilate 1 i d 0 0 1.0 7 0 255)'*n
for r in (3,5,8): C[f'oilify{r}']=f'(plug-in-oilify 1 i d {r} 0)'
for r,m in ((3,30),(5,50),(8,80),(5,120)): C[f'selgauss_{r}_{m}']=f'(plug-in-sel-gauss 1 i d {r} {m})'
for r,a in ((1,2),(5,.5),(5,2),(30,1)): C[f'unsharp_{r}_{a}']=f'(plug-in-unsharp-mask 1 i d {r} {a} 0)'
for p in (50,90): C[f'sharpen{p}']=f'(plug-in-sharpen 1 i d {p})'
for r in (1,3): C[f'despeckle{r}']=f'(plug-in-despeckle 1 i d {r} 0 7 248)'
for f in (0,1,2): C[f'nlfilt{f}']=f'(plug-in-nlfilt 1 i d 0.5 0.8 {f})'
C['retinex']='(plug-in-retinex 1 i d 16 3 0 1.2)'; C['spread2']='(plug-in-spread 1 i d 2 2)'; C['spread4']='(plug-in-spread 1 i d 4 4)'; C['antialias']='(plug-in-antialias 1 i d)'; C['stretch']='(gimp-levels-stretch d)'; C['equalize']='(gimp-equalize d 0)'
K=[a+'_'+k for a in 'AB' for k in C]; P=[]
for q in range(4):
    s='\n'.join(f'(let* ((i (car (gimp-file-load 1 "{W}src{k[0]}.png" "x"))) (d (car (gimp-image-get-active-drawable i)))) {C[k[2:]]} (file-png-save 1 i d "{W}{k}.png" "x" 0 1 0 0 0 0 0) (gimp-image-delete i))' for k in K[q::4])+'\n(gimp-quit 0)\n'
    open(f'{W}b{q}.scm','w').write(s); P.append(subprocess.Popen(['timeout','60',S+'/g28.sh','gimp-2.8','-i','-b','-'],stdin=open(f'{W}b{q}.scm'),stdout=open(f'{W}l{q}','w'),stderr=subprocess.STDOUT,env={**os.environ,'GD':f'{S}/gcfg_t{q}'}))
[p.wait() for p in P]; G=[k for k in K if os.path.exists(W+k+'.png')]; REF_=np.asarray(Image.open(W+f'src{nm}.png').convert('L')).astype(int)
print(len(G),'of',len(K),'made; missing:',[k for k in K if k not in G]); json.dump(G,open(W+'list.json','w'))
