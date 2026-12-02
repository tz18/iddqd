"""Words as base-29 numbers: rune indices 0..28 as digits (F = 0), most significant first ('big') and the reverse
('little'); also digits 1..29. For unsolved ciphertext words (and solved plaintext words for comparison): prime rate vs
random rune strings of the same lengths; words whose value is a notable Cicada number; DJU and BEI and DJU BEI."""
import sys, os, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lp_common import UNS, R, d, LAT, GP
def isprime(n):
    if n < 2: return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0: return n == p
    dd, s = n - 1, 0
    while dd % 2 == 0: dd //= 2; s += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        x = pow(a, dd, n)
        if x in (1, n - 1): continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1: break
        else: return False
    return True
def val(w, order, base1):
    ds = [int(x) + base1 for x in (w if order == "big" else w[::-1])]; v = 0
    for x in ds: v = v * 29 + x
    return v
def words(rs, f):
    g = collections.OrderedDict()
    for r in rs: g.setdefault(r['word'], []).append(r[f])
    return list(g.values())
U = words(UNS, 'c'); S = words([r for r in R if d['segments'][r['seg']]['solved']], 'p')
rng = np.random.default_rng(29); allc = np.array([r['c'] for r in UNS])
NOTABLE = {3301, 1033, 761, 1729, 503, 509, 2, 3, 13, 29, 109, 1231507051321, 845145127, 3258, 6395, 1279, 126, 42, 288, 15876}
for order in ('big', 'little'):
    for b1 in (0, 1):
        pr = np.mean([isprime(val(w, order, b1)) for w in U if len(w) >= 2])
        null = [np.mean([isprime(val(list(rng.choice(allc, len(w))), order, b1)) for w in U if len(w) >= 2]) for _ in range(30)]
        sp = np.mean([isprime(val(w, order, b1)) for w in S if len(w) >= 2])
        hits = [(''.join(GP[x] for x in w), val(w, order, b1)) for w in U if val(w, order, b1) in NOTABLE]
        print(f'{order:6s} digits {b1}..{28 + b1}: prime share unsolved {pr:.3f} (random runes {np.mean(null):.3f} +/- {np.std(null):.3f}) | solved plaintext {sp:.3f} | notable values in unsolved: {hits}')
dju, bei = [23, 11, 1], [17, 18, 10]
for order in ('big', 'little'):
    for b1 in (0, 1):
        a, b, ab = val(dju, order, b1), val(bei, order, b1), val(dju + bei, order, b1)
        print(f'DJU / BEI / DJUBEI ({order}, digits from {b1}): {a} {"prime" if isprime(a) else ""} / {b} {"prime" if isprime(b) else ""} / {ab} {"prime" if isprime(ab) else ""}')
