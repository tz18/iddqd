"""Do LP data match points on Ed448 / Curve448 ('Goldilocks', p = 2^448 - 2^224 - 1)? Membership check only.
Ed448 (RFC 8032): x^2 + y^2 = 1 + d x^2 y^2, d = -39081; a point is 57 bytes: y little-endian in 56 bytes, last byte
0x00 or 0x80 (x sign). Random 57 bytes decode with chance ~1/128 * 1/2. A bare y (< p) is valid when
(y^2 - 1)/(d y^2 - 1) is a square (~1/2). Curve448 (RFC 7748): v^2 = u^3 + 156326 u^2 + u; u on the curve rather than its
twist ~1/2.
Data: (1) the 256-byte base-60 block of pages 64-66 (as in ec_points.py), every byte offset, both byte orders;
(2) unsolved rune stream as base-29 integers of 92 runes (29^92 < 2^447), every one of the 92 alignments.
Sanity: RFC 8032 base point must be on the curve."""
import json, os, string
import numpy as np
from math import comb
from lp_common import UNS
p = 2 ** 448 - 2 ** 224 - 1; d = -39081 % p; A = 156326
def sq(v): v %= p; return v == 0 or pow(v, (p - 1) // 2, p) == 1
def ed_y_ok(y): return y < p and sq((y * y - 1) * pow((d * y * y - 1) % p, -1, p))
def mont_ok(u): return u < p and sq(u ** 3 + A * u * u + u)
def binom_tail(k, n, q=0.5): return sum(comb(n, i) * q ** i * (1 - q) ** (n - i) for i in range(k, n + 1))
Gx = 224580040295924300187604334099896036246789641632564134246125461686950415467406032909029192869357953282578032075146446173674602635247710
Gy = 298819210078481492676017930443930673437544040154080242095928241372331506189835876003536878655418784733982303233503462500531545062832660
print('sanity: RFC 8032 base point on Ed448:', (Gx * Gx + Gy * Gy - 1 - d * Gx * Gx * Gy * Gy) % p == 0, '| y-test says valid:', ed_y_ok(Gy))
# ---- (1) 256-byte block
ROOT = '..'
dd = json.load(open(os.path.join(ROOT, 'liber-primus__explorer', 'data', 'lp.json')))
grp = []
for pg in dd['pages']:
    if pg['page'] in (64, 65, 66):
        for l in pg['lines']:
            grp += [g for g in ''.join(t[1] if t[0] in 'hn' else ' ' for t in l['t']).split() if len(g) == 2]
AL = (string.digits + string.ascii_uppercase + string.ascii_lowercase)[:60]
B = bytes(AL.index(a) * 60 + AL.index(b) for a, b in grp); assert len(B) == 256
print('\n(1) 256-byte base-60 block (pages 64-66)')
for name, data in (('as written', B), ('reversed', B[::-1])):
    enc = [o for o in range(256 - 56) if B and data[o + 56] in (0, 0x80) and ed_y_ok(int.from_bytes(data[o:o + 56], 'little'))]
    print(f'  {name}: RFC 8032 57-byte encodings valid at {len(enc)} of {256 - 56} offsets (chance ~{(256 - 56) / 256:.1f}) {enc}')
    for endian in ('little', 'big'):
        ys = [ed_y_ok(int.from_bytes(data[o:o + 56], endian)) for o in range(0, 256 - 55)]
        us = [mont_ok(int.from_bytes(data[o:o + 56], endian)) for o in range(0, 256 - 55)]
        al_y = [ed_y_ok(int.from_bytes(data[o:o + 56], endian)) for o in range(0, 224, 56)]
        al_u = [mont_ok(int.from_bytes(data[o:o + 56], endian)) for o in range(0, 224, 56)]
        print(f'   {endian:6s}-endian 56-byte chunks: aligned (4 chunks) Ed448 y valid {sum(al_y)}/4, Curve448 u on curve {sum(al_u)}/4 (chance 2 each); '
              f'all {len(ys)} offsets: y {sum(ys)}, u {sum(us)} (chance ~{len(ys) / 2:.0f}; overlapping, not independent)')
    pts = [(int.from_bytes(data[o:o + 56], 'little'), int.from_bytes(data[o + 56:o + 112], 'little')) for o in (0, 112)]
    print(f'   (X, Y) pairs of 56-byte coordinates on Ed448: {sum((X * X + Y * Y - 1 - d * X * X * Y * Y) % p == 0 for X, Y in pts)}/2 (chance ~2^-448)')
# ---- (2) rune stream as 448-bit numbers
c = [r['c'] for r in UNS]
print(f'\n(2) unsolved rune stream ({len(c)} runes) as base-29 integers of 92 runes')
worst = []
for order in ('first rune most significant', 'first rune least significant'):
    res = []
    for a in range(92):
        ch = [c[i:i + 92] for i in range(a, len(c) - 91, 92)]
        vals = [int(''.join(np.base_repr(x, 29) for x in (q if order.startswith('first rune most') else q[::-1])), 29) for q in ch]
        y = sum(ed_y_ok(v) for v in vals); u = sum(mont_ok(v) for v in vals); n = len(vals)
        res.append((y, u, n))
    ys = np.array([r[0] for r in res]); us = np.array([r[1] for r in res]); n = res[0][2]
    print(f'  {order}: {n} chunks per alignment; Ed448 y valid: mean {ys.mean():.1f} (chance {n / 2:.1f}), range {ys.min()}-{ys.max()}; '
          f'Curve448 u on curve: mean {us.mean():.1f}, range {us.min()}-{us.max()}')
    best = max(max(ys), max(us)); print(f'    best alignment: {best}/{n}, one-sided P {binom_tail(best, n):.3f} for a single alignment '
                                         f'(best of {2 * 92} alignment x curve choices; ~{min(1, 184 * binom_tail(best, n)):.2f} after correction)')
