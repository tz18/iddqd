"""Follow-up to prime_clause_mechanism.py.
A. Fix-up footprint at every position of the unsolved short clauses (<= 31 runes): 1st-4th, middle, last four, and
   five relative-position bins. For each, the rune value (grouped 4 ways: value mod 3 class x small/large) in prime vs
   non-prime short clauses; chi2 and permutation p (prime labels shuffled among short clauses, 2000 draws).
B. Mod-3 mix: GP values are 1 mod 3 (O C W I J P B E L NG A Y EA), 2 mod 3 (the other 15) or 0 (U = 3 only).
   Per clause: share of class-1 runes; short vs long vs the whole text; and the spread of class-1 counts across clauses
   vs the binomial spread (overdispersion). Also sum mod 3 of words and lines, for comparison."""
import os, sys, collections
import numpy as np
from scipy.stats import chi2_contingency, binom
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lp_common import UNS, VAL, PR, LAT
V = np.array(VAL); ISP = np.zeros(200000, bool); ISP[PR] = True; rng = np.random.default_rng(31)
C1 = np.array([v % 3 == 1 for v in VAL]); C0 = np.array([v % 3 == 0 for v in VAL])
cl = collections.OrderedDict()
for r in UNS: cl.setdefault(r['clause'], []).append(r['c'])
CL = [np.array(c) for c in cl.values()]; short = [c for c in CL if len(c) <= 31]; long_ = [c for c in CL if len(c) > 31]
isp = np.array([ISP[V[c].sum()] for c in short])
def grp(x): v = V[x]; return (v % 3 == 1).astype(int) * 2 + (v > 50).astype(int)
def test(vals):
    tab = np.array([[np.sum((vals == k) & isp), np.sum((vals == k) & ~isp)] for k in range(4)])
    st = chi2_contingency(tab + 0.5)[0]
    perm = [chi2_contingency(np.array([[np.sum((vals == k) & p), np.sum((vals == k) & ~p)] for k in range(4)]) + 0.5)[0] for p in (rng.permutation(isp) for _ in range(2000))]
    return st, np.mean(np.array(perm) >= st)
print(f'A. fix-up footprint, {len(short)} short clauses ({isp.sum()} prime)')
pos = [('1st', lambda c: c[0]), ('2nd', lambda c: c[1]), ('3rd', lambda c: c[2]), ('4th', lambda c: c[3]),
       ('middle', lambda c: c[len(c) // 2]), ('4th-last', lambda c: c[-4]), ('3rd-last', lambda c: c[-3]), ('2nd-last', lambda c: c[-2]), ('last', lambda c: c[-1])]
for name, f in pos:
    ok = np.array([len(c) >= 4 for c in short])
    vals = np.array([grp(f(c)) if len(c) >= 4 else -1 for c in short]); st, p = test(vals)
    print(f'   {name:9s} chi2 {st:5.2f}  permutation p {p:.3f}')
print('   relative-position bins (all runes in the bin pooled per clause: share of class-1 runes, prime vs non-prime):')
for b in range(5):
    sh = np.array([np.mean(C1[c[int(len(c) * b / 5):max(int(len(c) * (b + 1) / 5), int(len(c) * b / 5) + 1)]]) for c in short])
    d = sh[isp].mean() - sh[~isp].mean(); perm = [sh[p].mean() - sh[~p].mean() for p in (rng.permutation(isp) for _ in range(2000))]
    print(f'     bin {b} ({b * 20}-{(b + 1) * 20}%): class-1 share prime {sh[isp].mean():.3f} vs non-prime {sh[~isp].mean():.3f}, two-sided p {np.mean(np.abs(perm) >= abs(d)):.3f}')
print('\nB. mod-3 mix')
allc = np.array([r['c'] for r in UNS]); p1 = C1[allc].mean(); p0 = C0[allc].mean()
print(f'   whole text: class-1 share {p1:.4f} (13/29 = {13 / 29:.4f} if flat), U share {p0:.4f}')
for lab, cls in (('short clauses', short), ('long clauses', long_), ('prime short', [c for c, p in zip(short, isp) if p]), ('non-prime short', [c for c, p in zip(short, isp) if not p])):
    x = np.concatenate(cls); k = C1[x].sum(); n = len(x)
    print(f'   {lab:16s} runes {n:5d}  class-1 share {k / n:.4f}  (z vs text {(k - n * p1) / np.sqrt(n * p1 * (1 - p1)):+.2f})  U share {C0[x].mean():.4f}')
for lab, cls in (('short', short), ('long', long_)):
    n1 = np.array([C1[c].sum() for c in cls]); n = np.array([len(c) for c in cls])
    disp = np.sum((n1 - n * p1) ** 2 / (n * p1 * (1 - p1))) / len(cls)
    nl = []
    for _ in range(2000):
        m = np.array([rng.binomial(L, p1) for L in n]); nl.append(np.sum((m - n * p1) ** 2 / (n * p1 * (1 - p1))) / len(cls))
    print(f'   {lab:5s} clauses: dispersion of class-1 counts {disp:.2f} (1.00 = binomial; null 95% range {np.percentile(nl, 2.5):.2f}-{np.percentile(nl, 97.5):.2f})')
# (n1 - n2) mod 3 equals the sum mod 3 apart from U; show both for short clauses
n1 = np.array([C1[c].sum() for c in short]); n2 = np.array([(~C1[c] & ~C0[c]).sum() for c in short])
print('   short clauses: (n1 - n2) mod 3 counts', np.bincount((n1 - n2) % 3, minlength=3).tolist(), '| sum mod 3 counts', np.bincount(np.array([V[c].sum() % 3 for c in short]), minlength=3).tolist())
for unit in ('word', 'line'):
    g = collections.OrderedDict()
    for r in UNS: g.setdefault(r[unit] if unit == 'word' else (r['page'], r['line']), []).append(r['c'])
    s = np.array([V[np.array(c)].sum() % 3 for c in g.values()]); L = [len(c) for c in g.values()]
    nl = np.array([np.mean(V[rng.choice(allc, sum(L))][np.repeat(np.arange(len(L)), L)].reshape(-1)[:0].sum() if False else 0) for _ in range(1)])
    sims = []
    for _ in range(300):
        x = V[rng.choice(allc, sum(L))]; idx = np.r_[0, np.cumsum(L)[:-1]]; sims.append(np.mean(np.add.reduceat(x, idx) % 3 == 0))
    print(f'   {unit}s: share of sums divisible by 3 {np.mean(s == 0):.4f} (null {np.mean(sims):.4f} +/- {np.std(sims):.4f})')
