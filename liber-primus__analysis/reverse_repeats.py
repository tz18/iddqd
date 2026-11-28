"""Exact reversed repeats: a run a b c d ... that appears again later as ... d c b a (same runes, reverse order),
lengths 4-8, counted over the whole unsolved text in reading order (and separately within one section). Forward
repeats counted the same way for comparison. Null: 300 shuffles of the unsolved runes keeping the doublet shortage.
Self-overlapping matches (palindromes) are excluded: the two occurrences may not overlap."""
import os, sys, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lp_common import UNS, GP, LAT
C = np.array([r['c'] for r in UNS]); rng = np.random.default_rng(14)
def count(x, k):
    fwd = collections.defaultdict(list)
    for i in range(len(x) - k + 1): fwd[x[i:i + k].tobytes()].append(i)
    nf = nr = 0; rev_hits = []
    for key, pos in fwd.items():
        nf += len(pos) * (len(pos) - 1) // 2
        r = np.frombuffer(key, dtype=x.dtype)[::-1].tobytes()
        if r in fwd and r >= key:
            for i in pos:
                for j in fwd[r]:
                    if abs(i - j) >= k and (r != key or i < j): nr += 1; rev_hits.append((min(i, j), max(i, j)))
    return nf, nr, rev_hits
def shuffled():
    x = rng.permutation(C)
    for _ in range(40):
        bad = np.nonzero(x[1:] == x[:-1])[0] + 1
        if len(bad) <= 86: break
        for b in bad: j = rng.integers(len(x)); x[b], x[j] = x[j], x[b]
    return x
nulls = [shuffled() for _ in range(300)]
print(f'{"k":>2s} | {"forward repeats":>32s} | {"reversed repeats":>32s}')
for k in range(4, 9):
    f, r, hits = count(C, k); nl = np.array([count(x, k)[:2] for x in nulls])
    print(f'{k:2d} | real {f:4d}, null {nl[:, 0].mean():6.1f} +/- {nl[:, 0].std():4.1f}, p {np.mean(nl[:, 0] >= f):.2f} | '
          f'real {r:4d}, null {nl[:, 1].mean():6.1f} +/- {nl[:, 1].std():4.1f}, p {np.mean(nl[:, 1] >= r):.2f}')
    if k >= 5:
        for i, j in hits[:8]:
            print(f'      p{UNS[i]["page"]} {"".join(GP[v] for v in C[i:i + k])} ({"-".join(LAT[v] for v in C[i:i + k])})  ...  p{UNS[j]["page"]} {"".join(GP[v] for v in C[j:j + k])}  gap {j - i}')
