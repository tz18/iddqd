"""Check of a reported result: blind scan of relations c[i] = a + b*c[i-L] (mod 29, runes as GP indices 0-28) for
pairs inside words, L = 1..8, a in 0..28, b in 1..28 (8*29*28 = 6,496 relations). Reported: L=6, a=24, b=-2 first,
77 hits vs 44, z +5.0. Here: the same scan on the unsolved text (segments 7-15), the expected count per relation
(pairs at lag L inside words / 29), and the search-adjusted p: the best z of the scan on 200 null texts
(same words, same lengths, runes drawn uniformly at random; and runes shuffled among all words)."""
import json, numpy as np
d = json.load(open('../liber-primus__explorer/data/lp.json'))
GP = "ᚠᚢᚦᚩᚱᚳᚷᚹᚻᚾᛁᛄᛇᛈᛉᛋᛏᛒᛖᛗᛚᛝᛟᛞᚪᚫᚣᛡᛠ"; IDX = {g: i for i, g in enumerate(GP)}
import sys
JOIN = len(sys.argv) > 1 and sys.argv[1] == 'join'     # join words split across line ends (line ending in a rune)
words = []; cur = []
for p in d['pages']:
    for l in p['lines']:
        if not 7 <= l['s'] <= 15: continue
        for t in l['t']:
            if t[0] == 'r': cur.append(IDX[t[1]])
            else:
                if cur: words.append(cur)
                cur = []
        if not JOIN and cur: words.append(cur); cur = []
    if cur: words.append(cur); cur = []
print('words split at line ends are', 'joined' if JOIN else 'counted as two pieces')
lens = [len(w) for w in words]
def scan(ws):
    best = []
    for L in range(1, 9):
        x = np.array([w[i - L] for w in ws for i in range(L, len(w))]); y = np.array([w[i] for w in ws for i in range(L, len(w))])
        n = len(x); e = n / 29
        cnt = np.zeros((29, 29), int)          # cnt[a, b] for b 0..28
        for b in range(1, 29):
            r = (y - b * x) % 29; cnt[:, b] = np.bincount(r, minlength=29)
        z = (cnt[:, 1:] - e) / np.sqrt(e * 28 / 29)
        a, b = np.unravel_index(np.argmax(z), z.shape); best.append((z[a, b], L, a, b + 1, cnt[a, b + 1], e))
    return max(best), best
(zr, L, a, b, c, e), per = scan(words)
print(f'unsolved text: {len(words)} words; best relation L={L}, a={a}, b={b} (= {b - 29}) : {c} hits vs {e:.1f}, z {zr:+.2f}')
for z, L_, a_, b_, c_, e_ in per: print(f'   best at L={L_}: a={a_}, b={b_}, {c_} vs {e_:.1f}, z {z:+.2f}')
x = [(w[i - 6], w[i]) for w in words for i in range(6, len(w))]; print('check L=6, a=24, b=27 (-2):', sum((y - 24 - 27 * xx) % 29 == 0 for xx, y in x), 'of', len(x), 'pairs')
rng = np.random.default_rng(23)
NNULL = 1000; allr = np.concatenate(words)
mx_u, mx_s = [], []
for k in range(NNULL):
    mx_u.append(scan([list(rng.integers(0, 29, n)) for n in lens])[0][0])
    perm = rng.permutation(allr); ws, i = [], 0
    for n in lens: ws.append(list(perm[i:i + n])); i += n
    mx_s.append(scan(ws)[0][0])
for name, m in (('uniform random runes', mx_u), ('runes shuffled among words', mx_s)):
    m = np.array(m); print(f'best z of the scan on {name}: mean {m.mean():.2f}, sd {m.std():.2f}, max {m.max():.2f}; P(best >= {zr:.2f}) = {np.mean(m >= zr):.3f}; P(best >= 5.0) = {np.mean(m >= 5.0):.3f}')
# replication: does the winner hold in each half of the text, and does each half's own scan find it?
h = len(words) // 2
for name, ws in (('first half', words[:h]), ('second half', words[h:])):
    x = [(w[i - 6], w[i]) for w in ws for i in range(6, len(w))]; k = sum((y - 24 - 27 * xx) % 29 == 0 for xx, y in x); e = len(x) / 29
    (z, L, a, b, c, _), _ = scan(ws)
    print(f'{name}: L=6 a=24 b=-2 {k} vs {e:.1f} (z {(k - e) / np.sqrt(e * 28 / 29):+.2f}); own scan winner L={L} a={a} b={b} z {z:+.2f}')
