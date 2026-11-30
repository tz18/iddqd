"""Within-word 'n-lets' by section: same rune k apart inside one word (k = 2..15), per unsolved section and for
pages 69-70, on the raw ciphertext and on the autokey-removed stream d[i] = c[i] - c[i-1] (both runes inside one
word, d defined within the section). z against the rate expected from that section's own rune frequencies.
With 9 sections x 14 lags x 2 streams (252 tests) about 13 cells reach |z| > 2 by chance; report every |z| >= 2.5."""
import os, sys, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lp_common import UNS
C = np.array([r['c'] for r in UNS]); SEG = np.array([r['seg'] for r in UNS]); W = np.array([r['word'] for r in UNS])
PG = np.array([r['page'] for r in UNS])
D = np.r_[-1, (C[1:] - C[:-1]) % 29]; D[np.r_[True, SEG[1:] != SEG[:-1]]] = -1
def z_for(x, m, k):
    same_w = (W[k:] == W[:-k]) & m[k:] & m[:-k] & (x[k:] >= 0) & (x[:-k] >= 0)
    n = same_w.sum()
    if n < 20: return None, n
    v = x[m & (x >= 0)]; pe = ((np.bincount(v, minlength=29) / len(v)) ** 2).sum()
    eq = (x[k:] == x[:-k])[same_w].sum()
    return (eq - n * pe) / np.sqrt(n * pe * (1 - pe)), n
groups = [(f'seg {s}', SEG == s) for s in range(7, 16)] + [('pages 69-70', (PG == 69) | (PG == 70)), ('all unsolved', np.ones(len(C), bool))]
hits = []
for sname, x in (('raw', C), ('autokey-removed', D)):
    print(f'\n== {sname}: z by lag (rows: section; columns: k = 2..15)')
    print(f'{"":13s}' + ''.join(f'{k:>6d}' for k in range(2, 16)))
    for g, m in groups:
        row = []
        for k in range(2, 16):
            z, n = z_for(x, m, k)
            row.append(f'{z:+6.1f}' if z is not None else '     .')
            if z is not None and abs(z) >= 2.5 and g not in ('all unsolved',): hits.append((sname, g, k, round(z, 2), n))
        print(f'{g:13s}' + ''.join(row))
print('\ncells with |z| >= 2.5 (sections and pages 69-70):', hits)
print('expected by chance among ~280 cells: about', round(280 * 0.0124, 1), 'at |z| >= 2.5')
