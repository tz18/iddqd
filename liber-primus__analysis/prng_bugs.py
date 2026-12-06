"""Can one bug in a standard PRNG pipeline give the unsolved doublet rate (0.66%, 95% range 0.52-0.81%) with flat
output and memoryless doublet positions? Each variant runs on MT19937 (Python's random) and, where it matters, a
Blum Blum Shub generator; 200,000 runes each. Also: are the unsolved doublet positions memoryless?"""
import random, numpy as np
from scipy import stats
from lp_common import UNS
N = 200000

class BBS:   # x <- x^2 mod M, M = p*q with p, q = 3 mod 4; 32-bit output from 32 squarings' low bits
    def __init__(self, seed):
        p, q = 1000000007, 1000000123   # both prime; p = 3 mod 4, q = 3 mod 4
        assert p % 4 == 3 and q % 4 == 3
        self.M = p * q; self.x = (seed * seed + 3301) % self.M
    def getrandbits(self, k):
        v = 0
        for _ in range(k): self.x = self.x * self.x % self.M; v = (v << 1) | (self.x & 1)
        return v

def rune(g): return g.getrandbits(32) % 29
def variants(g):
    out = {}
    # correct no-repeat
    s, last = [], -1
    for _ in range(N):
        r = rune(g)
        while r == last: r = rune(g)
        s.append(r); last = r
    out['no-repeat, correct (while)'] = s
    # bug: if instead of while (reroll once)
    s, last = [], -1
    for _ in range(N):
        r = rune(g)
        if r == last: r = rune(g)
        s.append(r); last = r
    out['bug: "if" instead of "while" (reroll once)'] = s
    # step generator, off-by-one modulus: prev + 1 + r % 29 (intended % 28)
    s, x = [], 0
    for _ in range(N): x = (x + 1 + g.getrandbits(32) % 29) % 29; s.append(x)
    out['bug: step 1 + r%29 (intended r%28)'] = s
    # step generator, C signed modulo: r signed 32-bit, C '%' truncates toward zero
    s, x = [], 0
    for _ in range(N):
        r = g.getrandbits(32); r = r - 2 ** 32 if r >= 2 ** 31 else r
        m = abs(r) % 28 * (1 if r >= 0 else -1)
        x = (x + 1 + m) % 29; s.append(x)
    out['bug: step 1 + r%28 with signed r (C)'] = s
    # no-repeat on 5-bit values, then folded onto 29 runes (32 -> 29: values 29,30,31 -> runes 0,1,2)
    s, last = [], -1
    for _ in range(N):
        r = g.getrandbits(5)
        while r == last: r = g.getrandbits(5)
        last = r; s.append(r % 29)
    out['no-repeat on 5-bit values, folded mod 29'] = s
    # no-repeat with "last" reset every 5 runes (block bug)
    s, last = [], -1
    for i in range(N):
        if i % 5 == 0: last = -1
        r = rune(g)
        while r == last: r = rune(g)
        s.append(r); last = r
    out['bug: no-repeat memory reset every 5 runes'] = s
    out['no bug (plain)'] = [rune(g) for _ in range(N)]
    return out

def describe(s):
    s = np.array(s); d = np.where(s[1:] == s[:-1])[0]
    f = np.bincount(s, minlength=29); e = len(s) / 29
    chi = ((f - e) ** 2 / e).sum() * 12956 / len(s)          # scaled to the unsolved length
    res = min(stats.chisquare(np.bincount(d % k, minlength=k)).pvalue for k in range(2, 13)) if len(d) > 30 else float('nan')
    return f'doublets {len(d)/len(s)*100:5.2f}% | chi2 (scaled to 12,956 runes) {chi:6.0f} | min residue p (k 2-12) {res:.3g}'

for name, g in (('MT19937', random.Random(3301)), ('Blum Blum Shub', BBS(3301))):
    print(f'== {name}')
    for k, s in variants(g).items(): print(f'  {k:46s} {describe(s)}')

c = np.array([r['c'] for r in UNS]); pg = np.array([r['page'] for r in UNS])
pos = np.where((c[1:] == c[:-1]) & (pg[1:] == pg[:-1]))[0] + 1; gaps = np.diff(pos)
print('\nUnsolved doublet positions (86):')
print(f'  gaps mean {gaps.mean():.1f}, sd {gaps.std():.1f} (memoryless: sd ~ mean); KS vs exponential p {stats.kstest(gaps, "expon", args=(0, gaps.mean())).pvalue:.2f}')
ps = []
for k in range(2, 13):
    for name, idx in (('stream', pos), ('page', np.array([i - np.where(pg == pg[i])[0][0] for i in pos])),
                      ('line', np.array([UNS[i]['col'] for i in pos]))):
        ps.append((stats.chisquare(np.bincount(idx % k, minlength=k)).pvalue, k, name))
print(f'  residues mod 2-12 in stream / page / line: {sum(p < .05 for p, _, _ in ps)} of {len(ps)} tests p < 0.05 '
      f'(chance ~{len(ps) * .05:.1f}); lowest {min(ps)[0]:.3f}')
