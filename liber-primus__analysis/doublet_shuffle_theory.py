"""User theory: ciphertext made normally (random-looking key), then doublets removed by ONE shuffle:
  (1) a word containing a doublet -> its runes shuffled once;
  (2) a doublet between two words of a clause -> that clause's word order shuffled once.
Clause/page boundaries are untouched by the procedure, so doublets there should stay at 1/29.
Simulation: uniform random runes in the exact unsolved layout (words, clauses, pages), the procedure applied
(order (1) then (2), and (2) then (1)), 2,000 reps -> doublet rates by boundary type vs observed.
Side effect: (2) scrambles word order in the clauses it touches -> how much of the English clause-end effect
(last word longer) survives? Plaintext word lengths from Blake (LP spelling, clauses split at . , ; : ! ?) and from the
solved LP plaintext; the clause-end statistic = mean length of last word minus clause mean (clauses >= 4 words)."""
import re, numpy as np
from lp_common import UNS, R
src = open('sum_preserving.py').read(); exec(src[src.index('L2I = {'):src.index('bl = re.findall')])
rng = np.random.default_rng(7)
# layout: list of pages -> clauses -> words (lengths)
def layout(recs):
    pages = []; lp = lc = lw = None
    for r in recs:
        if r['page'] != lp: pages.append([]); lc = lw = None
        if r['clause'] != lc: pages[-1].append([]); lw = None
        if r['word'] != lw: pages[-1][-1].append(0)
        pages[-1][-1][-1] += 1; lp, lc, lw = r['page'], r['clause'], r['word']
    return pages
LAY = layout(UNS)
def kinds_of(pages):
    """flatten -> rune list with boundary type before each rune: 0 in-word, 1 between words, 2 clause, 3 page"""
    out_r, out_k = [], []
    for pi, pg in enumerate(pages):
        for ci, cl in enumerate(pg):
            for wi, w in enumerate(cl):
                for i, x in enumerate(w):
                    out_r.append(x); out_k.append(0 if i else 1 if wi else 2 if ci else 3)
    return np.array(out_r), np.array(out_k)
def has_internal(w): return any(a == b for a, b in zip(w[:-1], w[1:]))
def step_words(pages):
    for pg in pages:
        for cl in pg:
            for j, w in enumerate(cl):
                if has_internal(w): cl[j] = list(rng.permutation(w))
def step_clauses(pages):
    for pg in pages:
        for ci, cl in enumerate(pg):
            if any(a[-1] == b[0] for a, b in zip(cl[:-1], cl[1:])):
                pg[ci] = [cl[i] for i in rng.permutation(len(cl))]
def simulate(order):
    pages = [[[list(rng.integers(0, 29, n)) for n in cl] for cl in pg] for pg in LAY]
    for s in order: s(pages)
    r, k = kinds_of(pages); dbl = np.r_[False, r[1:] == r[:-1]]
    return [dbl[k == t].sum() for t in range(4)], [(k == t).sum() for t in range(4)]
r_obs = np.array([x['c'] for x in UNS]); _, k_obs = kinds_of([[[[0] * n for n in cl] for cl in pg] for pg in LAY])
obs = [int(np.sum((r_obs[1:] == r_obs[:-1]) & (k_obs[1:] == t))) for t in range(4)]
NAMES = ['in-word', 'between words (same clause)', 'across clause boundary', 'across page']
for label, order in (('words then clauses', (step_words, step_clauses)), ('clauses then words', (step_clauses, step_words))):
    sims = np.array([simulate(order)[0] for _ in range(2000)]); n = simulate(order)[1]
    print(f'\n== procedure: {label} (2,000 simulations, uniform random runes in the unsolved layout)')
    for t in range(4):
        print(f'   {NAMES[t]:30s} n {n[t]:5d}: simulated {sims[:, t].mean() / n[t]:.2%} ({sims[:, t].mean():6.1f} ± {sims[:, t].std():4.1f})   '
              f'observed {obs[t] / n[t]:.2%} ({obs[t]})   P(sim <= obs) {np.mean(sims[:, t] <= obs[t]):.4f}')
    tot = sims.sum(1); print(f'   all boundaries: simulated {tot.mean():.0f} ± {tot.std():.1f} vs observed {sum(obs)}  P(sim <= obs) {np.mean(tot <= sum(obs)):.4f}')
# ---- clause-end side effect on English
def blake_clauses():
    txt = open('sources/blake/_ALL.txt').read()
    out = []
    for c in re.split(r'[.,;:!?]', txt):
        ws = [len(spell(w, True)) for w in re.findall(r'[A-Za-z]+', c)]
        if len(ws) >= 4: out.append(ws)
    return out
def lp_clauses():
    cl = {}
    for r in R:
        if r['p'] is None: continue
        cl.setdefault((r['page'], r['clause']), {}).setdefault(r['word'], 0); cl[(r['page'], r['clause'])][r['word']] += 1
    return [list(v.values()) for v in cl.values() if len(v) >= 4]
def end_effect(cls): return np.mean([c[-1] - np.mean(c) for c in cls])
uns_cl = [list(v) for v in __import__('collections').OrderedDict(((r['page'], r['clause']), None) for r in UNS)]
ucl = [cl for pg in LAY for cl in pg if len(cl) >= 4]
print(f'\nclause-end effect (last word minus clause mean, runes; clauses >= 4 words): unsolved {end_effect(ucl):+.2f} ({len(ucl)} clauses)')
for name, cls in (('Blake', blake_clauses()), ('solved LP plaintext', lp_clauses())):
    before = end_effect(cls); after = []
    for _ in range(200):
        out = []
        for c in cls:
            # P(clause gets shuffled) = P(any between-word doublet) with random runes = 1 - (28/29)^(words-1)
            out.append([c[i] for i in rng.permutation(len(c))] if rng.random() < 1 - (28 / 29) ** (len(c) - 1) else c)
        after.append(end_effect(out))
    after = np.array(after); se = np.std([c[-1] - np.mean(c) for c in cls]) / np.sqrt(len(ucl))
    print(f'   {name:20s} before {before:+.2f}, after procedure {after.mean():+.2f}  (sampling sd at the unsolved clause count ~{se:.2f});'
          f' unsolved {end_effect(ucl):+.2f} is {(end_effect(ucl) - after.mean()) / se:+.1f} sd from the procedure\'s prediction')
