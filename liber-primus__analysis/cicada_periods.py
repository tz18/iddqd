"""Periodical cicadas emerge every 13 or 17 years. Column IoC at periods 13, 17, 221 (= 13 x 17: two keys of periods
13 and 17 combined), 26, 34, 442, on the raw ciphertext and the autokey-removed stream (zeros kept and dropped), for the
whole unsolved text (continuous and restarting per section), each section, and pages 69-70. column IoC relative to the stream's own expected IoC,
z from a shuffle null; a scan of every period 2..400 on the whole text gives the search-wide context."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lp_common import UNS
C = np.array([r['c'] for r in UNS]); SEG = np.array([r['seg'] for r in UNS]); PG = np.array([r['page'] for r in UNS])
def colz(x, P):
    """column IoC divided by the stream's own expected IoC (1.0 = no periodicity, whatever the letter frequencies);
    z from a shuffle null of the same stream (40 permutations)"""
    def raw(y):
        tot = pairs = 0
        for j in range(P):
            c = np.bincount(y[j::P], minlength=29); k = c.sum(); tot += (c * (c - 1)).sum(); pairs += k * (k - 1)
        return tot / pairs
    f = np.bincount(x, minlength=29) / len(x); base = (f ** 2).sum()
    r = raw(x) / base; nl = np.array([raw(RNG.permutation(x)) / base for _ in range(40)])
    return r, (r - nl.mean()) / nl.std()
RNG = np.random.default_rng(5)
def streams(m):
    x = C[m]; dd = (x[1:] - x[:-1]) % 29; return {'raw': x, 'diff (zeros kept)': dd, 'diff (zeros dropped)': dd[dd != 0]}
groups = [('whole text', np.ones(len(C), bool))] + [(f'seg {s}', SEG == s) for s in range(7, 16) if (SEG == s).sum() > 200] + [('pages 69-70', (PG == 69) | (PG == 70))]
for P in (13, 17, 26, 34, 221, 442):
    print(f'\n== period {P}')
    for g, m in groups:
        cells = []
        for sname, x in streams(m).items():
            if len(x) < 3 * P: cells.append(f'{sname}: too short'); continue
            ioc, z = colz(x, P); cells.append(f'{sname}: {ioc:.3f} (z {z:+.1f})')
        print(f'   {g:12s} ' + ' | '.join(cells))
print('\n== whole text, every period 2..400 (autokey-removed, zeros dropped): largest z values')
x = streams(np.ones(len(C), bool))['diff (zeros dropped)']
zs = sorted(((colz(x, P)[1], P) for P in range(2, 401)), reverse=True)
print('   top 8:', [(P, round(z, 2)) for z, P in zs[:8]], '| expected max of 399 roughly +3.0')
for P in (13, 17, 221): print(f'   rank of period {P}: {[p for _, p in zs].index(P) + 1} of 399')
