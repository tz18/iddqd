"""Check of an outside claim: four key-reuse zones, 1,729 pairs, pooled LLR +59.1 nats against solved-LP English,
chi2(56) 30.8, Fourier deconvolution of the 29 frequencies r = +0.93. Step 1: rebuild the zones."""
import numpy as np
from scipy import stats
from lp_common import UNS, R, VAL
c = np.array([r['c'] for r in UNS]); pg = np.array([r['page'] for r in UNS])
gp = np.array(VAL) % 29
pt = np.array([r['p'] for r in R if r['p'] is not None]); f = np.bincount(pt, minlength=29) / len(pt)
q = np.bincount(gp, weights=f, minlength=29)                       # residue distribution of GP(p) mod 29
PD = np.array([sum(q[a] * q[(a - v) % 29] for a in range(29)) for v in range(29)])
PS = np.array([sum(q[a] * q[(v - a) % 29] for a in range(29)) for v in range(29)])
LD, LS = np.log(29 * PD), np.log(29 * PS)
def first(page): return int(np.where(pg == page)[0][0])
s15 = first(30); s23 = s15 + 1903; s27 = s23 + 1021; s33 = s27 + 1433 + 91; s54 = first(69)
SEC = {'U15': (s15, 1903), 'U23': (s23, 1021), 'U33B': (s33, 1468), 'U54': (s54, 308)}
def dstream(st, n):
    x = c[st:st + n]; d = np.full(n, -1); d[1:] = (x[1:] - x[:-1]) % 29; return d
D = {k: dstream(*v) for k, v in SEC.items()}
def pairs_u15(n): return [(u, u - 28) for u in range(n) if 8 <= u % 80 < 36 and u - 28 >= 1]
def pairs_u33(n): return [(C + k, C - 1 - k) for C in range(79, n, 80) for k in range(28) if C + k < n and C - 1 - k >= 1]
def pairs_u54(n): return [(C + k, C - k) for C in range(11, n + 25, 50) for k in range(1, 26) if C + k < n and C - k >= 1]
Z = {'U15': (pairs_u15(1903), 24), 'U33B': (pairs_u33(1468), 15), 'U54': (pairs_u54(308), 12)}
def vals(name):
    p, s = Z[name]; d = D[name]; return np.array([(d[a] - d[b] - s) % 29 for a, b in p])
if __name__ == '__main__':
    for k, (st, n) in SEC.items(): print(k, 'start page', pg[st], 'position in page', st - first(pg[st]), 'end page', pg[st + n - 1])
    print(f'information if the relation is exact: {np.sum(PD * LD):.4f} nats/pair (difference), {np.sum(PS * LS):.4f} (sum)')
    tot = m = 0
    for k in Z:
        v = vals(k); sc = [LD[(v + Z[k][1] - s) % 29].sum() for s in range(29)]
        print(f'{k}: {len(v)} pairs, LLR {LD[v].sum():+.1f}, expected if exact {len(v) * np.sum(PD * LD):.1f}; rank of shift {sorted(sc, reverse=True).index(sc[Z[k][1]]) + 1}/29')
        tot += LD[v].sum(); m += len(v)
    print(f'three zones: {m} pairs, LLR {tot:+.1f}; claim needs {1729 - m} pairs and {59.1 - tot:+.1f} nats from U23')
    print(f'chi2(56) = 30.8: P(a correct model fits this well or better) = {stats.chi2.cdf(30.8, 56):.4f}')
