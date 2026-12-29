"""Read the base-59 tree (block on pages 64-66) in tree order. Walks from root 189: preorder (node, then children),
postorder, breadth-first (level by level), in-order (first child, node, other children); children by ascending index,
also descending. For each walk print the visited node numbers and render them as: GP runes (n mod 29 -> Latin),
letters (n mod 26), ASCII (printable or '.'), base-59 symbols. Text-likeness: English letter-frequency fit (chi2 vs
random), index of coincidence (mod 26 and mod 29), and printable-ASCII share, against 2000 random rooted trees."""
import string, re, numpy as np
from collections import Counter
from base60_functional_graph import grp
AL59 = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdeghijklmnopqrstuvwx'
V = [59 * AL59.index(a) + AL59.index(b) for a, b in grp]; ROOT = 189; assert V[ROOT] == ROOT
LAT = 'F U TH O R C G W H N I J EO P X S T B E M L NG OE D A AE Y IA EA'.split()
ENG = np.array([8.2, 1.5, 2.8, 4.3, 12.7, 2.2, 2.0, 6.1, 7.0, .15, .77, 4.0, 2.4, 6.7, 7.5, 1.9, .095, 6.0, 6.3, 9.1, 2.8, .98, 2.4, .15, 2.0, .074]) / 100
def kids(par, desc=False):
    ch = {i: [] for i in range(len(par))}
    for i, p in enumerate(par):
        if i != p: ch[p].append(i)
    for k in ch: ch[k].sort(reverse=desc)
    return ch
def walks(par, root, desc=False):
    ch = kids(par, desc); out = {}
    pre, post, ino = [], [], []
    st = [(root, 0)]
    def rec_pre(u):
        pre.append(u)
        for c in ch[u]: rec_pre(c)
    def rec_post(u):
        for c in ch[u]: rec_post(c)
        post.append(u)
    def rec_in(u):
        if ch[u]: rec_in(ch[u][0])
        ino.append(u)
        for c in ch[u][1:]: rec_in(c)
    import sys; sys.setrecursionlimit(5000)
    rec_pre(root); rec_post(root); rec_in(root)
    bfs, q = [], [root]
    while q: u = q.pop(0); bfs.append(u); q += ch[u]
    return {'preorder': pre, 'postorder': post, 'breadth-first': bfs, 'in-order': ino}
import glob
_txt = ''.join(open(f, errors='ignore').read() for f in glob.glob('sources/blake/*.txt')).lower()
_txt = re.sub('[^a-z]', '', _txt)
_bg = np.ones((26, 26))
for x, y in zip(_txt, _txt[1:]): _bg[ord(x) - 97, ord(y) - 97] += 1
_LBG = np.log(_bg / _bg.sum(1, keepdims=True))
def stats(seq):
    """order-sensitive only: English bigram log-likelihood per letter (n mod 26), steps of +/-1 between neighbours,
    ascending steps share"""
    s = np.array(seq) % 26
    return _LBG[s[:-1], s[1:]].mean(), int((np.abs(np.diff(seq)) == 1).sum()), float(np.mean(np.diff(seq) > 0))
def render(seq):
    return ('runes : ' + '-'.join(LAT[x % 29] for x in seq[:60]) + ' ...\n    a-z   : ' + ''.join(chr(97 + x % 26) for x in seq[:80]) +
            '\n    ascii : ' + ''.join(chr(x) if 32 <= x < 127 else '.' for x in seq[:80]))
# random rooted trees for reference (random parent arrays that are trees, via uniform random tree)
import heapq
rng = np.random.default_rng(9)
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
ref = {(k, d): [] for k in ('preorder', 'postorder', 'breadth-first', 'in-order') for d in (False, True)}
for _ in range(2000):
    par, r = rand_tree()
    for d in (False, True):
        for k, w in walks(par, r, d).items(): ref[(k, d)].append(stats(w) + stats([par[x] for x in w]))
print('children per node: max', max(Counter(v for i, v in enumerate(V) if i != ROOT).values()), '| root children', sorted(i for i in range(256) if V[i] == ROOT and i != ROOT))
for desc in (False, True):
    for name, w in walks(V, ROOT, desc).items():
        print(f'\n=== {name}, children {"descending" if desc else "ascending"} ===')
        print('  nodes :', ' '.join(map(str, w[:40])), '...')
        print('   ', render(w))
        st = stats(w) + stats([V[x] for x in w]); R = np.array(ref[(name, desc)])
        lab = ['bigram LL/letter (nodes)', 'steps of 1 (nodes)', 'ascending share (nodes)', 'bigram LL (values)', 'steps of 1 (values)', 'ascending (values)']
        print('  ' + '; '.join(f'{l} {v:.3f} (random trees {R[:, j].mean():.3f}+/-{R[:, j].std():.3f}, z {(v - R[:, j].mean()) / R[:, j].std():+.1f})' for j, (l, v) in enumerate(zip(lab, st))))
        english = _LBG[(np.frombuffer(_txt[:5000].encode(), np.uint8) - 97)[:-1], (np.frombuffer(_txt[:5000].encode(), np.uint8) - 97)[1:]].mean()
