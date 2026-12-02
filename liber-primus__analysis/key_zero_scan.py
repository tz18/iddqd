"""Model: c_i = c_{i-1} + p_i * k_i (mod 29), with the key a text whose rare rune X is numbered 0 (e.g. EA). A doublet
occurs exactly where the KEY has X: rate = X's frequency in the key text (EA ~0.67% in LP spelling), at positions unrelated
to the plaintext's words - matching both facts about the unsolved doublets. Test: for a candidate key text, slide it along
the unsolved text; at the right offset every doublet (86) sits on an X. Count, for each offset, how many doublets fall on X
(histogram of position differences); the best offset is compared with its chance expectation (Poisson max over offsets).
Key texts: the Blake corpus (whole and each work), the solved LP plaintext, the unsolved ciphertext itself (a self-keyed
variant); X = every rune with key-text frequency below 1.5%. Key advancing on every rune, continuous through the text."""
import os, sys, re, glob, collections
import numpy as np
from scipy.stats import poisson
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lp_common import UNS, R, d, LAT
src = open(os.path.join(HERE, 'sum_preserving.py')).read(); exec(src[src.index('L2I = {'):src.index('bl = re.findall')])
C = np.array([r['c'] for r in UNS]); SEG = np.array([r['seg'] for r in UNS]); N = len(C)
Dpos = np.nonzero((C[1:] == C[:-1]) & (SEG[1:] == SEG[:-1]))[0] + 1
print(f'{len(Dpos)} doublets in {N} runes')
def text_runes(t): return np.array([v for w in re.findall(r'[A-Za-z]+', t) for v in spell(w.upper(), True)], int)
keys = {'solved LP plaintext': np.array([r['p'] for r in R if d['segments'][r['seg']]['solved']]), 'unsolved ciphertext (self)': C}
keys['Blake, all works'] = text_runes(open(os.path.join(HERE, 'sources', 'blake', '_ALL.txt')).read())
for f in sorted(glob.glob(os.path.join(HERE, 'sources', 'blake', '*.txt'))):
    nm = os.path.basename(f)[:-4]
    if nm == '_ALL': continue
    k = text_runes(open(f).read())
    if len(k) > 3000: keys['Blake: ' + nm[:40]] = k
best_all = []
for kname, K in keys.items():
    freq = np.bincount(K, minlength=29) / len(K)
    for X in [x for x in range(29) if 0 < freq[x] < 0.015]:
        E = np.nonzero(K == X)[0]
        diffs = (E[None, :] - Dpos[:, None]).ravel()            # offset o = e - d
        lo, hi = -int(Dpos.max()), len(K) - 1
        diffs = diffs[(diffs >= lo) & (diffs <= hi)]
        cnt = np.bincount(diffs - lo); o = int(np.argmax(cnt)); m = int(cnt[o])
        n_off = hi - lo + 1; lam = len(Dpos) * freq[X]
        p_any = 1 - poisson.cdf(m - 1, lam) ** n_off if m > 0 else 1.0
        best_all.append((p_any, kname, LAT[X], m, lam, o + lo, n_off))
best_all.sort()
print(f'\nbest offsets (doublets landing on rune X of the key text; an exact key would put all {len(Dpos)} there):')
for p_any, kname, x, m, lam, o, n_off in best_all[:15]:
    print(f'   {kname[:42]:42s} X={x:3s} best {m:2d}/{len(Dpos)} at offset {o:7d} (chance {lam:.2f} per offset, {n_off} offsets; P(max >= this) {p_any:.2f})')
print(f'\nkey texts x rare runes tested: {len(best_all)}; overall best match count: {max(b[3] for b in best_all)} of {len(Dpos)}')
