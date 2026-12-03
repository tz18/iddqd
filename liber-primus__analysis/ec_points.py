"""Elliptic-curve readings of the unsolved pages, beyond rune pairs over F_29 (ec_pairs.py).

Part 1: number pairs as points on ANY curve y^2 = x^3 + a x + b over F_p, exact search over all (a, b):
  for fixed a every point fixes b = y^2 - x^3 - a x, so the best curve = max over a of the commonest b (O(p n)).
  Statistic: most points on one non-singular curve. Null: same values with y's shuffled (200 shuffles), same search.
  Point sets: consecutive word GP sums, clause GP sums, paragraph GP sums (non-overlapping pairs, both phases);
  base-60 digit pairs of the 2048-bit block (pages 64-66) and its byte pairs.
  Primes: 29, 59, 61, 109, 251, 257, 1033, 3301, and the smallest prime above the largest value (values not reduced).
Part 2: the 256-byte base-60 block as standard curve data: 8 x 32-byte chunks (big and little endian), as
  - secp256k1 / P-256 x-coordinates (valid if x^3+ax+b is a square; chance 1/2 each),
  - 4 uncompressed (X, Y) points on secp256k1 / P-256 (chance ~2^-256 each),
  - Curve25519 u-coordinates on the curve rather than the twist (chance 1/2), Ed25519 compressed points (chance 1/2).
"""
import os, json, string, math
import numpy as np
from collections import defaultdict
from lp_common import UNS, VAL
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
rng = np.random.default_rng(1)

def isprime(n): return n > 1 and all(n % d for d in range(2, int(n ** .5) + 1))
def nextprime(n):
    while not isprime(n): n += 1
    return n

def best_curve(x, y, p):
    x = np.asarray(x, np.int64) % p; y = np.asarray(y, np.int64) % p
    r = (y * y - x * x % p * x) % p
    best = (0, None, None)
    for a in range(p):
        b = (r - a * x) % p
        cnt = np.bincount(b, minlength=p)
        for bb in np.argsort(cnt)[::-1][:3]:
            if (4 * a ** 3 + 27 * int(bb) ** 2) % p: break
        if cnt[bb] > best[0]: best = (int(cnt[bb]), a, int(bb))
    return best

def test(label, vals, primes, nsh=200):
    vals = list(vals)
    for phase in (0, 1):
        v = vals[phase:]; n = len(v) // 2
        x = np.array(v[0:2 * n:2]); y = np.array(v[1:2 * n:2])
        for p in primes:
            k, a, b = best_curve(x, y, p)
            sh = [best_curve(x, rng.permutation(y), p)[0] for _ in range(nsh)]
            pv = (1 + sum(s >= k for s in sh)) / (nsh + 1)
            print(f'  {label:34s} phase {phase} p={p:5d} pairs {n:5d}: best curve a={a},b={b} holds {k:3d}'
                  f' | shuffled max mean {np.mean(sh):.1f}, 95% {np.percentile(sh, 95):.0f} | p-value {pv:.3f}')

def sums(key):
    s = defaultdict(int); order = []
    for r in UNS:
        if r[key] not in s: order.append(r[key])
        s[r[key]] += VAL[r['c']]
    return [s[k] for k in order]

W, C, P = sums('word'), sums('clause'), sums('para')
print('Part 1: number pairs as points on the best curve over F_p (all a, b searched)')
for label, v, nsh in (('word GP sums', W, 40), ('clause GP sums', C, 200), ('paragraph GP sums', P, 200)):
    print(f' {label}: {len(v)} values, max {max(v)}')
    test(label, v, sorted({29, 59, 61, 109, 251, 257, 1033, 3301} | ({nextprime(max(v) + 1)} if max(v) < 3301 else set())), nsh)

d = json.load(open(os.path.join(ROOT, 'liber-primus__explorer', 'data', 'lp.json')))
grp = []
for pg in d['pages']:
    if pg['page'] in (64, 65, 66):
        for l in pg['lines']:
            grp += [g for g in ''.join(t[1] if t[0] in 'hn' else ' ' for t in l['t']).split() if len(g) == 2]
A = (string.digits + string.ascii_uppercase + string.ascii_lowercase)[:60]
digits = [A.index(c) for g in grp for c in g]
B = bytes(A.index(a) * 60 + A.index(b) for a, b in grp); assert len(B) == 256
print(' base-60 block: digit pairs (each 2-char group = one point)')
test('base-60 digit pairs', digits, [59, 61])
print(' base-60 block: byte pairs')
test('bytes', list(B), [251, 257])

print('\nPart 2: the 256-byte block as standard elliptic-curve data')
curves = {'secp256k1': (2 ** 256 - 2 ** 32 - 977, 0, 7),
          'P-256': (2 ** 256 - 2 ** 224 + 2 ** 192 + 2 ** 96 - 1, -3,
                    0x5ac635d8aa3a93e7b3ebbd55769886bc651d06b0cc53b0f63bce3c3e27d2604b)}
def issq(v, p): v %= p; return v == 0 or pow(v, (p - 1) // 2, p) == 1
for endian in ('big', 'little'):
    ch = [int.from_bytes(B[i:i + 32], endian) for i in range(0, 256, 32)]
    print(f' 32-byte chunks, {endian}-endian:')
    for name, (p, a, b) in curves.items():
        xv = ['x' if c < p and issq(c ** 3 + a * c + b, p) else '.' for c in ch]
        pts = [(ch[i], ch[i + 1]) for i in range(0, 8, 2)]
        on = [X < p and Y < p and (Y * Y - X ** 3 - a * X - b) % p == 0 for X, Y in pts]
        print(f'   {name:9s} valid x-coords: {"".join(xv)} ({xv.count("x")}/8, chance 4)   (X,Y) points on curve: {sum(on)}/4')
    p25 = 2 ** 255 - 19
    u = [c % 2 ** 255 for c in ch]
    mont = ['x' if issq(v ** 3 + 486662 * v * v + v, p25) else '.' for v in u]
    dd = (-121665 * pow(121666, -1, p25)) % p25
    ed = []
    for c in ch:
        yy = c % 2 ** 255
        ed.append('x' if yy < p25 and issq((yy * yy - 1) * pow((dd * yy * yy + 1) % p25, -1, p25), p25) else '.')
    print(f'   Curve25519 u on curve (not twist): {"".join(mont)} ({mont.count("x")}/8)   Ed25519 decompresses: {"".join(ed)} ({ed.count("x")}/8)')
