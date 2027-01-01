"""U23 zone priced in the narrowest family that contains it: v = u - L cyclic (mod 1021), window u mod P in [0, L)
(window = lag, phase 0), P 50-120, L 14-60 (L < P), shift 0-28, sum or difference. Null: shuffled d. Also split-half."""
import os
os.environ["OMP_NUM_THREADS"] = os.environ["OPENBLAS_NUM_THREADS"] = "1"       # BLAS threads + fork deadlock otherwise
import numpy as np, multiprocessing as mp
from four_zones_check import *
n = 1021; d0 = D['U23'].copy(); u = np.arange(n)
CELLS = [(P, L) for P in range(50, 121) for L in range(14, 61) if L < P]
MASK = {L: np.array([(u % P) < L for P in range(50, 121)], float) for L in range(14, 61)}
def scan(d):
    best = (-1e9,)
    for L in range(14, 61):
        v = (u - L) % n; ok = (d >= 0) & (d[v] >= 0)
        for sign, T in ((1, LS), (-1, LD)):
            t = (d + sign * d[v]) % 29
            M = np.array([np.where(ok, T[(t - s) % 29], 0) for s in range(29)])
            S = M @ MASK[L].T
            for j in range(S.shape[1]):
                if L < 50 + j and S[:, j].max() > best[0]: best = (S[:, j].max(), 50 + j, L, int(S[:, j].argmax()), 'sum' if sign == 1 else 'difference')
    return best
def one(seed):
    rng = np.random.default_rng(seed); d = d0.copy(); x = d[1:].copy(); rng.shuffle(x); d[1:] = x; return scan(d)[0]
if __name__ == '__main__':
    print('real U23 winner (LLR, P, L, shift, kind):', scan(d0))
    with mp.Pool(min(4, mp.cpu_count())) as pool: nm = np.array(pool.map(one, range(400)))
    v = (u - 44) % n; ok = ((u % 101) < 44) & (d0 >= 0) & (d0[v] >= 0); t = (d0 + d0[v] - 23) % 29
    real = LS[t[ok]].sum(); print(f'claimed cell: {ok.sum()} pairs, LLR {real:+.1f}; expected if exact {ok.sum() * np.sum(PS * LS):.1f}')
    print(f'shuffles ({len(nm)}): best LLR mean {nm.mean():.1f} sd {nm.std():.1f} max {nm.max():.1f}; P(best >= {real:.1f}) = {(1 + np.sum(nm >= real)) / (len(nm) + 1):.3f}')
    for a, b in ((0, 505), (505, 1021)): m = ok & (u >= a) & (u < b); print(f'  u {a}-{b}: {m.sum()} pairs, LLR {LS[t[m]].sum():+.1f}')
