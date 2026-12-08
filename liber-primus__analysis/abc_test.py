"""abc conjecture test. For coprime a + b = c, rad = product of distinct primes of abc, quality q = log c / log rad(abc);
an 'abc hit' has q > 1 (rare). LP numbers: Gematria Primus sums of words / clauses / lines (cipher runes; for solved
pages also plaintext). Triples: adjacent units (a, b, c = a + b), and exact sum relations (unit_i + unit_(i+1) = unit_(i+2)).
Null: the same units in shuffled order (keeps every number, breaks adjacency), 500 shuffles.
Also: the highest-quality triple anywhere, and whether any adjacent pair reaches the famous best known q (1.6299)."""
import numpy as np
from lp_common import UNS, R, VAL
N = 3_000_000
spf = np.arange(N); spf[:2] = 1
for i in range(2, int(N ** .5) + 1):
    if spf[i] == i: spf[i * i::i] = np.where(spf[i * i::i] == np.arange(i * i, N, i), i, spf[i * i::i])
def rad(n):
    r = 1
    while n > 1:
        p = spf[n]; r *= p
        while n % p == 0: n //= p
    return r
RADC = {}
def q(a, b):
    c = a + b
    if np.gcd(a, b) != 1 or c >= N: return None
    ra = RADC.get(a) or RADC.setdefault(a, rad(a)); rb = RADC.get(b) or RADC.setdefault(b, rad(b)); rc = RADC.get(c) or RADC.setdefault(c, rad(c))
    return np.log(c) / np.log(ra * rb * rc)
def units(recs, key, field):
    out, cur, last = [], 0, None
    for r in recs:
        if r[field] is None: continue
        k = key(r)
        if k != last and last is not None: out.append(cur); cur = 0
        cur += VAL[r[field]]; last = k
    out.append(cur); return np.array(out)
def stats(x):
    qs = [q(int(a), int(b)) for a, b in zip(x[:-1], x[1:])]; qs = np.array([v for v in qs if v is not None])
    exact = int(np.sum(x[:-2] + x[1:-1] == x[2:]))
    return np.sum(qs > 1), qs.mean(), qs.max(), exact, len(qs)
rng = np.random.default_rng(3301)
SETS = {'unsolved cipher': (UNS, 'c'), 'solved cipher': ([r for r in R if r['p'] is not None], 'c'),
        'solved plaintext': ([r for r in R if r['p'] is not None], 'p')}
KEYS = {'words': lambda r: (r['page'], r['word']), 'clauses': lambda r: (r['page'], r['clause']), 'lines': lambda r: (r['page'], r['line'])}
for sname, (recs, field) in SETS.items():
    for uname, key in KEYS.items():
        x = units(recs, key, field); h, mq, Mq, ex, n = stats(x)
        null = np.array([stats(rng.permutation(x))[:4] for _ in range(500 if uname == 'words' else 200)])
        print(f'{sname:17s} {uname:7s} n={len(x):5d} coprime adjacent pairs {n:5d}: abc hits {h:3d} (shuffled {null[:, 0].mean():5.1f}±{null[:, 0].std():.1f}, '
              f'P(>=) {np.mean(null[:, 0] >= h):.3f}) | mean q {mq:.3f} (shuf {null[:, 1].mean():.3f}) | max q {Mq:.3f} (shuf max mean {null[:, 2].mean():.3f}) | '
              f'exact a+b=c {ex} (shuf {null[:, 3].mean():.1f}, P(>=) {np.mean(null[:, 3] >= ex):.3f})', flush=True)
# best triples in the unsolved words
x = units(UNS, KEYS['words'], 'c'); best = sorted(((q(int(a), int(b)) or 0, int(a), int(b), i) for i, (a, b) in enumerate(zip(x[:-1], x[1:]))), reverse=True)[:5]
print('best adjacent unsolved word triples (q, a, b, c, word index):', [(round(v, 3), a, b, a + b, i) for v, a, b, i in best])
