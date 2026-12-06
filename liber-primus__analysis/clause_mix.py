"""Per-clause mix of short and long words. For each text: clauses of >= 4 words; statistics compared with a null that
deals the same words at random into clauses of the same sizes (global shuffle, 1000 times).
  D_short: dispersion of the number of short words (<= 3 runes) per clause (1 = random; <1 = every clause has a
           similar mix; >1 = clauses differ, some short-heavy, some long-heavy)
  none_short: clauses with no short word;  D_mean: dispersion of clause mean word length;  sd_in: mean within-clause sd
Blake is cut into 145-clause samples matching the unsolved clause sizes, so the z values are at the same power."""
import numpy as np, re
exec(open('clause_end_profile.py').read().split('hdr =')[0])
rng = np.random.default_rng(11)

def stats(cls, thr=3):
    k = np.array([sum(x <= thr for x in c) for c in cls]); n = np.array([len(c) for c in cls])
    p = k.sum() / n.sum()
    D = np.sum((k - n * p) ** 2 / (n * p * (1 - p))) / len(cls)
    allw = np.concatenate([np.array(c, float) for c in cls]); mu, sd = allw.mean(), allw.std()
    Dm = np.mean([((np.mean(c) - mu) * np.sqrt(len(c)) / sd) ** 2 for c in cls])
    return np.array([D, np.mean(k == 0) * 100, Dm, np.mean([np.std(c) for c in cls])])

def test(cls, nsh=1000):
    real = stats(cls); sizes = [len(c) for c in cls]; words = np.array([x for c in cls for x in c])
    sh = []
    for _ in range(nsh):
        w = rng.permutation(words); out, i = [], 0
        for s in sizes: out.append(list(w[i:i + s])); i += s
        sh.append(stats(out))
    sh = np.array(sh); return real, (real - sh.mean(0)) / sh.std(0), sh.mean(0)

names = ['D_short', 'no-short clauses %', 'D_mean', 'within-clause sd']
def show(label, res):
    real, z, null = res
    print(f'{label:30s} ' + ' | '.join(f'{n} {r:.2f} (null {m:.2f}, z {zz:+.1f})' for n, r, m, zz in zip(names, real, null, z)))

U, _ = clauses_from(UNS); U = [c for c in U if len(c) >= 4]
show('UNSOLVED (145)', test(U))
S, _ = clauses_from([r for r in R if r['p'] is not None]); S = [c for c in S if len(c) >= 4]
show(f'solved LP as written ({len(S)})', test(S))
for dig, tag in ((False, 'letters'), (True, 'LP spelling')):
    B = [c for c in blake(dig) if len(c) >= 4]
    bysize = defaultdict(list)
    for c in B: bysize[min(len(c), 60)].append(c)
    zs = []
    for rep in range(5):     # clause-size-matched samples
        samp = [bysize[min(len(c), 60)][rng.integers(len(bysize[min(len(c), 60)]))] if bysize[min(len(c), 60)] else B[rng.integers(len(B))] for c in U]
        res = test(samp, 300); zs.append(res[1])
        if rep == 0: show(f'Blake {tag}, size-matched', res)
    print(f'{"":30s} z over 5 samples: ' + ' | '.join(f'{n} {np.mean(z):+.1f} +/- {np.std(z):.1f}' for n, z in zip(names, np.array(zs).T)))
