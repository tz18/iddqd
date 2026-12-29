"""The 'base-59 reading' of the base-60 block (pages 64-66): same 256 pairs, alphabet 0-9A-Za-x, but value = 59*hi + lo.
Claim (published picture): pointers i -> V[i] form one rooted tree, root 189 (V[189] = '3C' = 189).
Checks: digits used, value range, whether i -> V[i] is a rooted tree, and how often random data does the same:
(a) random 256-value arrays over 0..255 (P of a rooted tree); (b) random digit pairs drawn like the block (first digit
0-4, second 0-59), read in every base 50-70 (search over the base, as the reading was found by trying bases)."""
import json, os, string, numpy as np
from base60_functional_graph import grp, analyse
AL = (string.digits + string.ascii_uppercase + string.ascii_lowercase)[:60]
H = [AL.index(a) for a, b in grp]; L = [AL.index(b) for a, b in grp]
print('first digits used:', sorted(set(H)), '| second digit max:', max(L), '| second digits never used:', [AL[d] for d in range(60) if d not in L])
def tree(base, H=H, L=L):
    V = [base * h + l for h, l in zip(H, L)]
    if max(V) > 255 or min(V) < 0: return None, V
    r = analyse(V); return r, V
for base in (59, 60):
    r, V = tree(base)
    print(f'base {base}: values {min(V)}-{max(V)}, distinct {len(set(V))};', r if r else 'out of range')
r, V = tree(59)
if r: print('base 59 rooted tree:', r['components'] == 1 and r['cycles'] == [1], '| root', r['fixed'], '| V[189] =', V[189])
bases = [b for b in range(50, 71) if tree(b)[0]]
print('bases giving values all in 0..255:', bases, '| rooted tree in:', [b for b in bases if (lambda r: r['components'] == 1 and r['cycles'] == [1])(tree(b)[0])])
rng = np.random.default_rng(3); N = 20000
p_rand = np.mean([(lambda r: r['components'] == 1 and r['cycles'] == [1])(analyse(list(rng.integers(0, 256, 256)))) for _ in range(N)])
print(f'(a) random 0..255 array is a rooted tree: {p_rand:.4f}  (theory ~1/256 x P(one component))')
hits = 0; M = 4000
for _ in range(M):
    h = rng.choice(H, 256); l = rng.integers(0, 60, 256)
    ok = False
    for b in range(50, 71):
        r, V = tree(b, h, l)
        if r and r['components'] == 1 and r['cycles'] == [1]: ok = True; break
    hits += ok
print(f'(b) random digit pairs like the block, rooted tree in some base 50-70: {hits / M:.4f}')

# ---- the published table differs from our transcription in 5 look-alike characters
from itertools import product
FIX = {45: ('1L', '1l'), 50: ('0L', '0l'), 165: ('0l', '0I'), 172: ('2s', '2S'), 246: ('3i', '3I')}
print('\nour vs published reading at the 5 differing cells:', {k: v for k, v in FIX.items()}, '| ours as listed:', [grp[k] for k in FIX])
def val59(g): return 59 * AL.index(g[0]) + AL.index(g[1])
for choice in product((0, 1), repeat=5):
    G = list(grp)
    for (k, v), c in zip(FIX.items(), choice): G[k] = v[c]
    r = analyse([val59(g) for g in G]); tree_ = r['components'] == 1 and r['cycles'] == [1]
    if tree_ or all(choice) or not any(choice):
        print(f'cells published-style {[k for (k, _), c in zip(FIX.items(), choice) if c]}: components {r["components"]}, cycles {r["cycles"]}, rooted tree {tree_}, root {r["fixed"]}, leaves {r["leaves"]}, depth {r["max_depth"]}')

# ---- 59-symbol alphabet: 0-9 A-Z a-e g-x (no 'f', which the block never uses as a second digit)
AL59 = string.digits + string.ascii_uppercase + 'abcde' + 'ghijklmnopqrstuvwx'; assert len(AL59) == 59
print('\n59-symbol alphabet without f; any f in block:', any('f' in g for g in grp))
def v59(g): return 59 * AL59.index(g[0]) + AL59.index(g[1])
for label, choice in (('our transcription', (0,) * 5), ('published 5 characters', (1,) * 5)):
    G = list(grp)
    for (k, v), c in zip(FIX.items(), choice): G[k] = v[c]
    V = [v59(g) for g in G]; r = analyse(V); tr = r['components'] == 1 and r['cycles'] == [1]
    print(f'{label}: values {min(V)}-{max(V)}; components {r["components"]}, cycles {r["cycles"]}, rooted tree {tr}, root {r["fixed"]}, leaves {r["leaves"]}, depth {r["max_depth"]}')
for choice in product((0, 1), repeat=5):
    G = list(grp)
    for (k, v), c in zip(FIX.items(), choice): G[k] = v[c]
    r = analyse([v59(g) for g in G])
    if r['components'] == 1 and r['cycles'] == [1]: print('  rooted tree with published characters at', [k for (k, _), c in zip(FIX.items(), choice) if c])
# chance: random arrays of 256 values 0..255 under all base/alphabet variants tried (base 59/60, with/without f, 2^5 readings)
rng = np.random.default_rng(4); M = 20000; t = 0
for _ in range(M):
    R = rng.integers(0, 256, 256); r = analyse(list(R)); t += r['components'] == 1 and r['cycles'] == [1]
print(f'random array rooted tree: {t / M:.4f}; x 2 alphabets x 2 bases x 32 character readings = {128 * t / M:.2f} (upper bound on chance of finding one by trying them)')
