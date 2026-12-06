"""Do the unsolved doublet positions map onto the EA positions of LP1 (the solved pages, in book order)?
Key model: the key stream is LP1 (cycled as often as needed), with every non-EA rune written m times and EA once,
started at any rotation b, read forward or backward; doublets fall where the key has EA.
  predicted EA position in the stretched text: m*pos - (m-1)*(EAs before pos); period m*L - (m-1)*nEA.
T1: exact positions (and +/-2) for m = 1..8, all rotations, both directions. Statistic: doublets hit at the best rotation.
T2: any affine stretch: doublet ~ s*EA + b with s in [0.5, 8] (0.01% steps), LP1 cycled, tolerance +/-3 runes.
Sources: EA in the LP1 plaintext (20 of 2977 runes) and EA in the LP1 ciphertext as written (131).
Null: same search with the same number of EAs at random positions in LP1 (T1: 200 draws, T2: 20 draws)."""
import numpy as np
from lp_common import R, UNS
rng = np.random.default_rng(7)
S = [r for r in R if r['p'] is not None]; L = len(S)
c = np.array([r['c'] for r in UNS]); n = len(c)
D = np.where(c[1:] == c[:-1])[0] + 1
isD = np.zeros(n + 10, bool); isD[D] = True
nearD = np.zeros(n + 10, bool)
for k in range(-2, 3): nearD[np.clip(D + k, 0, n - 1)] = True

def stretched(E, m):
    E = np.sort(E); return m * E - (m - 1) * np.arange(len(E)), m * L - (m - 1) * len(E)

def best_rotation(E, m, mask):
    pos, P = stretched(E, m)
    best = 0
    for direction in (1, -1):
        p0 = pos if direction == 1 else (P - 1 - pos)
        reps = n // P + 2
        tiled = (p0[None, :] + P * np.arange(reps)[:, None]).ravel()
        # rotation b: predicted = tiled - b, keep 0..n-1; count hits for every b at once
        hits = np.zeros(P, int)
        for t in tiled:
            b = t - np.arange(n)[mask[:n]]          # rotations that put this EA on a doublet
            b = b[(b >= 0) & (b < P)]
            np.add.at(hits, b, 1)
        best = max(best, hits.max())
    return best

def t2(E, tol=3, smin=0.5, smax=8):
    E = np.sort(E); best = (0, None)
    s = smin
    while s <= smax:
        reps = int(n / (s * L)) + 2
        Et = (E[None, :] + L * np.arange(-1, reps)[:, None]).ravel()
        diff = (D[:, None] - s * Et[None, :]).ravel()
        diff = diff[(diff > -s * L * 2) & (diff < n + 1)]
        bins = np.floor((diff + s * L * 2) / (2 * tol + 1)).astype(int)
        cnt = np.bincount(bins)
        if cnt.max() > best[0]: best = (int(cnt.max()), round(s, 4))
        s *= 1 + tol / n          # step keeps drift across the text under the tolerance
    return best

print(f'unsolved: {n} runes, {len(D)} doublets; LP1 solved text {L} runes')
for label, E in (('LP1 plaintext EA', np.array([i for i, r in enumerate(S) if r['p'] == 28])),
                 ('LP1 ciphertext EA', np.array([i for i, r in enumerate(S) if r['c'] == 28]))):
    print(f'\n== {label}: {len(E)} EAs')
    for m in range(1, 9):
        P = m * L - (m - 1) * len(E)
        for tag, mask in (('exact', isD), ('+/-2', nearD)):
            real = best_rotation(E, m, mask)
            null = [best_rotation(rng.choice(L, len(E), replace=False), m, mask) for _ in range(200 if tag == 'exact' else 40)]
            pv = (1 + sum(x >= real for x in null)) / (len(null) + 1)
            print(f'  T1 m={m} period {P:6d} predicted EAs in text ~{n * len(E) / P:5.0f} | {tag:5s}: best rotation hits {real:3d}'
                  f' | random EAs: mean {np.mean(null):.1f}, max {max(null)} | p {pv:.3f}')
    real = t2(E); null = [t2(np.sort(rng.choice(L, len(E), replace=False)))[0] for _ in range(20)]
    print(f'  T2 affine s in [0.5, 8], tol 3: best {real[0]} doublets at s = {real[1]} | random EAs: mean {np.mean(null):.1f}, max {max(null)}')
