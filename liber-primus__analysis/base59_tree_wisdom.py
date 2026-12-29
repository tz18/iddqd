"""The base-59 tree (block on pages 64-66) combined with the 2013 CicadaOS wisdom/folly file (identical, 3,368 bytes).
Ways tried (children ascending; four walks preorder/postorder/breadth-first/in-order give 4 bijections 0..255):
 A substitution  out = perm[b] and inverse perm, for each walk (bijective byte maps); out = V[b] (the parent map itself)
 B XOR           wisdom XOR the 256 parent values repeated; XOR each walk sequence repeated
 C transposition each 256-byte chunk of wisdom reordered by a walk (and inverse); tail of 40 bytes kept
 D tree decoding start at root; each wisdom byte picks child (byte mod #children); at a leaf output its number, restart
Scores: printable-ASCII share, English bigram log-likelihood of letters (a-z only, needs >= 200), zlib ratio, longest
printable run, known file magics at offset 0. Reference: the same on 1,000 uniform random rooted trees."""
import zlib, re, glob, heapq, numpy as np, sys
from base60_functional_graph import grp
from base59_tree_read import walks, kids
sys.setrecursionlimit(5000)
AL59 = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdeghijklmnopqrstuvwx'
V = [59 * AL59.index(a) + AL59.index(b) for a, b in grp]; ROOT = 189
W = np.frombuffer(open('../2013/02/wisdom', 'rb').read(), np.uint8).astype(int)
_t = re.sub('[^a-z]', '', ''.join(open(f, errors='ignore').read() for f in glob.glob('sources/blake/*.txt')).lower())
_bg = np.ones((26, 26))
for x, y in zip(_t, _t[1:]): _bg[ord(x) - 97, ord(y) - 97] += 1
LBG = np.log(_bg / _bg.sum(1, keepdims=True))
MAGIC = {b'PK\x03\x04': 'zip', b'%PDF': 'pdf', b'\x89PNG': 'png', b'GIF8': 'gif', b'\xff\xd8\xff': 'jpeg', b'BZh': 'bzip2',
         b'\x1f\x8b': 'gzip', b'7z\xbc\xaf': '7z', b'-----BEGIN': 'pem/pgp', b'\x85\x01': 'pgp', b'\x85\x02': 'pgp', b'\x99\x01': 'pgp',
         b'\xa6\x00': 'pgp', b'\x8c\x0d': 'pgp', b'\x7fELF': 'elf', b'MZ': 'exe', b'Rar!': 'rar', b'ID3': 'mp3', b'\xff\xfb': 'mp3', b'OggS': 'ogg'}
def score(b):
    b = np.asarray(b, int); by = bytes(int(x) for x in b)
    pr = (b >= 32) & (b < 127); run = max((len(m) for m in re.findall(rb'[\x20-\x7e]+', by)), default=0)
    letters = np.array([x | 32 for x in b if 65 <= (x | 32) <= 90 + 32 and 97 <= (x | 32) <= 122]) - 97
    ll = LBG[letters[:-1], letters[1:]].mean() if len(letters) >= 200 else np.nan
    mg = [v for k, v in MAGIC.items() if by.startswith(k)]
    return dict(printable=pr.mean(), run=run, bigram=ll, zlib=len(zlib.compress(by, 9)) / len(by), magic=mg)
def variants(par, root):
    out = {}; ws = walks(par, root)
    for name, w in ws.items():
        perm = np.array(w); inv = np.argsort(perm)
        out[f'A sub {name}'] = perm[W]; out[f'A sub inv {name}'] = inv[W]
        out[f'B xor {name}'] = W ^ np.resize(perm, len(W))
        ch = [W[i:i + 256] for i in range(0, len(W) - 255, 256)]; tail = W[len(ch) * 256:]
        out[f'C transp {name}'] = np.concatenate([c[perm] for c in ch] + [tail]); out[f'C transp inv {name}'] = np.concatenate([c[inv] for c in ch] + [tail])
    P = np.array(par); out['A sub parent map'] = P[W]; out['B xor parent values'] = W ^ np.resize(P, len(W))
    ch = kids(list(par)); o = []; u = root
    for x in W:
        u = ch[u][x % len(ch[u])]
        if not ch[u]: o.append(u); u = root
    out['D tree decode'] = np.array(o)
    return out
rng = np.random.default_rng(11)
def rand_tree(n=256):
    P = list(rng.integers(0, n, n - 2)); deg = [1] * n
    for x in P: deg[x] += 1
    lv = [i for i in range(n) if deg[i] == 1]; heapq.heapify(lv); adj = [[] for _ in range(n)]
    for x in P:
        l = heapq.heappop(lv); adj[l].append(x); adj[x].append(l); deg[x] -= 1
        if deg[x] == 1: heapq.heappush(lv, x)
    a, b = heapq.heappop(lv), heapq.heappop(lv); adj[a].append(b); adj[b].append(a)
    r = int(rng.integers(n)); par = [None] * n; par[r] = r; st = [r]
    while st:
        u = st.pop()
        for v in adj[u]:
            if par[v] is None: par[v] = u; st.append(v)
    return par, r
real = {k: score(v) for k, v in variants(V, ROOT).items()}
ref = {k: [] for k in real}
for _ in range(1000):
    par, r = rand_tree()
    for k, v in variants(par, r).items(): ref[k].append(score(v))
print('wisdom itself:', score(W))
print(f'{"variant":34s} {"printable":>18s} {"longest run":>16s} {"zlib":>16s} {"bigram":>16s} magic')
allz = []
for k, s in real.items():
    row = f'{k:34s}'
    for m in ('printable', 'run', 'zlib', 'bigram'):
        R = np.array([x[m] for x in ref[k]], float); R = R[~np.isnan(R)]
        if np.isnan(s[m]) or not len(R): row += f' {"-":>16s}'; continue
        z = (s[m] - R.mean()) / (R.std() + 1e-12); allz.append((abs(z), k, m)); row += f' {s[m]:7.3f} (z {z:+5.1f})'
    row += ' ' + ','.join(s['magic']); print(row)
print('\nlargest |z| of', len(allz), ':', sorted(allz, reverse=True)[:3])
print('magic hits in random trees:', sum(bool(x['magic']) for v in ref.values() for x in v), 'of', sum(len(v) for v in ref.values()))
