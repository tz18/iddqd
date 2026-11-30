"""How could short clauses have prime GP sums more often than chance? Three tests on the unsolved short clauses
(<= 31 runes; 54 clauses, 18 prime).
A. Fix-up footprint: is the first / last / second-last rune distributed differently in prime vs non-prime short
   clauses? (chi2 by rune value classes; permutation p by shuffling the prime labels among short clauses.) A
   'first value that makes it prime' rule would bias the fix-up rune.
B. Sum residues: distribution of short-clause sums mod 3, 5, 7 vs a null of the same clause lengths filled with
   runes drawn from the whole unsolved text (5000 draws). Also long clauses for comparison.
C. Depth: for each prime short clause, the share of single-rune substitutions (any position, any of 28 other runes)
   that keep the sum prime, vs the same share for chance-prime clauses in the null.
"""
import os, sys, collections
import numpy as np
from scipy.stats import chi2_contingency
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lp_common import UNS, VAL, PR, LAT
V = np.array(VAL); ISP = np.zeros(200000, bool); ISP[PR] = True; rng = np.random.default_rng(3)
cl = collections.OrderedDict()
for r in UNS: cl.setdefault(r['clause'], []).append(r['c'])
CL = [np.array(c) for c in cl.values()]; allc = np.array([r['c'] for r in UNS])
short = [c for c in CL if len(c) <= 31]; long_ = [c for c in CL if len(c) > 31]
isprime = np.array([ISP[V[c].sum()] for c in short])
print(f'short clauses {len(short)}, prime {isprime.sum()}; long clauses {len(long_)}')
# A
print('\nA. rune at a fixed position, prime vs non-prime short clauses (values grouped by GP value mod 6 class and by size)')
def grp(x):  # 4 groups by GP value: small/large x mod-3 class (all values but 3 are 1 or 2 mod 3)
    v = V[x]; return (v % 3 == 1).astype(int) * 2 + (v > 50).astype(int)
for name, idx in (('first rune', 0), ('second rune', 1), ('second-last rune', -2), ('last rune', -1)):
    g = np.array([grp(c[idx]) for c in short])
    tab = np.array([[np.sum((g == k) & isprime), np.sum((g == k) & ~isprime)] for k in range(4)])
    stat = chi2_contingency(tab + 0.5)[0]
    perm = [chi2_contingency(np.array([[np.sum((g == k) & p), np.sum((g == k) & ~p)] for k in range(4)]) + 0.5)[0]
            for p in (rng.permutation(isprime) for _ in range(2000))]
    print(f'   {name:17s} chi2 {stat:5.2f}  permutation p {np.mean(np.array(perm) >= stat):.3f}   counts [prime, non-prime] by group {tab.tolist()}')
# B
print('\nB. sum residues vs null (same clause lengths, runes drawn from the unsolved text)')
def resid(cls, m): return np.bincount(np.array([V[c].sum() % m for c in cls]), minlength=m)
for lab, cls in (('short', short), ('long', long_)):
    lens = [len(c) for c in cls]
    nulls = [[rng.choice(allc, L) for L in lens] for _ in range(5000)]
    for m in (2, 3, 5, 7):
        real = resid(cls, m); nl = np.array([resid(x, m) for x in nulls]); mu, sd = nl.mean(0), nl.std(0)
        z0 = (real[0] - mu[0]) / sd[0]
        print(f'   {lab:5s} mod {m}: real {real.tolist()} | null mean {np.round(mu, 1).tolist()} | multiples of {m}: z {z0:+.2f}')
# C
print('\nC. depth: share of single-rune substitutions that keep a prime sum prime')
def keep_share(c):
    s = V[c].sum(); tot = keep = 0
    for i in range(len(c)):
        for r in range(29):
            if r == c[i]: continue
            tot += 1; keep += ISP[s - V[c[i]] + V[r]]
    return keep / tot
real_d = [keep_share(c) for c, p in zip(short, isprime) if p]
null_d = []
lens = [len(c) for c in short]
while len(null_d) < 400:
    L = lens[rng.integers(len(lens))]; c = rng.choice(allc, L)
    if ISP[V[c].sum()]: null_d.append(keep_share(c))
print(f'   real prime short clauses: mean {np.mean(real_d):.3f} (n {len(real_d)}); chance-prime null: {np.mean(null_d):.3f} +/- {np.std(null_d) / np.sqrt(len(real_d)):.3f} (sd of a mean of {len(real_d)})')
# D. is the mod-3 deficit more than a side effect of the prime excess? Null conditioned on exactly 18 prime short clauses.
m3 = []
for _ in range(200000):
    s = [V[rng.choice(allc, L)].sum() for L in lens]
    if sum(ISP[x] for x in s) == 18: m3.append(sum(x % 3 == 0 for x in s))
    if len(m3) >= 300: break
m3 = np.array(m3)
print(f'\nD. null with exactly 18 prime short clauses ({len(m3)} draws): multiples of 3 {m3.mean():.1f} +/- {m3.std():.1f}; real 9 -> z {(9 - m3.mean()) / m3.std():+.2f}, p(<=9) {np.mean(m3 <= 9):.3f}')
