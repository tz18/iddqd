"""Outline of image 72 remade with real GIMP 2.8.10: round brushes painted along the pixel-centre
path and along the selection edge (what Edit > Stroke follows), and the edge filters. Scoring from art_oak_outline.py, path from art_oak_brush.py."""
import os, subprocess, numpy as np
src=open('art_oak_outline.py').read(); exec(src[:src.index('h,w=o.shape')]); SC=os.environ['SCRATCH']
b=open('art_oak_brush.py').read(); exec(b[b.index('# ordered ridge'):b.index('def G(')])
J=[]; sel='(gimp-image-select-color i 2 d \'(0 0 0)) '; new=f'(set! l (car (gimp-layer-new i {o.shape[1]} {o.shape[0]} 0 "w" 100 0))) (gimp-image-insert-layer i l 0 0) (gimp-drawable-fill l 2) '
def job(n,k,body):
    f=f'{W}t{len(J)}.png'; os.path.exists(f) and os.remove(f)
    J.append((n,f,f'(let* ((i (car (gimp-file-load 1 "{W}{k}.png" "x"))) (d 0) (l 0) (v 0)) (gimp-image-convert-rgb i) (set! d (car (gimp-image-get-active-drawable i))) (gimp-context-set-foreground \'(0 0 0)) (gimp-context-set-background \'(255 255 255)) (gimp-context-set-opacity 100) {body} (set! d (car (gimp-image-flatten i))) (file-png-save 1 i d "{f}" "x" 0 6 0 0 0 0 0) (gimp-image-delete i))'))
# scripted Edit>Stroke in 2.8 ignores the brush size (always the 20 px default), so the paintbrush is called directly along each path
st=lambda q:np.asarray(q,float); cl=lambda q:np.vstack([q,q[:1]])
edge=lambda s:max(measure.find_contours(s.astype(float),.5),key=len)[:,::-1]+.5
PATH={'pixel-centre path':cl(p[:,::-1]+.5),'selection edge S0':edge(S['S0']),'selection edge S1':edge(S['S1'])}
# a brush size set by script is ignored too, so round brushes are generated at the wanted radius
for rad in (.5,.6,.7,.8,.9,1,1.25,1.5):
    for hd in (0,.5,.75,1):
        for nm,q in PATH.items():
            v=q.ravel(); b=f'b{len(J)}'; job(f'brush radius {rad} hardness {hd}, {nm}','S1',new+f'(gimp-brush-new "{b}") (gimp-brush-set-radius "{b}" {rad}) (gimp-brush-set-hardness "{b}" {hd}) (gimp-brush-set-spacing "{b}" 10) (gimp-context-set-brush "{b}") (gimp-selection-none i) (gimp-paintbrush l 0 {len(v)} #({" ".join(f"{z:g}" for z in v)}) 0 0) (gimp-brush-delete "{b}")')
for k in ('S0','S1'):
    for a,an in enumerate(('sobel','prewitt','gradient','roberts','differential','laplace')): job(f'filter Edge {an} [{k}]',k,f'(plug-in-edge 1 i d 1 1 {a})')
    job(f'filter Sobel [{k}]',k,'(plug-in-sobel 1 i d TRUE TRUE FALSE)'); job(f'filter Laplace [{k}]',k,'(plug-in-laplace 1 i d)')
pr=[]
for q in range(4):
    open(f'{W}t{q}.scm','w').write('\n'.join(j[2] for j in J[q::4])+'\n(gimp-quit 0)\n'); pr.append(subprocess.Popen(['timeout','80',SC+'/g28.sh','gimp-2.8','-i','-b','-'],stdin=open(f'{W}t{q}.scm'),stdout=open(f'{W}tl{q}','w'),stderr=subprocess.STDOUT,env={**os.environ,'GD':f'{SC}/gcfg_t{q}'}))
for q in pr: q.wait()
miss=[n for n,f,_ in J if not os.path.exists(f)]
for n,f,_ in J:
    if os.path.exists(f): add(n,rd(f))
print('runs',len(J),'without output',len(miss),miss[:3]); R.sort(key=lambda t:t[0])
for e,r,n,p_ in R[:10]: print(f'{e:5.1f}  r {r:.3f}  {p_}  {n}')
for t in ('pixel-centre','edge S0','edge S1','filter'): x=next((q for q in R if t in q[2]),None); print('best',t,':',x and (round(float(x[0]),1),round(float(x[1]),3),x[2],x[3]))
