"""Which free filters turn an isolated dot into a 12-ray star? Runs G'MIC filters (defaults parsed from the '#@gui' lines of
gmic_stdlib.gmic, given as argv[1]), extra settings for stroke/sketch filters, ImageMagick and GIMP on a test card (white,
a dark dot, a faint dot, a bar). For each dot: angular Fourier spectrum of darkness on rings r = 8..20 px."""
import numpy as np, re, subprocess, sys, os, tempfile, itertools
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from scipy import ndimage as N
W=tempfile.mkdtemp(dir=os.environ.get('SCRATCH')); card=f'{W}/card.png'
a=np.full((240,360),255,'uint8'); yy,xx=np.mgrid[:240,:360]
DOT={'dark':(70,70),'faint':(70,200)}
a[(yy-70)**2+(xx-70)**2<=6.5]=0; a[(yy-70)**2+(xx-200)**2<=2.5]=200; a[:,300:308]=0; a[180:188,30:200]=0
Image.fromarray(np.dstack([a]*3)).save(card)
def score(f):
    try: im=np.asarray(Image.open(f).convert('L')).astype(float)
    except Exception: return None
    if im.shape!=a.shape: return None
    out={}
    bg=np.median(im[20:140,100:170])
    for k,(cy,cx) in DOT.items():
        th=np.arange(0,2*np.pi,2*np.pi/360); R=np.arange(8,21)
        p=np.array([N.map_coordinates(im,[cy-r*np.sin(th),cx+r*np.cos(th)],order=1) for r in R]); q=(bg-p).mean(0)
        F=np.abs(np.fft.rfft(q-q.mean()))**2; T=F.sum()
        if np.abs(bg-p).max()<.9 or T<1e-6: out[k]=None; continue
        out[k]=(int(F.argmax()),float(F[12]/T),float((bg-p).max()))
    return out
def run(j):
    name,cmd,shell=j; f=f'{W}/{abs(hash(name+str(cmd)))}.png'
    c=[x.replace('OUT',f) for x in cmd]
    try: subprocess.run(c,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=8,env={**os.environ,'OMP_NUM_THREADS':'1'})
    except Exception: return name,'timeout'
    return name,score(f) if os.path.exists(f) else 'no output'
jobs=[]; cur=None; G=[]
for l in open(sys.argv[1],errors='ignore'):
    if not l.startswith('#@gui'): continue
    if l.startswith('#@gui_'): continue
    m=re.match(r'#@gui\s+([^:_][^:]*?)\s*:\s*([a-z_]\w*)\s*,\s*\w+',l)
    if m: cur=[m[1],m[2],[]]; G.append(cur); continue
    if cur is None or not re.match(r'#@gui\s*:',l): continue
    for t,b in re.findall(r'=\s*[~_]?\s*(float|int|bool|choice|color|text|point|button|file|folder)\s*[\(\{\[]([^\)\}\]]*)',l):
        p=[x.strip() for x in b.split(',')]
        if t in('float','int'): cur[2].append(p[0])
        elif t=='bool': cur[2].append('1' if p[0] in('1','true') else '0')
        elif t=='choice': cur[2].append(p[0] if re.fullmatch(r'\d+',p[0]) else '0')
        elif t=='color': cur[2]+= [str(int(p[0][i:i+2],16)) for i in range(1,len(p[0]),2)] if p[0].startswith('#') else p
        elif t=='point': cur[2]+=p[:2]
        elif t=='button': cur[2].append('0')
        else: cur[2].append('"'+(p[-1].strip('"'))+'"')
seen=set()
for n,c,args in G:
    if c in seen or c=='_none_': continue
    seen.add(c); jobs.append((f"G'MIC {n} [{c}]",['gmic',card,c]+([','.join(args)] if args else [])+['to_rgb','c','0,255','o','OUT'],0))
ng=len(jobs)
for no,amp,ln in itertools.product((3,4,6,8,12),(20,60),(23,30,47)):
    jobs.append((f"G'MIC sketchbw orientations={no} amplitude/length={amp},{ln}",['gmic',card,'sketchbw',f'{no},45,180,{ln},1.75,0.02,0.5,0.75,0.1,0.7,3,6,0,1,4'.replace(',0.02',',0.02'),'c','0,255','o','OUT'],0))
for r,s in ((0,5),(0,10),(5,2),(0,20)):
    for ang in (0,30,45): jobs.append((f'ImageMagick -sketch {r}x{s}+{ang}',['convert',card,'-colorspace','Gray','-seed','1','-sketch',f'{r}x{s}+{ang}','OUT'],0))
for r in (1,3,5): jobs.append((f'ImageMagick -charcoal {r}',['convert',card,'-charcoal',str(r),'OUT'],0))
k,n=(int(v) for v in (sys.argv[2:4] or (0,1)))   # optional shard k of n
idx=[i for i in range(len(jobs)) if i%n==k]; ng=sum(i<ng for i in idx); jobs=[jobs[i] for i in idx]
with ThreadPoolExecutor(1 if n>1 else 4) as ex: res=list(ex.map(run,jobs))
ok=[(n,s) for n,s in res if isinstance(s,dict)]
print(f"G'MIC GUI filters tried {ng}, gave a same-size image {sum(isinstance(s,dict) for n,s in res[:ng])}; other runs {len(jobs)-ng}, usable {sum(isinstance(s,dict) for n,s in res[ng:])}")
mk=[(n,s) for n,s in ok if any(s.values())]
print('timed out after 8 s (untested):',[n for n,s in res if s=='timeout'])
print('filters that leave any mark 8-20 px from a dot:',len(mk))
print('\n12-fold share of angular power > 0.3 on either dot (dominant harmonic, 12-fold share, max darkening):')
hit=[(n,s) for n,s in mk if any(v and v[1]>.3 for v in s.values())]
for n,s in hit: print('  ',n,{k:(v and (v[0],round(v[1],2),round(v[2],1))) for k,v in s.items()})
if not hit: print('   none')
print('\ndominant harmonics seen on the dark dot:',dict(sorted(__import__('collections').Counter(s['dark'][0] for n,s in mk if s['dark']).items())))
