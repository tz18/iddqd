"""Doublet analogues in the base-59 tree / block. The rune text has neighbours equal 0.67% vs 3.45% (1/29) chance,
ratio 0.19. Events, observed vs expected (random rooted trees, or the block's own cells shuffled):
 edges child = parent (mod 29) [chance 1/29, the direct analogue]; edges child = parent (mod 59), (mod 60);
 edges |child - parent| = 1; adjacent cells equal value; adjacent cells same 2nd digit; same 1st digit;
 consecutive nodes equal mod 29 in each walk."""
import numpy as np, heapq, sys
from base60_functional_graph import grp
from base59_tree_read import walks
AL59 = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdeghijklmnopqrstuvwx'
V = [59 * AL59.index(a) + AL59.index(b) for a, b in grp]; ROOT = 189
H = [AL59.index(a) for a, b in grp]; L = [AL59.index(b) for a, b in grp]
def edge_stats(par, root):
    e = [(i, par[i]) for i in range(256) if i != root]
    out = {f'edge child=parent mod {m}': sum((a - b) % m == 0 for a, b in e) for m in (29, 59, 60)}
    out['edge |child-parent| = 1'] = sum(abs(a - b) == 1 for a, b in e)
    for name, w in walks(par, root).items(): out[f'{name} neighbours equal mod 29'] = sum((x - y) % 29 == 0 for x, y in zip(w, w[1:]))
    return out
def cell_stats(v, h, l):
    return {'adjacent cells equal value': sum(a == b for a, b in zip(v, v[1:])),
            'adjacent cells same 2nd digit': sum(a == b for a, b in zip(l, l[1:])),
            'adjacent cells same 1st digit': sum(a == b for a, b in zip(h, h[1:]))}
rng = np.random.default_rng(17)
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
real = {**edge_stats(V, ROOT), **cell_stats(V, H, L)}
ref = {k: [] for k in real}
for _ in range(2000):
    par, r = rand_tree()
    for k, x in edge_stats(par, r).items(): ref[k].append(x)
    idx = rng.permutation(256)
    for k, x in cell_stats([V[i] for i in idx], [H[i] for i in idx], [L[i] for i in idx]).items(): ref[k].append(x)
print('text doublets: 0.67% observed vs 3.45% chance = ratio 0.19')
print(f'{"event":42s} {"obs":>4s} {"expected":>8s} {"ratio":>6s} {"P(<=obs)":>8s} {"P(>=obs)":>8s}')
for k, x in real.items():
    R = np.array(ref[k]); print(f'{k:42s} {x:4d} {R.mean():8.2f} {x / R.mean():6.2f} {np.mean(R <= x):8.3f} {np.mean(R >= x):8.3f}')
