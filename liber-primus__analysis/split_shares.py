"""Split/share theory (user): the unsolved text is two parts of one plaintext; recombining the right parts (difference or
sum mod 29) gives the plaintext. Prompted by aligning the two DJU BEI copies (p42 = unsolved-folder 27, p70 = folder 55)
and subtracting the runes before them, which gives G D T R U TH E B X then six F (zeros).
(1) Extend that alignment: 120 runes before each copy, difference both ways and sum, as Latin; IoC of each.
(2) Every lag L: IoC of d_L[i] = c[i+L] - c[i] and s_L[i] = c[i+L] + c[i] (mod 29) over the overlap; English would give
    ~1.7 over long overlaps. Report the top lags against the scan-wide expectation; L = 6395 (the DJU BEI gap) singled out.
(3) Page pairing: folder page k with page k+28 (k = 0..27), aligned at page start and at page end; IoC of the pooled
    differences/sums vs the same with k+27 and k+29."""
import os, sys, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lp_common import UNS, LAT, GP
C = np.array([r['c'] for r in UNS]); PG = np.array([r['page'] for r in UNS]); N = len(C)
def ioc(x):
    c = np.bincount(x, minlength=29); n = c.sum(); return (c * (c - 1)).sum() / max(n * (n - 1), 1) * 29
s = ''.join(GP[v] for v in C); a, b = [i for i in range(N - 5) if s.startswith('ᛞᛄᚢᛒᛖᛁ', i)]
print(f'DJU BEI at rune {a} (page {PG[a]}) and {b} (page {PG[b]}); gap {b - a}')
for back in (15, 40, 120):
    A = C[a - back + 6:a + 6]; B = C[b - back + 6:b + 6]
    for name, x in (('A-B', (A - B) % 29), ('B-A', (B - A) % 29), ('A+B', (A + B) % 29)):
        print(f'   last {back:3d} runes  {name}: IoC {ioc(x):.3f}  {"-".join(LAT[v] for v in x[-min(back, 40):])}')
print('\n(2) lag scan: IoC of c[i+L] - c[i] and c[i+L] + c[i], overlap >= 300 runes')
rows = []
for L in range(1, N - 300):
    d = (C[L:] - C[:-L]) % 29; sm = (C[L:] + C[:-L]) % 29
    rows.append((L, ioc(d), ioc(sm), N - L))
R = np.array(rows)
for col, name in ((1, 'difference'), (2, 'sum')):
    v = R[:, col]; n = R[:, 3]
    z = (v - 1) / np.sqrt(2 * 28 / (n * (n - 1)))
    top = np.argsort(-z)[:6]
    print(f'   {name}: top lags {[(int(R[i, 0]), round(float(v[i]), 4), round(float(z[i]), 2)) for i in top]}; lag 6395: IoC {v[6394]:.4f}, z {z[6394]:+.2f}')
print(f'   (about {len(R)} lags per scan: the largest z expected by chance is about +4.3; English over the overlap would be IoC ~1.7)')
print('\n(3) page pairing (unsolved-folder page k = page - 15)')
pages = {p: C[PG == p] for p in np.unique(PG)}
fold = {p - 15: v for p, v in pages.items()}
for shift in (27, 28, 29):
    for align in ('start', 'end'):
        ds, ss = [], []
        for k in range(0, 56 - shift):
            if k not in fold or k + shift not in fold: continue
            A, B = fold[k], fold[k + shift]; m = min(len(A), len(B))
            A, B = (A[:m], B[:m]) if align == 'start' else (A[-m:], B[-m:])
            ds.append((B - A) % 29); ss.append((B + A) % 29)
        print(f'   page k with k+{shift}, aligned at page {align}: difference IoC {ioc(np.concatenate(ds)):.4f}, sum IoC {ioc(np.concatenate(ss)):.4f}  ({sum(len(x) for x in ds)} runes)')
