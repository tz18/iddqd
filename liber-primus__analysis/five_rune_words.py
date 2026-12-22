"""All unsolved words of exactly 5 runes: any patterns?
Checks, each against a null of runes shuffled across the unsolved stream with word lengths kept (500 reps), and solved
LP (ciphertext / plaintext) 5-rune words for reference:
  rune x position (5 columns) chi2; per-position IoC; within-word repeats at gaps 1-4; repeat patterns (isomorph class,
  e.g. ABCDA); exact repeated words and anagram repeats; first-last relations (equal, difference histogram chi2);
  GP sum: primes, mod 29; placement: share at clause start/end, pages; neighbours (are 5-rune words next to each other
  more often than chance?)."""
import numpy as np
from collections import Counter, defaultdict
from lp_common import UNS, R, VAL
NM = "F U TH O R C G W H N I J EO P X S T B E M L NG OE D A AE Y IA EA".split()
rng = np.random.default_rng(5)
def wordlist(recs, field):
    W = defaultdict(list); meta = {}
    for r in recs:
        if r[field] is None: continue
        k = (r['page'], r['word']); W[k].append(r[field]); meta[k] = (r['page'], r['clause'])
    return list(W.keys()), [np.array(v) for v in W.values()], meta
keys, ws, meta = wordlist(UNS, 'c')
isp = lambda n: n > 1 and all(n % d for d in range(2, int(n ** .5) + 1))
def pattern(w):
    m = {}; return ''.join(m.setdefault(x, 'ABCDE'[len(m)]) for x in w)
def stats(ws):
    f5 = [w for w in ws if len(w) == 5]; A = np.array(f5) if f5 else np.zeros((0, 5), int)
    out = {}
    t = np.array([np.bincount(A[:, j], minlength=29) for j in range(5)]); e = t.sum(1, keepdims=True) * t.sum(0, keepdims=True) / t.sum()
    out['rune x position chi2'] = float(((t - e) ** 2 / e).sum())
    for g in range(1, 5): out[f'repeats at gap {g}'] = int(sum((A[:, j] == A[:, j + g]).sum() for j in range(5 - g)))
    pc = Counter(pattern(w) for w in f5); out['words with any repeat'] = len(f5) - pc['ABCDE']
    c = Counter(tuple(w) for w in f5); out['exact repeated words (extra copies)'] = sum(v - 1 for v in c.values())
    ca = Counter(tuple(sorted(w)) for w in f5); out['anagram groups (extra members)'] = sum(v - 1 for v in ca.values()) - out['exact repeated words (extra copies)']
    out['first == last'] = int((A[:, 0] == A[:, 4]).sum())
    dh = np.bincount((A[:, 4] - A[:, 0]) % 29, minlength=29); out['last-first difference chi2'] = float(((dh - dh.mean()) ** 2 / dh.mean()).sum())
    s = [sum(VAL[x] for x in w) for w in f5]; out['GP sum prime'] = sum(isp(v) for v in s)
    sm = np.bincount(np.array(s) % 29, minlength=29); out['GP sum mod 29 chi2'] = float(((sm - sm.mean()) ** 2 / sm.mean()).sum())
    return out, pc
real, pc = stats(ws)
flat = np.concatenate(ws); cut = np.cumsum([len(w) for w in ws])[:-1]
nulls = [stats(np.split(rng.permutation(flat), cut))[0] for _ in range(500)]
n5 = sum(len(w) == 5 for w in ws)
print(f'unsolved: {len(ws)} words, {n5} of exactly 5 runes ({n5 / len(ws):.1%})')
print(f'{"statistic":38s} {"real":>8s} {"null mean":>9s} {"sd":>6s} {"z":>6s} {"P(>=)":>6s} {"P(<=)":>6s}')
for k in real:
    v = np.array([nn[k] for nn in nulls], float)
    print(f'{k:38s} {real[k]:8.1f} {v.mean():9.1f} {v.std():6.1f} {(real[k] - v.mean()) / max(v.std(), 1e-9):+6.1f} {np.mean(v >= real[k]):6.3f} {np.mean(v <= real[k]):6.3f}')
print('\nrepeat patterns (isomorph classes) among 5-rune words, real vs null mean:')
npc = Counter()
for _ in range(200):
    _, p = stats(np.split(rng.permutation(flat), cut)); npc.update(p)
for p in sorted(set(pc) | set(npc), key=lambda p: -pc[p]):
    print(f'  {p}: {pc[p]:4d}  (null {npc[p] / 200:6.1f})')
f5 = [(k, w) for k, w in zip(keys, ws) if len(w) == 5]
c = Counter(tuple(w) for _, w in f5)
rep = [(w, n) for w, n in c.items() if n > 1]
print('\nexactly repeated 5-rune words:', [('-'.join(NM[x] for x in w), n, [k for k, ww in f5 if tuple(ww) == w]) for w, n in rep] or 'none')
# placement
cl = defaultdict(list)
for k, w in zip(keys, ws): cl[meta[k]].append(len(w))
first = sum(v[0] == 5 for v in cl.values() if len(v) > 1); last = sum(v[-1] == 5 for v in cl.values() if len(v) > 1)
nc = sum(len(v) > 1 for v in cl.values()); share = n5 / len(ws)
adj = sum(a == 5 and b == 5 for a, b in zip([len(w) for w in ws][:-1], [len(w) for w in ws][1:]))
print(f'\nplacement: clause-first word is 5 runes in {first}/{nc} clauses, clause-last in {last}/{nc} (expected {share * nc:.1f} each);'
      f' adjacent 5-rune word pairs {adj} (expected ~{share ** 2 * (len(ws) - 1):.1f})')
pages = Counter(k[0] for k, _ in f5); print('per page:', dict(sorted(pages.items())))
for name, field in (('solved ciphertext', 'c'), ('solved plaintext', 'p')):
    _, sw, _ = wordlist([r for r in R if r['p'] is not None], field); s, spc = stats(sw)
    print(f'\n{name}: {sum(len(w) == 5 for w in sw)} five-rune words; ' + ', '.join(f'{k} {v:.0f}' for k, v in s.items()))
