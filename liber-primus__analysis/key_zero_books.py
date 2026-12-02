"""Key-side-zero doublet scans (exact, as key_zero_scan.py, and fuzzy, as key_zero_fuzzy.py) against 'first book' and
'the Way' candidates: Genesis (KJV), Liber AL / The Book of the Law, the Tao Te Ching (Legge; Giles's Sayings of Lao
Tzu), Agrippa's first book of Occult Philosophy. Texts from Wikisource in sources/books/, spelled into runes LP-style."""
import os, sys, re
import numpy as np
from scipy.stats import poisson
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lp_common import UNS, LAT
src = open(os.path.join(HERE, 'sum_preserving.py')).read(); exec(src[src.index('L2I = {'):src.index('bl = re.findall')])
fz = open(os.path.join(HERE, 'key_zero_fuzzy.py')).read()
C = np.array([r['c'] for r in UNS]); SEG = np.array([r['seg'] for r in UNS])
Dpos = np.nonzero((C[1:] == C[:-1]) & (SEG[1:] == SEG[:-1]))[0] + 1; rng = np.random.default_rng(7)
def text_runes(t): return np.array([v for w in re.findall(r'[A-Za-z]+', t) for v in spell(w.upper(), True)], int)
def fuzzy(E, D, anchors):
    best = 0
    for j0 in range(5):
        for e0 in anchors:
            last_k, last_c, m = e0, D[j0], 1
            for j in range(j0 + 1, len(D)):
                gap = D[j] - last_c; pred = last_k + gap; tol = max(2, int(0.02 * gap)); i = np.searchsorted(E, pred)
                cand = [E[t] for t in (i - 1, i) if 0 <= t < len(E) and abs(E[t] - pred) <= tol]
                if cand: last_k = min(cand, key=lambda v: abs(v - pred)); last_c = D[j]; m += 1
            best = max(best, m)
    return best
for f in sorted(os.listdir(os.path.join(HERE, 'sources', 'books'))):
    K = text_runes(open(os.path.join(HERE, 'sources', 'books', f)).read()); freq = np.bincount(K, minlength=29) / len(K)
    print(f'\n== {f}: {len(K)} runes')
    for X in [x for x in range(29) if 0 < freq[x] < 0.015]:
        E = np.nonzero(K == X)[0]; diffs = (E[None, :] - Dpos[:, None]).ravel(); lo = -int(Dpos.max())
        diffs = diffs[(diffs >= lo) & (diffs < len(K))]; cnt = np.bincount(diffs - lo); m = int(cnt.max()); n_off = len(K) - lo
        p = 1 - poisson.cdf(m - 1, len(Dpos) * freq[X]) ** n_off
        line = f'   X={LAT[X]:3s} freq {freq[X]:.4f}: exact best {m:2d}/86 (P(max>=) {p:.2f})'
        if LAT[X] in ('EA', 'IA') and len(E) >= 10:
            anchors = E if len(E) <= 1500 else np.sort(E[rng.choice(len(E), 1500, replace=False)])
            real = fuzzy(E, Dpos, anchors); gaps = np.diff(Dpos)
            nl = [fuzzy(E, np.r_[Dpos[0], Dpos[0] + np.cumsum(rng.permutation(gaps))], anchors) for _ in range(8)]
            line += f' | fuzzy best {real}/86 vs shuffled-gap {np.mean(nl):.1f} +/- {np.std(nl):.1f}'
        print(line, flush=True)
