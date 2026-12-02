"""Factor GP sums and map prime factors back to runes (each rune's value is one of the first 29 primes, 2..109).
A sum is 'rune-factorable' (109-smooth) if every prime factor is <= 109; its factorization is then a multiset of runes.
For words, clauses, lines, pages, paragraphs and sections (unsolved ciphertext; solved plaintext and ciphertext):
share of rune-factorable sums vs the share among nearby integers (all integers within +-500 of each sum, a fair
baseline because smoothness depends strongly on size). Lists the factorable sums of paragraphs and sections, with the
runes in ascending order."""
import sys, os, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lp_common import R, UNS, VAL, LAT, d
V = np.array(VAL); PRIMES = VAL; IDX = {p: i for i, p in enumerate(PRIMES)}
def factors(n):
    f, m = [], n
    for p in PRIMES:
        while m % p == 0: f.append(p); m //= p
    return f, m == 1
def smooth(n): return factors(n)[1]
def runes(n): return '-'.join(LAT[IDX[p]] for p in factors(n)[0])
def baseline(sums, w=500):
    return np.mean([np.mean([smooth(k) for k in range(max(2, s - w), s + w + 1)]) for s in sums]) if sums else 0
sol = [r for r in R if d['segments'][r['seg']]['solved']]
def group(rs, key, f):
    g = collections.OrderedDict()
    for r in rs: g.setdefault(key(r), []).append(r[f])
    return [int(V[np.array(v)].sum()) for v in g.values()]
KEYS = {'word': lambda r: r['word'], 'clause': lambda r: r['clause'], 'line': lambda r: (r['page'], r['line']),
        'page': lambda r: r['page'], 'paragraph': lambda r: (r['seg'], r['para']), 'section': lambda r: r['seg']}
print(f'{"text":22s} {"unit":10s} {"n":>5s} {"rune-factorable":>16s} {"nearby integers":>16s}')
for tname, rs, f in (('unsolved ciphertext', UNS, 'c'), ('solved plaintext', sol, 'p'), ('solved ciphertext', sol, 'c')):
    for u, key in KEYS.items():
        sums = group(rs, key, f); obs = np.mean([smooth(s) for s in sums])
        base = baseline(sums if len(sums) < 400 else list(np.random.default_rng(0).choice(sums, 400, replace=False)))
        print(f'{tname:22s} {u:10s} {len(sums):5d} {obs:16.3f} {base:16.3f}')
print('\nrune-factorable paragraph and section sums (runes in ascending order of value):')
for tname, rs, f in (('unsolved', UNS, 'c'), ('solved pt', sol, 'p')):
    for u in ('paragraph', 'section'):
        g = collections.OrderedDict()
        for r in rs: g.setdefault(KEYS[u](r), []).append(r[f])
        for k, v in g.items():
            s = int(V[np.array(v)].sum())
            if smooth(s): print(f'   {tname:9s} {u:9s} {str(k):10s} sum {s:7d} -> {runes(s)}')
