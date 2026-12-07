"""Does a word's length depend on which runes it contains? Rune x word-length-class table (1,2,...,7,8+), chi2,
mean GP value by length, and the same for a word's first and last rune. Null: circular shift of the rune stream
against the word layout (300 shifts) - keeps the runes' order (doublets etc.) and the word lengths, breaks only
their alignment. Controls: solved LP ciphertext (as written) and plaintext."""
import numpy as np
from collections import defaultdict
from lp_common import UNS, R, VAL, LAT
rng = np.random.default_rng(17)

def run(rows, key, label, NS=300):
    c = np.array([r[key] for r in rows]); n = len(c)
    wid = np.array([r['word'] for r in rows]); _, inv, cnt = np.unique(wid, return_inverse=True, return_counts=True)
    L = np.minimum(cnt[inv], 8)                     # word length class of every rune
    start = np.r_[True, wid[1:] != wid[:-1]]; end = np.r_[wid[1:] != wid[:-1], True]
    def chi(cc, mask=None):
        a, b = (cc, L) if mask is None else (cc[mask], L[mask])
        T = np.zeros((29, 9)); np.add.at(T, (a, b), 1); T = T[:, T.sum(0) > 0]; T = T[T.sum(1) > 0]
        E = T.sum(1, keepdims=True) * T.sum(0, keepdims=True) / T.sum(); return ((T - E) ** 2 / E).sum()
    gp = np.array(VAL)
    def gpcorr(cc): return np.corrcoef(gp[cc], L)[0, 1]
    shifts = rng.integers(1, n, NS)
    print(f'\n{label}: {n} runes')
    for name, f in (('all runes: chi2 rune x length', lambda cc: chi(cc)),
                    ('first runes: chi2 rune x length', lambda cc: chi(cc, start)),
                    ('last runes: chi2 rune x length', lambda cc: chi(cc, end)),
                    ('corr(GP value of rune, length of its word)', gpcorr)):
        real = f(c); null = np.array([f(np.roll(c, s)) for s in shifts])
        print(f'  {name:44s} {real:9.3f}  null {null.mean():9.3f} +/- {null.std():.3f}  z {(real - null.mean()) / null.std():+6.1f}')
    T = np.zeros((29, 9)); np.add.at(T, (c, L), 1)
    sh = T / T.sum(0, keepdims=True); overall = T.sum(1) / T.sum()
    rel = np.nan_to_num(sh[:, 1:9] / np.maximum(overall[:, None], 1e-9)); rel[overall == 0] = 1
    worst = np.argsort(np.abs(np.log(rel[:, :3] + 1e-9)).max(1))[::-1][:4]
    print('  mean GP by word length 1..8+: ' + ' '.join(f'{(gp[c][L == k]).mean():.1f}' for k in range(1, 9)))
    print('  biggest rune shifts in 1-3 rune words (share / overall): ' +
          ', '.join(f'{LAT[i]} ' + '/'.join(f'{rel[i, k]:.2f}' for k in range(3)) for i in worst))

run(UNS, 'c', 'UNSOLVED')
S = [r for r in R if r['p'] is not None]
run(S, 'c', 'solved LP, ciphertext as written')
run(S, 'p', 'solved LP, plaintext')
