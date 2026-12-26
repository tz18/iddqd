"""How was the outline of image 72 drawn? The trunk/limb body enclosed by the line is filled (ridge pixels excluded: S0, included: S1),
each outline method is applied, white-on-black result scaled so that full strength = 64 (25 % grey), and compared with the page within 3
px of the body's own line. Reported: mean abs error (levels), r, and the cross-section of the straight trunk line (page: 18 64 18)."""
import os, subprocess, numpy as np
from PIL import Image
from scipy import ndimage as N
W=os.environ['SCRATCH']+'/oak/'; o=np.round(np.load('native_art/oak72.npy')).astype(float); o=np.pad(o,6)
q=o<14; bot=np.nonzero((o>40).any(1))[0].max(); c=np.nonzero(o[bot-29]>60)[0]; x0,x1=c.min(),c.max(); row=bot-29
q2=q.copy(); q2[bot,:]=False   # close the faded gap in the base line
lab,_=N.label(q2); B=lab==lab[row,(x0+x1)//2]; assert not B[0,0],'body leaks out'; B=B|(N.binary_dilation(B)&(o<32))
S={'S0':B,'S1':N.binary_dilation(B)}; z=N.binary_dilation(B,iterations=4)&~N.binary_erosion(B,iterations=3)
other=~B&~N.binary_dilation(B,iterations=2)&(o>8); z&=~N.binary_dilation(other,iterations=2); z[bot-3:]=False; z[:bot-85]=False
print('body',B.sum(),'px; compared pixels',z.sum(),'; trunk line columns',x0,x1,'page section',o[row,x0-3:x0+4].astype(int))
R=[]
def add(n,m):
    m=np.asarray(m,float); m=m if m.ndim==2 else m[...,:3].mean(2)
    if m.shape!=o.shape: return
    if np.median(m)>127: m=255-m
    best=None
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            v=np.roll(m,(dy,dx),(0,1))*64/255; e=np.abs(v-o)[z].mean(); r=np.corrcoef(v[z],o[z])[0,1] if v[z].std()>0 else 0
            if best is None or e<best[0]: best=(e,r,n,v[row,x0-3:x0+4].round().astype(int).tolist())
    R.append(best)
rd=lambda f:np.asarray(Image.open(f).convert('L'))
for k,s in S.items(): Image.fromarray((255-255*s).astype('uint8')).save(W+k+'.png'); Image.fromarray((255-255*s).astype('uint8')).resize((o.shape[1]*4,o.shape[0]*4),0).save(W+k+'x4.png')
h,w=o.shape
# GIMP
sc=[]; out=[]
def G(k,n,body):
    f=f'{W}g{len(out)}.png'; out.append((f'GIMP {n} [{k}]',f)); sc.append(f'(let* ((i (car (gimp-file-load 1 "{W}{k}.png" "x"))) (d (car (gimp-image-get-active-drawable i)))) (gimp-image-convert-rgb i) (set! d (car (gimp-image-get-active-drawable i))) {body} (set! d (car (gimp-image-flatten i))) (file-png-save 1 i d "{f}" "x" 0 6 0 0 0 0 0) (gimp-image-delete i))')
sel='(gimp-image-select-color i 2 d \'(0 0 0)) (gimp-context-set-foreground \'(0 0 0)) (gimp-drawable-fill d 2)'
for k in S:
    for a,an in enumerate(('sobel','prewitt','gradient','roberts','differential','laplace')):
        for am in (1,2,4): G(k,f'Edge {an} {am}',f'(plug-in-edge 1 i d {am} 1 {a})')
    G(k,'Sobel','(plug-in-sobel 1 i d TRUE TRUE FALSE)'); G(k,'Laplace','(plug-in-laplace 1 i d)')
    for r1,r2 in ((1,.1),(3,1),(2,1)): G(k,f'Difference of Gaussians {r1}/{r2}',f'(plug-in-dog 1 i d {r1} {r2} TRUE TRUE)')
    for lw in (1,1.5,2,3): G(k,f'Stroke selection, line {lw}',f'{sel} (gimp-context-set-stroke-method 0) (gimp-context-set-line-width {lw}) (gimp-context-set-antialias TRUE) (gimp-drawable-edit-stroke-selection d)')
    for br,bn in ((1,'hard'),(0,'soft')):
        for sz in (1,2,3): G(k,f'Stroke selection, {bn} brush {sz}',f'{sel} (gimp-context-set-stroke-method 1) (gimp-context-set-brush "{"2. Hardness 100" if br else "2. Hardness 050"}") (gimp-context-set-brush-size {sz}) (gimp-context-set-paint-method "gimp-paintbrush") (gimp-drawable-edit-stroke-selection d)')
    G(k,'Border selection 1',f'(gimp-image-select-color i 2 d \'(0 0 0)) (gimp-selection-border i 1) (gimp-context-set-foreground \'(0 0 0)) (gimp-selection-invert i) (gimp-context-set-background \'(255 255 255)) (gimp-drawable-edit-fill d 1) (gimp-selection-invert i) (gimp-drawable-edit-fill d 0) (gimp-selection-none i)')
P=[]
for j in range(3): open(f'{W}b{j}.scm','w').write('\n'.join(sc[j::3])+'\n(gimp-quit 0)\n'); P.append(subprocess.Popen(['timeout','70','gimp','-i','-d','-b','-'],stdin=open(f'{W}b{j}.scm'),stdout=open(f'{W}l{j}','w'),stderr=subprocess.STDOUT))
for k,s in S.items():
    a=255.*s
    for n,arg in (('-edge 1',['-edge','1']),('-edge 2',['-edge','2']),('-canny',['-canny','0x1+10%+30%']),('EdgeIn',['-morphology','EdgeIn','Diamond:1']),('EdgeOut',['-morphology','EdgeOut','Diamond:1']),('Edge',['-morphology','Edge','Diamond:1'])):
        for pre in ([],['-blur','0x0.5']):
            f=W+'im.png'; subprocess.run(['convert',W+k+'.png','-negate']+pre+arg+[f],check=False); add(f'ImageMagick {"blur 0.5 then " if pre else ""}{n} [{k}]',rd(f))
    for g in ('gradient_norm','edges 15%'):
        f=W+'gm.png'; subprocess.run(['gmic',W+k+'.png']+g.split()+['normalize','0,255','o',f],capture_output=True); 
        if os.path.exists(f): add(f'GMIC {g} [{k}]',rd(f)); os.remove(f)
    for sg in (0,.4,.6,.8):                                   # Photoshop-style Find Edges: |Sobel| clipped, published formula
        b=N.gaussian_filter(a,sg) if sg else a; g=np.hypot(N.sobel(b,0),N.sobel(b,1))
        for d in (1,2,4): add(f'Sobel magnitude /{d}, clipped (Find Edges style), soft edge {sg} [{k}]',np.clip(g/d,0,255))
    ring=S['S1']&~S['S0']
    for sg in (.4,.5,.55,.6,.65,.7):                                 # boundary pixels with soft tip, saturating
        b=N.gaussian_filter(ring*255.,sg)
        if k=='S0': add(f'1 px boundary line, blurred {sg}, normalised',b/b[row].max()*255 if b[row].max() else b); add(f'1 px boundary line, round soft tip {sg}, saturating',255*(1-np.exp(N.convolve(ring.astype(float),0*np.ones((3,3)))))+255*np.max([np.roll(ring,(i,j),(0,1))*np.exp(-(i*i+j*j)/(2*sg*sg)) for i in range(-2,3) for j in range(-2,3)],0))
# vector: trace then stroke
ok=subprocess.run(['potrace','--version'],capture_output=True).returncode==0
if ok:
    for k in S:
        subprocess.run(['convert',W+k+'.png',W+k+'.pbm']); subprocess.run(['potrace','-s','-t','0',W+k+'.pbm','-o',W+k+'.svg']); t=open(W+k+'.svg').read()
        for lw in (1,1.5625,2,3):
            u=t.replace('fill="#000000" stroke="none"',f'fill="none" stroke="#000000" stroke-width="{lw*10}"'); open(W+'t.svg','w').write(u); subprocess.run(['inkscape',W+'t.svg','-w',str(w),'-h',str(h),'-b','white','-o',W+'t.png'],capture_output=True)
            if os.path.exists(W+'t.png'): add(f'potrace + Inkscape stroke {lw} [{k}]',rd(W+'t.png')); os.remove(W+'t.png')
for p in P: p.wait()
miss=0
for n,f in out:
    if os.path.exists(f): add(n,rd(f))
    else: miss+=1
print('methods scored',len(R),'| GIMP runs without output',miss); R.sort(key=lambda t:t[0]); print('error for a blank page',round(o[z].mean(),1))
seen=set()
for e,r,n,p in R[:22]: print(f'{e:5.1f}  r {r:.3f}  {p}  {n}')
print('best per tool:')
for t in ('GIMP Edge','GIMP Sob','GIMP Lap','GIMP Diff','GIMP Stroke','GIMP Bord','ImageM','GMIC','Sobel mag','potrace','1 px'):
    b=[x for x in R if x[2].startswith(t)]; print(f'  {t:12s}',(f'{b[0][0]:.1f} r {b[0][1]:.3f} {b[0][3]} {b[0][2]}' if b else 'none'))
