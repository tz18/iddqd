"""Can removed doublets have become 5-lets (runes 5 apart equal)? Observed (unsolved): in-word doublets 0.63%, boundary
doublets 0.79% (same suppression); in-word 5-lets 102 vs 71.5 (+30), across-word 5-lets 361 vs 365.8 (chance).
Simulation on uniform random runes in the exact unsolved layout (words, pages, reading order), 300 reps per setting.
Repair rule applied in reading order to every doublet x[i] == x[i+1]: with prob s = 0.81 the second rune is replaced;
the replacement is x[i-4] (makes a 5-let backwards) with prob a, else a uniform rune != x[i].
  WORD-BLIND : every doublet in the stream is repaired this way (the doublet shortage is word-blind).
  WORD-AWARE : the copy-from-5-back option is used only when i-4 is in the same word (else uniform).
Find a that reproduces +30 in-word 5-lets and report the predicted across-word 5-let excess."""
import numpy as np
from lp_common import UNS
rng = np.random.default_rng(55)
wid = np.array([hash((r['page'], r['word'])) for r in UNS]); pg = np.array([r['page'] for r in UNS]); n = len(UNS)
def gen(a, aware):
    x = rng.integers(0, 29, n)
    for i in range(n - 1):
        if pg[i] != pg[i + 1] or x[i] != x[i + 1] or rng.random() > 0.81: continue
        if i >= 4 and rng.random() < a and (not aware or wid[i - 4] == wid[i + 1]) and x[i - 4] != x[i]: x[i + 1] = x[i - 4]
        else:
            v = rng.integers(0, 28); x[i + 1] = v + (v >= x[i])
    return x
def stats(x):
    same1 = x[1:] == x[:-1]; in1 = wid[1:] == wid[:-1]; ok1 = pg[1:] == pg[:-1]
    s5 = x[5:] == x[:-5]; in5 = wid[5:] == wid[:-5]; ok5 = pg[5:] == pg[:-5]
    return (same1 & in1).sum() / in1.sum(), (same1 & ~in1 & ok1).sum() / (~in1 & ok1).sum(), (s5 & in5).sum() - in5.sum() / 29, (s5 & ~in5 & ok5).sum() - (~in5 & ok5).sum() / 29
c = np.array([r['c'] for r in UNS]); o = stats(c)
print(f'OBSERVED: in-word doublets {o[0]:.2%}, boundary doublets {o[1]:.2%}, in-word 5-let excess {o[2]:+.1f}, across-word 5-let excess {o[3]:+.1f}')
for aware in (False, True):
    for a in ((0, .1, .2, .3) if not aware else (0, .2, .4, .6)):
        s = np.array([stats(gen(a, aware)) for _ in range(300)])
        print(f'{"WORD-AWARE" if aware else "WORD-BLIND":10s} a={a:.1f}: doublets in {s[:, 0].mean():.2%} / boundary {s[:, 1].mean():.2%}; '
              f'5-let excess in-word {s[:, 2].mean():+6.1f} ± {s[:, 2].std():4.1f}, across words {s[:, 3].mean():+6.1f} ± {s[:, 3].std():4.1f}', flush=True)
