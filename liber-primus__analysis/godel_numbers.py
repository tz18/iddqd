"""Goedel numbers of LP words (user idea: GP *sums* discard what primes are for; products/Goedel numbers keep it).
For a word r_1..r_L (rune indices 0..28), p_k = k-th prime:
  G1 = prod p_k^(index(r_k)+1)      classic Goedel number, order-preserving, invertible
  G2 = prod p_k^GP(r_k)             exponents are the Gematria Primus primes
  PI = prod GP(r_k)                 order-free: equal PI <=> anagrams
Hierarchical (clauses): GC = prod_j p_j^(S_j), S_j = GP sum of word j (only residues / substrings checked; huge).
Properties: G +- 1 prime; G mod 29 and mod 3301 uniformity; decimal contains 3301 / 1033; anagram pairs (same PI,
different order). Null: runes shuffled across the whole stream keeping word lengths (destroys any within-word structure).
Full table: results/godel_words.tsv."""
import numpy as np, gmpy2
from collections import Counter, defaultdict
from lp_common import UNS, R, VAL
NM = "F U TH O R C G W H N I J EO P X S T B E M L NG OE D A AE Y IA EA".split()
PR = [int(gmpy2.next_prime(1))]
while len(PR) < 200: PR.append(int(gmpy2.next_prime(PR[-1])))
def words(recs, field):
    out, cur, last = [], [], None
    for r in recs:
        if r[field] is None: continue
        k = (r['page'], r['word'])
        if k != last and cur: out.append((last, cur)); cur = []
        cur.append(r[field]); last = k
    out.append((last, cur)); return out
def G(word, gp_exp):
    g = gmpy2.mpz(1)
    for k, r in enumerate(word): g *= gmpy2.mpz(PR[k]) ** int(VAL[r] if gp_exp else r + 1)
    return g
def props(ws):
    out = Counter(); m29 = [Counter(), Counter()]; m3301 = [Counter(), Counter()]
    for w in ws:
        for v, gpe in enumerate((False, True)):
            g = G(w, gpe); s = g.digits()
            out[f'G{v + 1}-1 prime'] += bool(gmpy2.is_prime(g - 1)); out[f'G{v + 1}+1 prime'] += bool(gmpy2.is_prime(g + 1))
            out[f'G{v + 1} digits contain 3301'] += '3301' in s; out[f'G{v + 1} digits contain 1033'] += '1033' in s
            m29[v][int(g % 29)] += 1; m3301[v][int(g % 3301)] += 1
    for v in range(2):
        c = np.array([m29[v][i] for i in range(29)]); e = len(ws) / 29
        out[f'G{v + 1} mod 29 chi2'] = float(((c - e) ** 2 / e).sum())
        out[f'G{v + 1} == 0 mod 3301'] = m3301[v][0]
    pis = defaultdict(set)
    for w in ws: pis[int(np.prod([VAL[r] for r in w], dtype=object))].add(tuple(w))
    out['anagram pairs (same PI, diff order)'] = sum(len(s) * (len(s) - 1) // 2 for s in pis.values())
    return out
uns = words(UNS, 'c'); ws = [w for _, w in uns]
real = props(ws)
rng = np.random.default_rng(29)
flat = np.concatenate(ws); L = [len(w) for w in ws]; cut = np.cumsum(L)[:-1]
NULL = 20
null = [props([list(map(int, x)) for x in np.split(rng.permutation(flat), cut)]) for _ in range(NULL)]
print(f'unsolved: {len(ws)} words; null = runes shuffled across the stream, word lengths kept ({NULL} reps)')
for k in real:
    nv = np.array([n[k] for n in null], float)
    print(f'  {k:38s} real {real[k]:9.1f}   null {nv.mean():8.1f} ± {nv.std():6.1f}   z {(real[k] - nv.mean()) / max(nv.std(), 1e-9):+5.1f}   P(null >= real) {np.mean(nv >= real[k]):.2f}', flush=True)
for name, field in (('solved cipher', 'c'), ('solved plaintext', 'p')):
    sw = [w for _, w in words([r for r in R if r['p'] is not None], field)]; sp = props(sw)
    print(f'{name}: {len(sw)} words: ' + ', '.join(f'{k} {v:.0f}' for k, v in sp.items()))
# hierarchical clause numbers
cl = defaultdict(list)
for (pg, wi), w in uns: pass
cs, cur, last = [], [], None
for r in UNS:
    k = (r['page'], r['clause'])
    if k != last and cur: cs.append(cur); cur = []
    cur.append(r); last = k
cs.append(cur)
hits = Counter()
for c in cs:
    sums = [sum(VAL[r['c']] for r in grp) for _, grp in __import__('itertools').groupby(c, key=lambda r: r['word'])]
    g = gmpy2.mpz(1)
    for j, s in enumerate(sums): g *= gmpy2.mpz(PR[j]) ** s
    hits['mod 29 == 0'] += g % 29 == 0; hits['mod 3301 == 0'] += g % 3301 == 0; hits['digits contain 3301'] += '3301' in g.digits()
print(f'clause Goedel numbers ({len(cs)} clauses, exponents = word GP sums):', dict(hits))
with open('results/godel_words.tsv', 'w') as f:
    f.write('page\tword\trunes\tlen\tgp_sum\tPI\tG1\tG1_digits\tG2_digits\tG1_mod29\tG2_mod29\tG1-1_prime\tG1+1_prime\tG2-1_prime\tG2+1_prime\n')
    for (pg, wi), w in uns:
        g1, g2 = G(w, False), G(w, True)
        f.write(f"{pg}\t{wi}\t{'-'.join(NM[r] for r in w)}\t{len(w)}\t{sum(VAL[r] for r in w)}\t{int(np.prod([VAL[r] for r in w], dtype=object))}\t{g1}\t{len(g1.digits())}\t{len(g2.digits())}\t"
                f"{int(g1 % 29)}\t{int(g2 % 29)}\t{int(gmpy2.is_prime(g1 - 1))}\t{int(gmpy2.is_prime(g1 + 1))}\t{int(gmpy2.is_prime(g2 - 1))}\t{int(gmpy2.is_prime(g2 + 1))}\n")
print('table written: results/godel_words.tsv')
