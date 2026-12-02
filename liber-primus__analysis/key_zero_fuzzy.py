"""Fuzzy version of key_zero_scan.py (user's suggestion). Under the key-side-zero model every doublet sits on a rare rune X
of the key text, but spelling choices, punctuation or a different edition make the key drift. Matching: anchor doublet
j0 (any of the first 5) on an occurrence of X; walk forward, predicting each next doublet's X at last-matched key position
+ ciphertext gap, accepting the nearest X within tol = max(2, 2% of the distance since the last match) runes and
re-anchoring there; misses allowed. Score = doublets matched (of 86). Best over all anchors.
Control: the same search with the doublet gaps shuffled into random order (same count and span), 20 times."""
import os, sys, re, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lp_common import UNS, R, d, LAT
src = open(os.path.join(HERE, 'sum_preserving.py')).read(); exec(src[src.index('L2I = {'):src.index('bl = re.findall')])
C = np.array([r['c'] for r in UNS]); SEG = np.array([r['seg'] for r in UNS])
Dpos = np.nonzero((C[1:] == C[:-1]) & (SEG[1:] == SEG[:-1]))[0] + 1
rng = np.random.default_rng(86)
def text_runes(t): return np.array([v for w in re.findall(r'[A-Za-z]+', t) for v in spell(w.upper(), True)], int)
def walk(E, D, rel=0.02, minT=2):
    best = 0
    for j0 in range(5):
        for e0 in E:
            last_k, last_c, m = e0, D[j0], 1
            for j in range(j0 + 1, len(D)):
                gap = D[j] - last_c; pred = last_k + gap; tol = max(minT, int(rel * gap))
                i = np.searchsorted(E, pred)
                cand = [E[t] for t in (i - 1, i) if 0 <= t < len(E) and abs(E[t] - pred) <= tol]
                if cand:
                    k = min(cand, key=lambda v: abs(v - pred)); last_k, last_c, m = k, D[j], m + 1
            if m > best: best = m
            if best >= len(D) - 5 - j0: return best
    return best
keys = {'solved LP plaintext': np.array([r['p'] for r in R if d['segments'][r['seg']]['solved']])}
keys['Blake, all works'] = text_runes(open(os.path.join(HERE, 'sources', 'blake', '_ALL.txt')).read())
for X in (LAT.index('EA'), LAT.index('IA'), LAT.index('AE'), LAT.index('OE'), LAT.index('X')):
    for kname, K in keys.items():
        E = np.nonzero(K == X)[0]
        if len(E) < 20: continue
        if len(E) > 3000: E_anchor = E[rng.choice(len(E), 3000, replace=False)]; E_anchor.sort()
        else: E_anchor = E
        def walk_sub(D):   # anchors subsampled for speed on long texts; the walk itself uses all occurrences
            best = 0
            for j0 in range(5):
                for e0 in E_anchor:
                    last_k, last_c, m = e0, D[j0], 1
                    for j in range(j0 + 1, len(D)):
                        gap = D[j] - last_c; pred = last_k + gap; tol = max(2, int(0.02 * gap))
                        i = np.searchsorted(E, pred)
                        cand = [E[t] for t in (i - 1, i) if 0 <= t < len(E) and abs(E[t] - pred) <= tol]
                        if cand:
                            last_k = min(cand, key=lambda v: abs(v - pred)); last_c = D[j]; m += 1
                    best = max(best, m)
            return best
        real = walk_sub(Dpos)
        gaps = np.diff(Dpos); nl = []
        for _ in range(20):
            g = rng.permutation(gaps); nl.append(walk_sub(np.r_[Dpos[0], Dpos[0] + np.cumsum(g)]))
        print(f'{kname:22s} X={LAT[X]:3s} ({len(E):6d} in key, {len(E_anchor)} anchors): best {real:2d}/86 matched | shuffled-gap control {np.mean(nl):.1f} +/- {np.std(nl):.1f} (max {max(nl)})', flush=True)
