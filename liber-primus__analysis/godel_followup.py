"""Follow-up of the two largest deviations in godel_numbers.py (13 checks, 20-rep null): G1-1 prime and '3301' in
the digits of G1, with a 1,000-rep null; plus the words behind the 3301 hits."""
import numpy as np, gmpy2
s = open('godel_numbers.py').read(); exec(s[:s.index('def props')])
def two(ws):
    a = b = 0
    for w in ws:
        g = G(w, False); a += bool(gmpy2.is_prime(g - 1)); b += '3301' in g.digits()
    return a, b
uns = words(UNS, 'c'); ws = [w for _, w in uns]; real = two(ws)
rng = np.random.default_rng(3301); flat = np.concatenate(ws); cut = np.cumsum([len(w) for w in ws])[:-1]
null = np.array([two([list(map(int, x)) for x in np.split(rng.permutation(flat), cut)]) for _ in range(1000)])
for i, k in enumerate(('G1-1 prime', 'G1 digits contain 3301')):
    print(f'{k:24s} real {real[i]}  null {null[:, i].mean():.1f} ± {null[:, i].std():.1f}  P(null >= real) {np.mean(null[:, i] >= real[i]):.3f}'
          f'  (x13 checks -> {min(1, 13 * np.mean(null[:, i] >= real[i])):.2f})')
print('words whose G1 contains 3301:')
for (pg, wi), w in uns:
    g = G(w, False)
    if '3301' in g.digits(): print(f'  page {pg} word {wi}: {"-".join(NM[r] for r in w)} ({len(w)} runes, G1 has {len(g.digits())} digits, at position {g.digits().index("3301")})')
