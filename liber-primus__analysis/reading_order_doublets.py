"""Which adjacencies did the cipher treat as neighbours? The doublet shortage (0.66% vs 1/29 = 3.45%) marks pairs the
encryption saw as consecutive. Doublets are symmetric, so forward and backward reading give the same answer; but line
junctions and columns separate reading orders:
  within line            : rune j, j+1 of the same line (baseline)
  normal junction        : last rune of line L, first rune of line L+1 (same page)    <- row-by-row reading
  boustrophedon (ends)   : last of L, last of L+1                                      <- serpentine reading
  boustrophedon (starts) : first of L, first of L+1
  first-to-first+last... : (controls) first of L with last of L+1
  vertical (same index)  : rune at index j in line L and in line L+1 (column reading; index alignment is approximate)
  page junction          : last rune of a page, first rune of the next page
Counts with exact binomial lower tail at q = 1/29."""
from collections import defaultdict
from math import lgamma, log, exp, sqrt
from lp_common import UNS
q = 1 / 29
def tail(k, n): return sum(exp(lgamma(n + 1) - lgamma(i + 1) - lgamma(n - i + 1) + i * log(q) + (n - i) * log(1 - q)) for i in range(k + 1))
L = defaultdict(list)
for r in UNS: L[(r['page'], r['line'])].append(r['c'])
keys = sorted(L)
pairs = defaultdict(list)
for k in keys:
    c = L[k]; pairs['within line'] += [(a, b) for a, b in zip(c[:-1], c[1:])]
for k1, k2 in zip(keys[:-1], keys[1:]):
    a, b = L[k1], L[k2]
    if not a or not b: continue
    if k1[0] == k2[0]:
        pairs['normal junction (end L -> start L+1)'].append((a[-1], b[0]))
        pairs['boustrophedon: end L / end L+1'].append((a[-1], b[-1]))
        pairs['boustrophedon: start L / start L+1'].append((a[0], b[0]))
        pairs['control: start L / end L+1'].append((a[0], b[-1]))
        pairs['vertical: same index in L and L+1'] += [(a[j], b[j]) for j in range(min(len(a), len(b)))]
    else:
        pairs['page junction (end page -> start next)'].append((a[-1], b[0]))
print(f'{"adjacency":40s} {"doublets":>9s} {"pairs":>6s} {"rate":>6s} {"expected":>8s} {"z":>6s} {"P(<=obs)":>9s}')
for k, v in pairs.items():
    n = len(v); d = sum(a == b for a, b in v); e = n * q
    print(f'{k:40s} {d:9d} {n:6d} {d / n:6.2%} {e:8.1f} {(d - e) / sqrt(n * q * (1 - q)):+6.1f} {tail(d, n):9.2g}')
