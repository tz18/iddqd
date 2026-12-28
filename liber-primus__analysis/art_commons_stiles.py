"""Second signpost page: titles with a stile, fence or gate AND a sign or post, leaving out the 238 already checked by eye. argv: scratch folder holding ia/stile.txt, ia/stile_any.txt, signpost_candidates.txt"""
import sys,re,html
S=sys.argv[1]; src=open(__file__.replace('stiles','page')).read(); ns={'re':re,'urllib':__import__('urllib.parse'),'html':html}
ns['q']=lambda n:ns['urllib'].parse.quote(n); ns['e']=html.escape; i=src.index('def card'); exec(src[i:src.index("\nopen(",i)],ns); card=ns['card']
norm=lambda n:n.strip().strip('"').replace('""','"')
old=[l.split('\t')[1] for l in open(S+'/signpost_candidates.txt').read().split('\n') if '\t' in l]; top=set(old[:238]); fold=set(old[238:])
bad=re.compile(r'(?i)US_Navy|army|marine|airport|station|\.svg|\.ogg|\.pdf|\.png|\.webm|gateway|golden_gate|headgate|museum')
L={}
for l in open(S+'/ia/stile.txt'):
    if '\t' not in l: continue
    d,n=l.rstrip('\n').split('\t',1); n=norm(n)
    if not bad.search(n) and re.search(r'(?i)\.jpe?g$',n) and not re.match(r'\d{14}!',n): L.setdefault(n,d)
R=sorted(((d,n) for n,d in L.items() if n not in top),key=lambda t:(not re.search(r'(?i)broken|old|wood|damag|rustic|weather',t[1]),not re.search(r'(?i)stile',t[1]),t[0]))
new=[t for t in R if t[1] not in fold]; seen=[t for t in R if t[1] in fold]; st=lambda t:bool(re.search(r'(?i)[^a-z]stiles?[^a-z]','_'+t[1]))
other=[('2010-11',norm(n)) for n in open(S+'/ia/stile_any.txt').read().split('\n') if n]; other=[t for t in other if t[1] not in L and t[1] not in top and t[1] not in fold and re.search(r'(?i)\.jpe?g$',t[1]) and not bad.search(t[1])]
sec=[('Stile and a sign or post, not shown before',[t for t in new if st(t)],1),('Fence or gate and a sign or post, not shown before',[t for t in new if not st(t)],1),('Same, but these were in the fold-out last time',seen,0),('Any other stile (title mentions no sign)',other,0)]
o='<!DOCTYPE html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Signposts by a stile or fence</title><style>body{font:15px system-ui;margin:16px;background:#fff;color:#111}.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:12px}.c{color:#111;font-size:12px;text-decoration:none;border:1px solid #ccc;padding:6px;overflow-wrap:anywhere}.c img{width:100%;height:170px;object-fit:contain;display:block;background:#eee}summary{font-weight:700;margin:20px 0 8px}</style><h1>Signposts by a stile or fence</h1><p>Look for three plain bars of different lengths at different angles, either way up.</p>'
for h,t,op in sec: print(h,len(t)); o+=f'<details{" open" if op else ""}><summary>{h} ({len(t)})</summary><div class=g>'+''.join(card(*x) for x in t)+'</div></details>'
o=re.sub(r'<br>2010</span>','</span>',o); open(S+'/signpost_stiles.html','w').write(o); open('results/art_commons_stiles.txt','w').write('\n'.join(f'{h}\t{x[1]}' for h,t,_ in sec[:3] for x in t)+'\n')
