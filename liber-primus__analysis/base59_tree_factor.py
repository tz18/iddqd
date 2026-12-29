"""Could the base-59 tree be a factorization? Node labels 0..255 (and 1..256). Factor-tree signs along edges:
one label divides the other; they differ by one prime factor (as in the divisor tree n -> n/p); a node equals the
product of its children (a factor tree). Reference: 2,000 uniform random rooted trees on the same labels."""
import numpy as np, heapq
from sympy import isprime, factorint
from base60_functional_graph import grp
AL59 = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdeghijklmnopqrstuvwx'
V = [59 * AL59.index(a) + AL59.index(b) for a, b in grp]; R = 189
def st(par, root, off):
    e = [(i + off, par[i] + off) for i in range(256) if i != root]
    div = sum(1 for c, p in e if c and p and (p % c == 0 or c % p == 0))
    ps = sum(1 for c, p in e if c and p and ((p % c == 0 and isprime(p // c)) or (c % p == 0 and isprime(c // p))))
    ch = {}
    for c, p in e: ch.setdefault(p, []).append(c)
    prod = sum(1 for p, cs in ch.items() if len(cs) > 1 and int(np.prod(cs, dtype=object)) == p)
    return div, ps, prod
rng = np.random.default_rng(3)
def rt(n=256):
    P = list(rng.integers(0, n, n - 2)); deg = [1] * n
    for x in P: deg[x] += 1
    lv = [i for i in range(n) if deg[i] == 1]; heapq.heapify(lv); adj = [[] for _ in range(n)]
    for x in P:
        l = heapq.heappop(lv); adj[l].append(x); adj[x].append(l); deg[x] -= 1
        if deg[x] == 1: heapq.heappush(lv, x)
    a, b = heapq.heappop(lv), heapq.heappop(lv); adj[a].append(b); adj[b].append(a)
    r = int(rng.integers(n)); par = [None] * n; par[r] = r; s = [r]
    while s:
        u = s.pop()
        for v in adj[u]:
            if par[v] is None: par[v] = u; s.append(v)
    return par, r
print('root 189 =', factorint(189), '| one-child nodes: 92 (a factor tree has none)')
for off in (0, 1):
    real = st(V, R, off); ref = np.array([st(*rt(), off) for _ in range(2000)])
    print(f'labels {off}..{255 + off}: one divides the other {real[0]} (random {ref[:, 0].mean():.1f}, P>= {np.mean(ref[:, 0] >= real[0]):.2f}); '
          f'differ by one prime {real[1]} (random {ref[:, 1].mean():.1f}, P>= {np.mean(ref[:, 1] >= real[1]):.2f}); '
          f'node = product of children {real[2]} (random {ref[:, 2].mean():.2f})')
