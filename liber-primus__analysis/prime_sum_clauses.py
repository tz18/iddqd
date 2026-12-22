"""Unsolved (LP2) clauses with prime GP sum vs composite clauses of similar length.
Prime sums (> 2) are odd, and a GP sum is odd exactly when the number of non-F runes is odd (F = 2 is the only even GP
value) - so prime vs non-prime trivially differs in parity / F count. Fair comparison: prime-sum clauses vs composite
ODD-sum clauses. Null: the 'prime' label permuted among odd-sum clauses within length bins (quartiles of rune count),
5,000 permutations. Features per clause: runes, words, mean word length, word-length sd, first/second/last word length,
F share, doublet rate, in-word gap-5 repeat rate, IoC, section (page) position, rune-frequency difference (chi2 of
pooled rune counts prime vs composite)."""
import numpy as np
from collections import defaultdict
from lp_common import UNS, VAL
rng = np.random.default_rng(31)
C = defaultdict(list)
for r in UNS: C[r['clause']].append(r)
def isp(n): return n > 1 and all(n % d for d in range(2, int(n ** .5) + 1))
rows = []
for cid, rs in C.items():
    c = np.array([r['c'] for r in rs]); s = int(sum(VAL[x] for x in c))
    wl = defaultdict(list)
    for r in rs: wl[(r['page'], r['word'])].append(r['c'])
    ws = list(wl.values()); L = np.array([len(w) for w in ws])
    g5 = sum(sum(w[i] == w[i + 5] for i in range(len(w) - 5)) for w in ws); g5n = sum(max(len(w) - 5, 0) for w in ws)
    cnt = np.bincount(c, minlength=29); n = len(c)
    rows.append(dict(sum=s, prime=isp(s), odd=s % 2 == 1, runes=n, words=len(ws), mean_wl=L.mean(), sd_wl=L.std(),
                     first=L[0], second=L[1] if len(L) > 1 else np.nan, last=L[-1], F_share=cnt[0] / n,
                     doublets=float(np.mean(c[1:] == c[:-1])) if n > 1 else np.nan, gap5=g5 / g5n if g5n else np.nan,
                     IoC=29 * (cnt * (cnt - 1)).sum() / (n * (n - 1)) if n > 1 else np.nan, page=rs[0]['page'], counts=cnt))
odd = [r for r in rows if r['odd']]
print(f'unsolved clauses: {len(rows)}; prime-sum {sum(r["prime"] for r in rows)}; odd-sum {len(odd)} '
      f'(prime {sum(r["prime"] for r in odd)}, composite {sum(not r["prime"] for r in odd)})')
lab = np.array([r['prime'] for r in odd]); runes = np.array([r['runes'] for r in odd])
bins = np.digitize(runes, np.quantile(runes, [.25, .5, .75]))
print('rune counts: prime median %d (range %d-%d); composite median %d (range %d-%d)' % (
    np.median(runes[lab]), runes[lab].min(), runes[lab].max(), np.median(runes[~lab]), runes[~lab].min(), runes[~lab].max()))
def perm():
    out = lab.copy()
    for b in np.unique(bins):
        i = np.where(bins == b)[0]; out[i] = rng.permutation(out[i])
    return out
feats = ['runes', 'words', 'mean_wl', 'sd_wl', 'first', 'second', 'last', 'F_share', 'doublets', 'gap5', 'IoC', 'page']
P = [perm() for _ in range(5000)]
print(f'\n{"feature":10s} {"prime":>8s} {"composite":>9s} {"diff":>8s} {"perm sd":>8s} {"z":>6s} {"P two-sided":>11s}')
for f in feats:
    v = np.array([r[f] for r in odd], float); ok = ~np.isnan(v)
    d = np.nanmean(v[lab & ok]) - np.nanmean(v[~lab & ok])
    nd = np.array([np.nanmean(v[p & ok]) - np.nanmean(v[~p & ok]) for p in P])
    print(f'{f:10s} {np.nanmean(v[lab & ok]):8.3f} {np.nanmean(v[~lab & ok]):9.3f} {d:+8.3f} {nd.std():8.3f} {(d - nd.mean()) / nd.std():+6.1f} {np.mean(np.abs(nd - nd.mean()) >= abs(d - nd.mean())):11.3f}')
def chi(l):
    a = sum(r['counts'] for r, x in zip(odd, l) if x); b = sum(r['counts'] for r, x in zip(odd, l) if not x)
    t = np.array([a, b], float); e = t.sum(1, keepdims=True) * t.sum(0, keepdims=True) / t.sum(); return ((t - e) ** 2 / e).sum()
c0 = chi(lab); cn = np.array([chi(p) for p in P[:2000]])
print(f'{"runes used":10s} chi2 prime vs composite rune frequencies {c0:.1f}; permutations mean {cn.mean():.1f} sd {cn.std():.1f}, P(>=) {np.mean(cn >= c0):.3f}')
