"""Per-word restarting keys on unsolved words of >= 6 runes (user request).
Keys (values mod 29, restarting at each word's first rune):
  3301        : 3, 3, 0, 1 repeated
  square      : page-30 square sequence prime(F(n)+1) = 2, 3, 5, 7, 13, 23, 43, 79, 149, 263, 463, ...
  3301-square : 3301 - prime(F(n)+1) (how the square writes them)
  fib primes  : Fibonacci primes 2, 3, 5, 13, 89, 233, 1597, 28657, 514229, ...
Directions: p = c - k (Vigenere decrypt), p = c + k, p = k - c (Beaufort).
A hit = the whole decrypted word equals a dictionary word of the same rune length (Blake, solved LP plaintext, Agrippa,
Genesis KJV, Liber AL, two Tao translations; LP spelling with digraphs and letter-by-letter).
Run with any argument for the F rule (cipher F kept as F, key does not advance on it).
Chance: the same with 300 random keys of the same shape (uniform values; 4-periodic for 3301)."""
import re, glob, numpy as np
from collections import defaultdict
from lp_common import UNS, R
src = open('sum_preserving.py').read(); exec(src[src.index('L2I = {'):src.index('bl = re.findall')])
NM = "F U TH O R C G W H N I J EO P X S T B E M L NG OE D A AE Y IA EA".split()
Q = 29
# dictionary
dic = set(); freq = defaultdict(int)
texts = [open('sources/blake/_ALL.txt').read()] + [open(f, errors='ignore').read() for f in glob.glob('sources/books/*.txt')]
for t in texts:
    for w in re.findall(r'[A-Za-z]+', t):
        for dg in (True, False):
            s = spell(w.upper(), dg)
            if None not in s and len(s) >= 6: dic.add(tuple(s)); freq[tuple(s)] += 1
SW = defaultdict(list)
for r in R:
    if r['p'] is not None: SW[(r['page'], r['word'])].append(r['p'])
for w in SW.values():
    if len(w) >= 6: dic.add(tuple(w)); freq[tuple(w)] += 1
print(f'dictionary: {len(dic)} distinct words of >= 6 runes')
W = defaultdict(list)
for r in UNS: W[(r['page'], r['word'])].append(r['c'])
words = [(k, np.array(w)) for k, w in W.items() if len(w) >= 6]
print(f'unsolved words of >= 6 runes: {len(words)}')
isp = lambda n: n > 1 and all(n % d for d in range(2, int(n ** .5) + 1))
P = [n for n in range(2, 200000) if isp(n)]
F = [0, 1]
while len(F) < 60: F.append(F[-1] + F[-2])
sq = []
for f in F:
    if f < len(P) and (not sq or P[f] != sq[-1]): sq.append(P[f])
fibp = [f for f in F if f > 1 and (f < 10 ** 7 and isp(f) or f in (433494437, 2971215073))][:16]
KEYS = {'3301 (3,3,0,1)': [3, 3, 0, 1] * 4, 'square prime(F(n)+1)': sq[:16], '3301 - square': [3301 - v for v in sq[:16]],
        'Fibonacci primes': fibp}
for k, v in KEYS.items(): print(f'  key {k}: {v[:14]} -> mod 29 {[x % Q for x in v[:14]]}')
def run(key, op):
    key = np.array(key) % Q; hits = []
    for k, w in words:
        kk = np.resize(key, len(w))
        if FSKIP:                                   # solved-page F rule: cipher F stays F, key pauses on it
            j = np.cumsum(w != 0) - (w != 0); kk = np.resize(key, len(w) + 1)[j]
        p = (w - kk) % Q if op == 'c-k' else (w + kk) % Q if op == 'c+k' else (kk - w) % Q
        if FSKIP: p = np.where(w == 0, 0, p)
        if tuple(p) in dic: hits.append((k, w, p))
    return hits
rng = np.random.default_rng(3301)
import sys
FSKIP = len(sys.argv) > 1
print('F rule (cipher F = plaintext F, key pauses):', FSKIP)
for name, key in KEYS.items():
    for op in ('c-k', 'c+k', 'k-c'):
        hits = run(key, op)
        null = [len(run(np.resize(rng.integers(0, Q, 4), 16) if name.startswith('3301 (') else rng.integers(0, Q, 16), op)) for _ in range(300)]
        print(f'\n{name:22s} {op}: {len(hits)} full-word hits   (random keys: mean {np.mean(null):.2f}, P(>=) {np.mean(np.array(null) >= len(hits)):.2f})')
        for k, w, p in hits:
            print(f'   p{k[0]} w{k[1]}: {"-".join(NM[x] for x in w)}  ->  {"-".join(NM[x] for x in p)}  (corpus count {freq[tuple(p)]})')
