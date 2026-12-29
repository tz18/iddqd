"""Doublet analogue for the base-59 tree, using only tree structure and the written layout (values matter only as
pointers). Text doublets = written neighbours being equal, 0.19x chance. Tree analogue: how tree neighbours (child,
parent) and siblings sit in the written block. Layout: 256 cells in written order; rows of 8 (as printed); pages of
80 / 104 / 72 cells (pages 64, 65, 66). Events:
 - child and parent are written next to each other (|i - parent| = 1)
 - child and parent in the same printed row; same page
 - adjacent cells are siblings (same parent)
 - mean written distance child-parent
Reference: 5,000 uniform random rooted trees on the same 256 cells."""
import numpy as np, heapq
from base60_functional_graph import grp
AL59 = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdeghijklmnopqrstuvwx'
V = [59 * AL59.index(a) + AL59.index(b) for a, b in grp]; ROOT = 189
row = np.arange(256) // 8; page = np.array([0] * 80 + [1] * 104 + [2] * 72)
def stats(par, root):
    c = np.array([i for i in range(256) if i != root]); p = np.array([par[i] for i in c]); P = np.array(par)
    return {'child next to parent in writing': int((abs(c - p) == 1).sum()),
            'child and parent in same printed row': int((row[c] == row[p]).sum()),
            'child and parent on same page': int((page[c] == page[p]).sum()),
            'adjacent cells are siblings': int(sum(P[i] == P[i + 1] and i != root and i + 1 != root for i in range(255))),
            'mean written distance child-parent': float(abs(c - p).mean())}
rng = np.random.default_rng(19)
def rand_tree(n=256):
    Q = list(rng.integers(0, n, n - 2)); deg = [1] * n
    for x in Q: deg[x] += 1
    lv = [i for i in range(n) if deg[i] == 1]; heapq.heapify(lv); adj = [[] for _ in range(n)]
    for x in Q:
        l = heapq.heappop(lv); adj[l].append(x); adj[x].append(l); deg[x] -= 1
        if deg[x] == 1: heapq.heappush(lv, x)
    a, b = heapq.heappop(lv), heapq.heappop(lv); adj[a].append(b); adj[b].append(a)
    r = int(rng.integers(n)); par = [None] * n; par[r] = r; st = [r]
    while st:
        u = st.pop()
        for v in adj[u]:
            if par[v] is None: par[v] = u; st.append(v)
    return par, r
real = stats(V, ROOT); ref = {k: [] for k in real}
for _ in range(5000):
    for k, x in stats(*rand_tree()).items(): ref[k].append(x)
print('text doublets: written neighbours equal 0.67% vs 3.45% chance = ratio 0.19')
print(f'{"event":40s} {"obs":>7s} {"expected":>8s} {"ratio":>6s} {"P(<=)":>6s} {"P(>=)":>6s}')
for k, x in real.items():
    R = np.array(ref[k]); print(f'{k:40s} {x:7.1f} {R.mean():8.2f} {x / R.mean():6.2f} {np.mean(R <= x):6.3f} {np.mean(R >= x):6.3f}')
