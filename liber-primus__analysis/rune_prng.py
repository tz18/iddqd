"""A pseudo-random rune generator whose OUTPUT has the unsolved pages' doublet rate.
x_0 = seed mod 29;  x_i = x_{i-1} + s_i (mod 29),  s_i = 0 with probability q, else uniform on 1..28.
Uniform output (a random walk with a full-support step converges to flat), doublets exactly where s_i = 0.
Underlying generator: xorshift32.  Parameters: seed, q (0.0066 for the unsolved rate)."""
import numpy as np
from lp_common import UNS, VAL

class RunePRNG:
    def __init__(self, seed=3301, q=0.0066):
        self.s = (seed or 3301) & 0xFFFFFFFF; self.q = q; self.x = seed % 29
    def _u32(self):
        s = self.s; s ^= (s << 13) & 0xFFFFFFFF; s ^= s >> 17; s ^= (s << 5) & 0xFFFFFFFF; self.s = s; return s
    def next(self):
        step = 0 if self._u32() / 2 ** 32 < self.q else 1 + self._u32() % 28
        self.x = (self.x + step) % 29; return self.x
    def runes(self, n): return np.array([self.next() for _ in range(n)])

def stats(c):
    f = np.bincount(c, minlength=29); e = len(c) / 29
    rep = [np.mean(c[L:] == c[:-L]) * 100 for L in range(1, 7)]
    return f'doublets {rep[0]:.2f}% | same rune at lag 2-6: ' + ' '.join(f'{r:.2f}' for r in rep[1:]) + \
           f' | chi2 {((f - e) ** 2 / e).sum():.0f} | mean GP {np.mean([VAL[x] for x in c]):.1f}'

if __name__ == '__main__':
    n = len(UNS)
    print(f'unsolved pages ({n} runes):  ' + stats(np.array([r["c"] for r in UNS])))
    print('flat random (expected):      doublets 3.45% | lag 2-6: 3.45 each | chi2 ~28 | mean GP 51.6')
    rates = []
    for seed in range(1, 21):
        c = RunePRNG(seed * 7919).runes(n); rates.append(np.mean(c[1:] == c[:-1]))
        if seed <= 3: print(f'RunePRNG seed {seed:2d}:            ' + stats(c))
    print(f'RunePRNG, 20 seeds: doublets {np.mean(rates)*100:.2f}% +/- {np.std(rates)*100:.2f}%')
