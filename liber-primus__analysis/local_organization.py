"""Looking for LOCAL organisation that averages out globally. Idea: a property can be ~0 on average while being
strong in individual units (some clauses sorted up, others down; some pages biased toward some runes, others away).
That shows up as excess DISPERSION of the per-unit statistic, not in its mean. Each test: statistic per unit,
spread across units vs a null that keeps everything except the property tested.
Nulls:
  within-unit shuffle  - permute words in a clause / runes in a word (keeps composition, breaks order)
  circular shift       - rotate the whole rune stream against the layout by a random offset (keeps every property of
                         the rune sequence - doublets, local runs - and of the layout; breaks only their alignment)
"""
import numpy as np
from collections import defaultdict
from scipy import stats
from lp_common import UNS, VAL
rng = np.random.default_rng(13)
c = np.array([r['c'] for r in UNS]); n = len(c)
lay = {k: np.array([r[k] for r in UNS]) for k in ('word', 'clause', 'page', 'para', 'line', 'seg')}
NS = 300
def z(real, null): null = np.asarray(null); return (real - null.mean()) / null.std(), (1 + np.sum(null >= real)) / (len(null) + 1)
def row(name, real, null, fmt='{:.3f}'):
    zz, p = z(real, null)
    print(f'  {name:62s} {fmt.format(real):>9s}  null {fmt.format(np.mean(null)):>9s}  z {zz:+5.1f}  p(>=) {p:.3f}')

words = defaultdict(list); wclause = {}; worder = []
for i, r in enumerate(UNS):
    if r['word'] not in words: worder.append(r['word'])
    words[r['word']].append(i); wclause[r['word']] = r['clause']
clauses = defaultdict(list)
for w in worder: clauses[wclause[w]].append(len(words[w]))
CL = [v for v in clauses.values() if len(v) >= 4]

def ktau(seq):
    seq = np.asarray(seq); m = len(seq); s = 0
    for i in range(m):
        s += np.sum(np.sign(seq[i + 1:] - seq[i]))
    return s / (m * (m - 1) / 2)

print('A. Word lengths sorted inside clauses (Kendall tau of length vs position; clauses >= 4 words, n=%d)' % len(CL))
def A(cls):
    t = np.array([ktau(x) for x in cls]); return t.var(), np.mean(np.abs(t)), np.mean(np.abs(t) == 1)
real = A(CL); null = np.array([A([list(rng.permutation(x)) for x in CL]) for _ in range(NS)])
row('variance of tau across clauses (local sorting both ways)', real[0], null[:, 0])
row('mean |tau|', real[1], null[:, 1])
row('share of clauses perfectly sorted (either way)', real[2], null[:, 2])

print('\nB. Runes sorted inside words (tau of rune index vs position; words >= 4 runes)')
W = [c[words[w]] for w in worder if len(words[w]) >= 4]
def B(ws):
    t = np.array([ktau(x) for x in ws]); return t.var(), np.mean(np.abs(t) == 1)
real = B(W); null = np.array([B([rng.permutation(x) for x in W]) for _ in range(100)])
row('variance of tau across words', real[0], null[:, 0]); row('share of words monotone (either way)', real[1], null[:, 1])

print('\nC. Local rune composition: chi2 of unit x rune table (circular-shift null)')
def chi2(cc, unit):
    u = np.unique(unit, return_inverse=True)[1]
    T = np.zeros((u.max() + 1, 29)); np.add.at(T, (u, cc), 1)
    E = T.sum(1, keepdims=True) * T.sum(0, keepdims=True) / T.sum(); return ((T - E) ** 2 / E).sum()
shifts = rng.integers(1, n, NS)
for k in ('seg', 'page', 'para', 'line', 'clause'):
    row(f'{k}', chi2(c, lay[k]), [chi2(np.roll(c, s), lay[k]) for s in shifts], '{:.0f}')

print('\nD. Runes by position in word (first / middle / last / single) - chi2 (circular-shift null)')
pos = np.zeros(n, int)
for w in worder:
    ix = words[w]
    if len(ix) == 1: pos[ix[0]] = 3
    else: pos[ix[0]] = 0; pos[ix[-1]] = 2; pos[ix[1:-1]] = 1
row('rune x position-in-word', chi2(c, pos), [chi2(np.roll(c, s), pos) for s in shifts], '{:.0f}')
first = np.array([words[w][0] for w in worder]); last = np.array([words[w][-1] for w in worder])
fl = lambda cc: np.mean(cc[first[1:]] == cc[last[:-1]])
row('first rune of a word = last rune of the previous word (rate)', fl(c), [fl(np.roll(c, s)) for s in shifts])
fl2 = lambda cc: np.mean([cc[words[w][0]] == cc[words[w][-1]] for w in worder if len(words[w]) >= 3])
row('first rune = last rune within a word (words >= 3)', fl2(c), [fl2(np.roll(c, s)) for s in shifts[:100]])

print('\nE. Local repeats at distance k inside pages: per-page dispersion, k = 2..40 (within-page shuffle null)')
pages = [np.where(lay['page'] == p)[0] for p in np.unique(lay['page'])]
def lagcounts(cc):
    out = np.zeros((len(pages), 41))
    for j, ix in enumerate(pages):
        s = cc[ix]
        for k in range(2, 41): out[j, k] = np.sum(s[k:] == s[:-k]) if len(s) > k else 0
    return out
def expected():
    out = np.zeros((len(pages), 41))
    for j, ix in enumerate(pages):
        f = np.bincount(c[ix], minlength=29); L = len(ix); ic = np.sum(f * (f - 1)) / (L * (L - 1))
        for k in range(2, 41): out[j, k] = max(L - k, 0) * ic
    return out
Ex = expected(); real = lagcounts(c)
null = [lagcounts(np.concatenate([rng.permutation(c[ix]) for ix in pages]))[:, :] for _ in range(100)]
order = np.concatenate(pages); null = [nl for nl in null]
disp = lambda M: (((M - Ex)[:, 2:] ** 2) / np.maximum(Ex[:, 2:], 1)).sum(0)
rd = disp(real); nd = np.array([disp(m) for m in null])
zk = (rd - nd.mean(0)) / nd.std(0)
print('  per-k dispersion z (k=2..40): ' + ' '.join(f'{k}:{v:+.1f}' for k, v in zip(range(2, 41), zk) if abs(v) > 2) + f'   | max z {zk.max():+.1f} at k={2 + zk.argmax()}')
cell = (real - Ex)[:, 2:] / np.sqrt(np.maximum(Ex[:, 2:], 1))
ncell = np.array([((m - Ex)[:, 2:] / np.sqrt(np.maximum(Ex[:, 2:], 1))).max() for m in null])
j, k = np.unravel_index(cell.argmax(), cell.shape)
print(f'  strongest single page/lag: page {np.unique(lay["page"])[j]} k={k + 2}: z {cell.max():.1f} (best of {cell.size} cells; null best mean {ncell.mean():.1f}, 95% {np.percentile(ncell, 95):.1f})')
over = (cell > 3).sum(); nover = [(((m - Ex)[:, 2:] / np.sqrt(np.maximum(Ex[:, 2:], 1))) > 3).sum() for m in null]
row('page/lag cells with z > 3', over, nover, '{:.0f}')

print('\nF. Word-length order per paragraph: dispersion of lag-1 correlation (within-paragraph word shuffle)')
pw = defaultdict(list)
for w in worder: pw[UNS[words[w][0]]['para']].append(len(words[w]))
P = [v for v in pw.values() if len(v) >= 20]
def F(ps): r = np.array([np.corrcoef(v[:-1], v[1:])[0, 1] for v in ps]); return r.var(), r.mean()
real = F(P); null = np.array([F([list(rng.permutation(v)) for v in P]) for _ in range(NS)])
row(f'variance of lag-1 across {len(P)} paragraphs', real[0], null[:, 0])

print('\nG. GP sums: clause sums sorted within paragraphs? (tau of word GP sum vs position in clause)')
gw = defaultdict(list)
for w in worder: gw[wclause[w]].append(sum(VAL[c[i]] for i in words[w]))
G = [v for v in gw.values() if len(v) >= 4]
real = A(G); null = np.array([A([list(rng.permutation(x)) for x in G]) for _ in range(NS)])
row('variance of tau (word GP sum vs position)', real[0], null[:, 0])
row('share of clauses perfectly sorted by word GP sum', real[2], null[:, 2])

print('\nE2. Same as E on the autokey-removed stream d_i = c_i - c_(i-1) (where pages 69-70 showed period 13)')
c_raw = c.copy(); c = np.concatenate([[0], (c_raw[1:] - c_raw[:-1]) % 29])
Ex = expected(); real = lagcounts(c)
null = [lagcounts(np.concatenate([rng.permutation(c[ix]) for ix in pages])) for _ in range(100)]
rd = disp(real); nd = np.array([disp(m) for m in null]); zk = (rd - nd.mean(0)) / nd.std(0)
print('  per-k dispersion z: ' + ' '.join(f'{k}:{v:+.1f}' for k, v in zip(range(2, 41), zk) if abs(v) > 2) + f'   | max z {zk.max():+.1f} at k={2 + zk.argmax()}')
cell = (real - Ex)[:, 2:] / np.sqrt(np.maximum(Ex[:, 2:], 1))
ncell = np.array([((m - Ex)[:, 2:] / np.sqrt(np.maximum(Ex[:, 2:], 1))).max() for m in null])
top = np.argsort(cell.ravel())[::-1][:5]
print('  top page/lag cells: ' + ', '.join(f'page {np.unique(lay["page"])[i // cell.shape[1]]} k={i % cell.shape[1] + 2} z {cell.ravel()[i]:.1f}' for i in top)
      + f'  (null best mean {ncell.mean():.1f}, 95% {np.percentile(ncell, 95):.1f})')
