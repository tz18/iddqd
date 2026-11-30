"""The solved pages' full recipe on pages 69-70 (unsolved-folder 54-55), where the autokey-removed stream has period 13.
Model: plaintext rune p; one 'zero letter' (F as on the solved pages, or EA) passes through (key does not advance) and
shows as a doublet; every other rune goes through a period-13 column cipher; then ciphertext autokey.
Undo: d = c[i] - c[i-1]; zeros = the zero letter; the nonzero stream x is split into 13 columns.
Column ciphers: shift (x = p' + k), Beaufort/atbash-like (x = k - p'), multiplicative (x = p' * k, k != 0); alphabet of
29 or of the 28 nonzero values (shift/Beaufort mod 28). p' = rune index rotated so the zero letter is 0.
Solving: per-column unigram start, then hill-climb all 13 key values on a rune-pair (bigram) English model built from the
solved LP plaintext and Blake (LP spelling). Score = bigram log-likelihood per rune of the full decryption (zeros put back
as the zero letter). Control: the same search on 20 shuffles of the nonzero stream (destroys any period-13 structure).
Also: every 13-rune word/phrase-free keyword from LP+Blake (and FIRFUMFERENFE) at all 13 phases, and totient/prime
streams with the skip at offsets 0..2999, scored the same way."""
import os, sys, re, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
from lp_common import UNS, R, d, LAT, PR
src = open(os.path.join(HERE, 'sum_preserving.py')).read(); exec(src[src.index('L2I = {'):src.index('bl = re.findall')])
rng = np.random.default_rng(13)
seq = [r for r in UNS if r['page'] in (69, 70)]; C = np.array([r['c'] for r in seq])
D = (C[1:] - C[:-1]) % 29                          # autokey removed (first rune dropped)
zero = D == 0; X = D[~zero]
print(f'pages 69-70: {len(C)} runes, {zero.sum()} zeros in the difference stream, {len(X)} nonzero')
# English rune-pair model
blake = open(os.path.join(HERE, 'sources', 'blake', '_ALL.txt')).read()
eng = [r['p'] for r in R if d['segments'][r['seg']]['solved']]
for w in re.findall(r'[A-Za-z]+', blake[:400000]): eng += spell(w.upper(), True)
eng = np.array(eng)
def model(zl):
    p = (eng - zl) % 29; m = np.ones((29, 29)); np.add.at(m, (p[:-1], p[1:]), 1)
    return np.log(m / m.sum(1, keepdims=True))
INV = np.array([0] + [pow(i, -1, 29) for i in range(1, 29)])
def decrypt_cols(x, key, op, mod):
    j = np.arange(len(x)) % 13; k = np.asarray(key)[j]
    if op == 'shift': return (x - k) % 29 if mod == 29 else ((x - 1 - k) % 28) + 1
    if op == 'beaufort': return (k - x) % 29 if mod == 29 else ((k - (x - 1)) % 28) + 1
    return (x * INV[k]) % 29
def full(pc):                                      # put the zero letter (0 in rotated space) back at the zero positions
    out = np.zeros(len(D), int); out[~zero] = pc; return out
def ll(pc, M): s = full(pc); return M[s[:-1], s[1:]].mean()
def solve(x, op, mod, M, sweeps=4):
    kr = range(1, 29) if op == 'mult' else range(mod)
    key = [0] * 13
    uni = np.log(np.exp(M).sum(0) / np.exp(M).sum())   # rough unigram from the pair model
    for j in range(13):
        col = x[j::13]; key[j] = max(kr, key=lambda k: uni[decrypt_cols(col, [k] * 13, op, mod)].sum())
    best = ll(decrypt_cols(x, key, op, mod), M)
    for _ in range(sweeps):
        for j in range(13):
            for k in kr:
                t = key.copy(); t[j] = k; s = ll(decrypt_cols(x, t, op, mod), M)
                if s > best: best, key = s, t
    return best, key
results = []
for zl, zname in ((0, 'F'), (28, 'EA')):
    M = model(zl)
    for op, mod in (('shift', 29), ('shift', 28), ('beaufort', 29), ('beaufort', 28), ('mult', 29)):
        sc, key = solve(X, op, mod, M)
        ctl = [solve(rng.permutation(X), op, mod, M, sweeps=2)[0] for _ in range(20)]
        results.append((sc - np.mean(ctl), zname, op, mod, sc, np.mean(ctl), np.std(ctl), key, zl))
        print(f'zero={zname:2s} {op:8s} mod {mod}: LL/rune {sc:.3f} | shuffled {np.mean(ctl):.3f} +/- {np.std(ctl):.3f} | z {(sc - np.mean(ctl)) / np.std(ctl):+.2f}', flush=True)
best = max(results, key=lambda r: (r[4] - r[5]) / r[6]); _, zname, op, mod, sc, mu, sd, key, zl = best
pc = full(decrypt_cols(X, key, op, mod)); pt = (pc + zl) % 29
print(f'\nbest by z: zero={zname} {op} mod {mod}, key {[LAT[k] for k in key]}\n  decryption: {"".join(LAT[v] for v in pt[:200])}')
print(f'English pair-model LL/rune on solved text for reference: {model(0)[eng[:-1], eng[1:]].mean():.3f}')
# keywords of 13 runes and number streams
words = set()
for t in (blake, open(os.path.join(ROOT, 'liber-primus__translation', 'liber-primus__translation.txt')).read()):
    for w in re.findall(r'[A-Za-z]+', t):
        for dig in (True, False):
            s = tuple(spell(w.upper(), dig))
            if len(s) == 13: words.add(s)
words.add(tuple([0, 10, 4, 0, 1, 19, 0, 18, 4, 18, 9, 0, 18]))       # FIRFUMFERENFE
def score_key(kseq, op, mod, zl):
    M = model(zl); k = np.asarray(kseq)
    return ll(decrypt_cols(X, k, op, mod) if len(k) == 13 else None, M)
kw = []
for zl in (0, 28):
    M = model(zl)
    for wtup in words:
        for ph in range(13):
            key = list(np.roll(wtup, -ph))
            for op in ('shift', 'beaufort'):
                kw.append((ll(decrypt_cols(X, key, op, 29), M), zl, op, ph, wtup))
kw.sort(reverse=True); rk = []
for _ in range(300):
    key = list(rng.integers(0, 29, 13)); rk.append(ll(decrypt_cols(X, key, 'shift', 29), model(0)))
print(f'\n13-rune keywords ({len(words)} words x 13 phases x 2 ops x 2 zero letters): best LL/rune {kw[0][0]:.3f} ({"".join(LAT[v] for v in kw[0][4])}); random 13-rune keys: mean {np.mean(rk):.3f}, max of 300 {max(rk):.3f}')
def stream(name, n):
    ps = PR[:n + 3000]
    return np.array([(p - 1) % 29 for p in ps]) if name == 'totient' else np.array([p % 29 for p in ps])
best_s = []
for name in ('totient', 'primes'):
    for zl in (0, 28):
        M = model(zl)
        for off in range(3000):
            k = stream(name, len(X))[off:off + len(X)]
            for op in ('sub', 'add'):
                pc = (X - k) % 29 if op == 'sub' else (X + k) % 29
                best_s.append((ll(pc, M), name, zl, off, op))
best_s.sort(reverse=True)
rs = []
for _ in range(200):
    k = rng.integers(0, 29, len(X)); rs.append(ll((X - k) % 29, model(0)))
print(f'totient/prime streams with the skip (offsets 0-2999, add/sub, zero F or EA): best LL/rune {best_s[0][0]:.3f} {best_s[0][1:]}; random streams: max of 200 {max(rs):.3f} (the stream search tries 24,000 settings)')
