"""v2: statistic = mean partner score of the top-k hits (count above a threshold had no power on planted text).
Order-aware null for u15_crib.py. The wrong-shift null there only re-detects that w follows the English-difference
distribution (already known). Here: w shuffled WITHIN each run (same values, order broken) - if real U15 holds words in
order, the real count of good partners beats the shuffles. Also: on planted text, how many of the top hits are TRUE
(the crib word really is at that spot)?"""
import numpy as np
s = open('u15_crib.py').read(); exec(s[:s.index('# ---------------- planted')])
NS = 19
def counts(runs):
    res = drag(runs, 0); sc = np.concatenate([r[0] for r in res]); L = np.array([len(vocab[i]) for r in res for i in r[1]])
    out = {}
    for lo in (5, 6, 7):
        x = np.sort(sc[L >= lo])[::-1]
        for k in (10, 50, 200): out[f'top{k} mean, crib>={lo}'] = round(float(x[:k].mean()), 4)
    return out
def shuffled(runs, rng):
    out = []
    for F, w in runs:
        w = w.copy(); ok = w >= 0; w[ok] = rng.permutation(w[ok]); out.append((F, w))
    return out
def test(label, runs, rng):
    real = counts(runs); null = [counts(shuffled(runs, rng)) for _ in range(NS)]
    print(f'== {label}')
    for b in real:
        nb = np.array([n[b] for n in null])
        print(f'   {b}: real {real[b]}, within-run shuffles mean {nb.mean():.1f} sd {nb.std():.1f} -> z {(real[b] - nb.mean()) / max(nb.std(), 1e-9):+.1f}, rank {1 + np.sum(nb >= real[b])} of {NS + 1}', flush=True)
rng = np.random.default_rng(15)
for t in range(2):
    st = rng.integers(0, len(held) - 2000); p = held[st:st + 1903]
    runs = runs_from_w(lambda B, p=p: (gp[p[B]] - gp[p[B - 28]]) % Q, len(p))
    res = drag(runs, 0); sc = np.concatenate([r[0] for r in res]); rows = [(r, i) for r in res for i in range(len(r[0]))]
    Ls = np.array([len(vocab[r[1][i]]) for r, i in rows]); o = [j for j in np.argsort(-sc) if Ls[j] >= 6][:50]
    true = 0
    for j in o:
        r, i = rows[j]; F = runs[r[2][i]][0]; word = vocab[r[1][i]]; k = r[4][i]
        pos = F - 20 + k + (28 if r[3][i] == 1 else 0)
        true += tuple(p[pos:pos + len(word)]) == word
    print(f'PLANTED #{t + 1}: true cribs among top 50 hits (>= 6 runes): {true}', flush=True)
    test(f'PLANTED #{t + 1}', runs, rng)
start = next(i for i, r in enumerate(UNS) if r['page'] == 30)
sec = np.array([r['c'] for r in UNS[start:start + 1903]]); d = np.full(len(sec), -1); d[1:] = (sec[1:] - sec[:-1]) % Q
test('REAL U15', runs_from_w(lambda B: (d[B] - d[B - 28] - 24) % Q, len(sec)), rng)
