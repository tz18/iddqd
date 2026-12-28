import re,sys,os,urllib.parse,html
S=sys.argv[1]; H=[l.split('\t') for l in open(S+'/ia/hits.txt').read().split('\n') if '\t' in l]
post=re.compile(r'(?i)sign[ _-]?posts?(?![a-z])|finger[ _-]?post|guide[ _-]?post|rozcestn|drogowskaz|waymark|wooden[ _](sign|post(?![a-z])|cross)|handwijzer|vägvis|holzkreuz|direction[ _]sign|drewnian|croix.*bois')
bad=re.compile(r'(?i)postcard|postbox|\.svg|\.png|\.ogg|\.pdf|US_Navy|Navy|LACMA|station|airport|telephone|jay_|gull_|fence|signal_box|highway|speed')
hot=re.compile(r'(?i)blanko|blank|vandalis|broken|damaged|weather|rustic|old[ _]|wooden|which|holzkreuz|drewnian|croix')
seen=set(); A=[];B=[]
for d,n in H:
    n=n.strip('"').replace('""','"')
    if d>='2014' or re.match(r'\d{14}!',n) or n in seen or not post.search(n) or bad.search(n): continue
    seen.add(n); (A if hot.search(n) else B).append((d,n))
A.sort(key=lambda t:(not re.search(r'(?i)blanko|vandalis|broken|damaged|weather|rustic',t[1]),not re.search(r'(?i)sign[ _-]?post|finger|guide',t[1]),t[0])); print(len(A),len(B))
q=lambda n:urllib.parse.quote(n); e=html.escape
def card(d,n):
    t=e(re.sub("_"," ",n)[:80])+'<br>'+d[:4]
    if '^' in n:  # the archive's stand-in for a character it could not store: real name unknown, so search instead of guessing
        g=re.search(r'(\d+)\.\w+$',n); k=g[1] if g and 'geograph' in n else re.sub(r'[\^_]+',' ',n.rsplit('.',1)[0])
        return f'<a class=c target=_blank rel="noopener noreferrer" href="https://commons.wikimedia.org/w/index.php?ns6=1&amp;search={q(k)}"><b>Search Commons</b> (exact name unknown)<br><span>{t}</span></a>'
    return f'<a class=c target=_blank rel="noopener noreferrer" href="https://commons.wikimedia.org/wiki/File:{q(n)}"><img loading=lazy referrerpolicy=no-referrer src="https://commons.wikimedia.org/wiki/Special:FilePath/{q(n)}?width=250" alt=""><span>{t}</span></a>'
open(S+'/signpost_candidates.html','w').write('<!DOCTYPE html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Signpost candidates</title><style>body{font:15px system-ui;margin:16px;background:#fff;color:#111}.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:12px}.c{color:#111;font-size:12px;text-decoration:none;border:1px solid #ccc;padding:6px;overflow-wrap:anywhere}.c img{width:100%;height:170px;object-fit:contain;display:block;background:#eee}</style><h1>Signpost candidates from old Commons</h1><p>Look for three plain bars of different lengths at different angles, either way up. Click a picture for its page.</p><h2>Best titles first ('+str(len(A))+')</h2><div class=g>'+''.join(card(*t) for t in A)+f'</div><details><summary><b>Everything else ({len(B)})</b></summary><div class=g>'+''.join(card(*t) for t in B)+'</div></details>')
open(S+'/signpost_candidates.txt','w').write('\n'.join(f'{d}\t{n}' for d,n in A+B)+'\n')
