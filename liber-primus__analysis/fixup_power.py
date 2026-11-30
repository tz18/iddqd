"""(1) Power of the fix-up footprint test (prime_clause_mechanism*.py). Simulate short clauses with the real lengths and
runes drawn from the unsolved text; tune just enough non-prime clauses to raise the prime count from chance to 18, by
changing the rune at one fixed position (the last) with rule (a) the lowest rune index that makes the sum prime, or
(b) a random rune among those that make it prime. Then run the same test (rune value group at that position, prime vs
non-prime, chi2 permutation p < 0.05) and count how often it detects the tuning.
(2) The U (value 3) shortage seen post hoc in prime short clauses (3 of 301): check it in units not used to find it -
prime-sum words, lines, and long clauses - against non-prime units of the same kind."""
import os, sys, collections
import numpy as np
from scipy.stats import chi2_contingency, poisson
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lp_common import UNS, VAL, PR
V = np.array(VAL); ISP = np.zeros(200000, bool); ISP[PR] = True; rng = np.random.default_rng(77)
cl = collections.OrderedDict()
for r in UNS: cl.setdefault(r['clause'], []).append(r['c'])
lens = [len(c) for c in cl.values() if len(c) <= 31]; allc = np.array([r['c'] for r in UNS])
def grp(x): v = V[x]; return int(v % 3 == 1) * 2 + int(v > 50)
def detect(clauses, isp, pos=-1, perms=300):
    vals = np.array([grp(c[pos]) for c in clauses])
    def st(p): return chi2_contingency(np.array([[np.sum((vals == k) & p), np.sum((vals == k) & ~p)] for k in range(4)]) + 0.5)[0]
    s0 = st(isp); return np.mean([st(rng.permutation(isp)) >= s0 for _ in range(perms)]) < 0.05
for rule in ('lowest index', 'random choice'):
    hits = 0; reps = 200
    for _ in range(reps):
        cls = [rng.choice(allc, L) for L in lens]; isp = np.array([ISP[V[c].sum()] for c in cls])
        order = rng.permutation(len(cls))
        for i in order:
            if isp.sum() >= 18: break
            if isp[i]: continue
            c = cls[i]; base = V[c].sum() - V[c[-1]]; ok = [r for r in range(29) if ISP[base + V[r]]]
            if not ok: continue
            c[-1] = ok[0] if rule == 'lowest index' else ok[rng.integers(len(ok))]; isp[i] = True
        hits += detect(cls, isp)
    print(f'(1) fix-up at the last rune, rule "{rule}": detected in {hits}/{reps} simulations (power {hits / reps:.2f})')
print('\n(2) U share in prime vs non-prime units (units not used to spot it)')
pU = np.mean(allc == 1)
for unit in ('word', 'line', 'long clause'):
    g = collections.OrderedDict()
    for r in UNS:
        if unit == 'word': k = r['word']
        elif unit == 'line': k = (r['page'], r['line'])
        else: k = r['clause']
        g.setdefault(k, []).append(r['c'])
    units = [np.array(c) for c in g.values()]
    if unit == 'long clause': units = [c for c in units if len(c) > 31]
    pr = [c for c in units if ISP[V[c].sum()]]; npr = [c for c in units if not ISP[V[c].sum()]]
    a = np.concatenate(pr); b = np.concatenate(npr)
    print(f'   {unit:11s}: prime units {len(pr):4d}, U {np.sum(a == 1)}/{len(a)} = {np.mean(a == 1):.4f} (expected {len(a) * pU:.1f}, P(<=) {poisson.cdf(np.sum(a == 1), len(a) * pU):.3f}) | non-prime U share {np.mean(b == 1):.4f}')
