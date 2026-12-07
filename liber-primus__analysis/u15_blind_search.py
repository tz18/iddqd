"""Would the U15 relation be found from the first half alone? Blind search on runes u < 960 (stretches 0-11) over
lag 1-60, shift 0-28, phase 0-79 (period 80 and zone width 28 fixed, as in the report): score = LLR of
v = d_i - d_(i-L) - s under English prime differences. Then test the winning cell on the second half (u >= 960).
Null for the search maximum: the same search on 200 shuffled copies of the first half's d-stream."""
import numpy as np
exec(open('replicate_u15_delay.py').read().split("print('English")[0])
rng = np.random.default_rng(9)
def search(dd, lo_u, hi_u):
    best = (-1e9, None); u = np.arange(len(dd))
    for L in range(1, 61):
        ok = (u >= L + 1) & (u >= lo_u) & (u < hi_u)
        w = np.full(len(dd), -1); w[L:] = (dd[L:] - dd[:-L]) % 29
        ph = u % 80
        for p0 in range(80):
            m = ok & (((ph - p0) % 80) < 28)
            if m.sum() < 50: continue
            h = np.bincount(w[m], minlength=29)
            # LLR for every shift at once
            sc = np.array([np.dot(h, LLR[(np.arange(29) - s) % 29]) for s in range(29)])
            s = sc.argmax()
            if sc[s] > best[0]: best = (sc[s], (L, s, p0))
    return best
b = search(d, 0, 960); print('first-half winner: LLR %.1f at (lag, shift, phase) = %s   [report: (28, 24, 8)]' % b)
L, s, p0 = b[1]; u = np.arange(len(d)); m = (u >= 960) & (((u % 80 - p0) % 80) < 28) & (u >= L + 1)
v = (d[u[m]] - d[u[m] - L] - s) % 29; n = m.sum()
nullv = np.array([LLR[rng.integers(0, 29, n)].sum() for _ in range(20000)])
z = (LLR[v].sum() - nullv.mean()) / nullv.std()
print(f'second half, same cell: {n} pairs, LLR {LLR[v].sum():+.1f}, z {z:+.1f}, p {max(np.mean(nullv >= LLR[v].sum()), 1/20000):.1g} (from 20,000 draws; normal tail gives smaller)')
nm = []
for k in range(40):
    dd = d.copy(); first = dd[1:960].copy(); rng.shuffle(first); dd[1:960] = first
    nm.append(search(dd, 0, 960)[0])
print(f'search maximum on shuffled first halves (40): mean {np.mean(nm):.1f}, max {np.max(nm):.1f}  vs real {b[0]:.1f}')
