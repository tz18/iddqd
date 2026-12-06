"""A rune keystream generator + cipher that reproduces the unsolved pages' doublet shortage (0.66%).

Lemma (why a plain keystream cannot do it): for c_i = p_i + k_i (mod 29) with ANY key independent of the plaintext
(PRNG, periodic, running text), P(c_i = c_{i-1}) = sum_d P(dp = d) * P(dk = -d) >= min_d P(dp = d), where dp is the
plaintext's consecutive difference. That minimum is measured below for English in LP spelling (Blake) and the solved
LP plaintext; it is well above 0.66%. So the low doublet rate needs a chained (ciphertext-feedback) cipher.

Construction (free parameters: seed, zero rate q, rare plaintext rune z):
  keystream k_i in 0..28: k_i = 0 with probability q, otherwise uniform on 1..28 (xorshift32 PRNG from the seed)
  encrypt:  c_i = c_{i-1} + (p_i - z) * k_i  (mod 29),   c_{-1} = seed mod 29
  decrypt:  p_i = z + (c_i - c_{i-1}) * k_i^-1  when k_i != 0; at k_i = 0 the plaintext rune is lost
  doublets occur exactly where k_i = 0 (random positions, rate q) or p_i = z (plaintext rune z, rare)
Variant B: keystream from an English text in LP spelling, rotated so a rare rune (IA) is 0: k_i = (t_i - IA) mod 29.
"""
import re, os, numpy as np
from lp_common import R, LAT, VAL, UNS
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sum_preserving.py')).read(); HERE = '.'
exec(src[src.index('L2I = {'):src.index('bl = re.findall')])
I = {l: i for i, l in enumerate(LAT)}

class Xorshift32:
    def __init__(self, seed): self.s = (seed or 3301) & 0xFFFFFFFF
    def next(self):
        s = self.s; s ^= (s << 13) & 0xFFFFFFFF; s ^= s >> 17; s ^= (s << 5) & 0xFFFFFFFF; self.s = s; return s
    def unit(self): return self.next() / 2 ** 32

def keystream_prng(seed, n, q):
    g = Xorshift32(seed); out = []
    for _ in range(n):
        out.append(0 if g.unit() < q else 1 + int(g.unit() * 28))
    return np.array(out)

def encrypt(p, k, z, c0):
    c, prev = np.empty(len(p), int), c0
    for i in range(len(p)):
        prev = (prev + (p[i] - z) * k[i]) % 29; c[i] = prev
    return c

def decrypt(c, k, z, c0):
    out, prev = [], c0
    for i in range(len(c)):
        d = (c[i] - prev) % 29; prev = c[i]
        out.append(None if k[i] == 0 else (z + d * pow(int(k[i]), 27, 29)) % 29)
    return out

def words_of(text):
    return [w for w in (spell(x, True) for x in re.findall(r"[A-Za-z]+", text)) if w]

def metrics(c, wid):
    c = np.asarray(c); wid = np.asarray(wid)
    same = c[1:] == c[:-1]; inw = wid[1:] == wid[:-1]
    f = np.bincount(c, minlength=29); e = len(c) / 29
    # doublet position inside word: first pair / middle / last pair
    pos = []
    for i in np.where(same & inw)[0]:
        w = wid[i]; s = i
        while s > 0 and wid[s - 1] == w: s -= 1
        e_ = i + 1
        while e_ + 1 < len(c) and wid[e_ + 1] == w: e_ += 1
        pos.append('first' if i == s else 'last' if i + 1 == e_ else 'mid')
    d = (c[1:] - c[:-1]) % 29
    zs = []
    for P in range(2, 101):
        ic = np.mean([np.sum(np.bincount(d[j::P], minlength=29) * (np.bincount(d[j::P], minlength=29) - 1)) /
                      max(1, len(d[j::P]) * (len(d[j::P]) - 1)) * 29 for j in range(P)])
        zs.append(ic)
    return dict(dbl=same.mean(), dbl_in=same[inw].mean(), dbl_gap=same[~inw].mean(),
                chi2=((f - e) ** 2 / e).sum(), gp=np.mean([VAL[x] for x in c]), F=f[0] / len(c),
                pos={k: pos.count(k) for k in ('first', 'mid', 'last')}, maxIoC=max(zs))

def show(label, m):
    print(f'  {label:44s} doublets {m["dbl"]*100:.2f}% (in word {m["dbl_in"]*100:.2f}%, across gap {m["dbl_gap"]*100:.2f}%)'
          f' | chi2 {m["chi2"]:.0f} | mean GP {m["gp"]:.1f} | F {m["F"]*100:.1f}% | doublet pos {m["pos"]} | max IoC p2-100 {m["maxIoC"]:.3f}')

# ---- lemma numbers
blake = open('sources/blake/_ALL.txt').read()
bw = words_of(blake); bs = np.array([r for w in bw for r in w])
sp = np.array([r['p'] for r in R if r['p'] is not None])
print('Lemma: minimum over d of P(plaintext difference = d) = floor on doublets for any independent additive key')
for name, x in (('Blake, LP spelling', bs), ('solved LP plaintext', sp)):
    dp = np.bincount((x[1:] - x[:-1]) % 29, minlength=29) / (len(x) - 1)
    fr = np.bincount(x, minlength=29) / len(x)
    print(f'  {name:22s} min P(dp) = {dp.min()*100:.2f}%  (target 0.66%)  | rune shares: IA {fr[I["IA"]]*100:.2f}%  EA {fr[I["EA"]]*100:.2f}%  X {fr[I["X"]]*100:.2f}%  J {fr[I["J"]]*100:.2f}%')

# ---- run on an English plaintext the size of the unsolved text (Blake, offset 100k words), and on solved LP
print('\nUnsolved pages (target):')
show('unsolved', metrics([r['c'] for r in UNS], [r['word'] for r in UNS]))
start = 100000
pw = bw[start:start + 2896]; p = np.array([r for w in pw for r in w]); wid = np.array([j for j, w in enumerate(pw) for _ in w])
z = I['X']; q = 0.0066 - (p == z).mean()
print(f'\nVariant A: PRNG keystream, q = {q:.4f} (0.66% minus the plaintext X share), z = X; Blake plaintext {len(p)} runes')
rates = []
for seed in range(1, 21):
    k = keystream_prng(seed * 7919, len(p), q); c = encrypt(p, k, z, seed % 29)
    dec = decrypt(c, k, z, seed % 29)
    assert all(a is None or a == b for a, b in zip(dec, p))
    m = metrics(c, wid); rates.append(m['dbl'])
    if seed <= 3: show(f'seed {seed} (lost runes {sum(a is None for a in dec)})', m)
print(f'  20 seeds: doublet rate {np.mean(rates)*100:.2f}% +/- {np.std(rates)*100:.2f}%')
plain_vig = (p + keystream_prng(5, len(p), 1 / 29)) % 29
show('control: same plaintext, additive PRNG key', metrics(plain_vig, wid))

print('\nVariant B: key = English text in LP spelling with IA rotated to 0 (Blake from word 200k), z = X')
kt = np.array([r for w in bw[200000:] for r in w])[:len(p)]; kB = (kt - I['IA']) % 29
cB = encrypt(p, kB, z, 0); show(f'key text, IA=0 (key IA share {(kt == I["IA"]).mean()*100:.2f}%)', metrics(cB, wid))
lp = [r for r in R if r['p'] is not None]
pl = np.array([r['p'] for r in lp]); wl = np.array([r['word'] for r in lp])
cL = encrypt(pl, keystream_prng(42, len(pl), 0.0066 - (pl == z).mean()), z, 0)
show(f'Variant A on solved LP plaintext ({len(pl)} runes)', metrics(cL, wl))
