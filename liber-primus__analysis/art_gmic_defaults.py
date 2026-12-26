"""Parses the filter menu (#@gui lines) of gmic_stdlib.gmic into (name, command, default arguments)."""
import re
def filters(path):
    cur=None; G=[]
    for l in open(path,errors='ignore'):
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
    seen=set(); out=[]
    for n,c,a in G:
        if c not in seen and c!='_none_': seen.add(c); out.append((n,c,a))
    return out
