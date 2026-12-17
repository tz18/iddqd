"""Words of >= 5 runes in the unsolved text: how many runes repeat exactly 5 positions apart within the word
(rune i == rune i+5). A word of L runes has max(L-5, 0) such pairs; under uniform independent runes each matches with
chance 1/29, so the expected number of words with k repeats is a sum of binomials. Note: a 5-rune word has no pair 5 apart
(positions 0..4), so it can only score 0. Bucketed: words by number of repeats. Unbucketed: by word length x repeats,
and every word with a repeat."""
import numpy as np
from math import comb
from collections import Counter, defaultdict
from lp_common import UNS
NM = "F U TH O R C G W H N I J EO P X S T B E M L NG OE D A AE Y IA EA".split()
words = defaultdict(list)
for r in UNS: words[(r['page'], r['word'])].append(r['c'])
ws = [(k, w) for k, w in words.items() if len(w) >= 5]
def reps(w, g=5): return sum(w[i] == w[i + g] for i in range(len(w) - g))
def expected(ws, g=5, q=1 / 29):
    e = Counter()
    for _, w in ws:
        n = max(len(w) - g, 0)
        for k in range(n + 1): e[k] += comb(n, k) * q ** k * (1 - q) ** (n - k)
    return e
obs = Counter(reps(w) for _, w in ws); ex = expected(ws)
print(f'unsolved: {len(words)} words, {len(ws)} of them >= 5 runes; total pairs 5 apart: {sum(max(len(w) - 5, 0) for _, w in ws)}; '
      f'repeats: {sum(reps(w) for _, w in ws)} (expected {sum(max(len(w) - 5, 0) for _, w in ws) / 29:.1f})')
print('\nBUCKETED  (words by number of gap-5 repeats)')
print(f'  {"repeats":>7s} {"words":>6s} {"expected":>9s}')
for k in range(max(max(obs), 3) + 1): print(f'  {k:>7d} {obs[k]:>6d} {ex[k]:>9.1f}')
print('\nUNBUCKETED  (word length x repeats; observed / expected)')
byL = defaultdict(list)
for k, w in ws: byL[len(w)].append((k, w))
K = max(max(obs), 2)
print(f'  {"len":>3s} {"words":>5s} {"pairs":>5s} ' + ' '.join(f'{"rep=" + str(k):>12s}' for k in range(K + 1)))
for L in sorted(byL):
    o = Counter(reps(w) for _, w in byL[L]); e = expected(byL[L])
    print(f'  {L:>3d} {len(byL[L]):>5d} {len(byL[L]) * (L - 5):>5d} ' + ' '.join(f'{o[k]:>5d}/{e[k]:6.1f}' for k in range(K + 1)))
print('\nwords with a gap-5 repeat (page, word#, runes, repeated rune @ positions):')
for (pg, wi), w in ws:
    hits = [(i, i + 5) for i in range(len(w) - 5) if w[i] == w[i + 5]]
    if hits: print(f'  p{pg} w{wi} L{len(w)}: {"-".join(NM[x] for x in w)}   ' + ', '.join(f'{NM[w[i]]}@{i}/{j}' for i, j in hits))
