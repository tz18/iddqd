"""Is 3301 in the number block (pages 64-66)? Both readings: base 60 (0-9A-Za-x) and base 59 (no 'f'). Checks:
 written pairs '33' followed by '01'; adjacent values (33, 1); '3301' in the decimal digits of the values written
 one after another; '3301' in the decimal expansion of the whole block as one big number (big-endian bytes for base 60;
 base-59 digits for base 59); contiguous runs of values summing to 3301; total sum; tree paths (base 59) from any node
 up toward the root whose values sum to 3301. Expected counts from 5,000 random blocks of the same kind."""
import string, numpy as np, sys
from base60_functional_graph import grp
AL60 = (string.digits + string.ascii_uppercase + string.ascii_lowercase)[:60]
AL59 = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdeghijklmnopqrstuvwx'
v60 = [60 * AL60.index(a) + AL60.index(b) for a, b in grp]
v59 = [59 * AL59.index(a) + AL59.index(b) for a, b in grp]
def checks(v, base, tree):
    r = {}
    r["pairs (33, 1)"] = sum(1 for a, b in zip(v, v[1:]) if (a, b) == (33, 1))
    r["'3301' in value digits"] = ''.join(map(str, v)).count('3301')
    N = 0
    for x in v: N = N * (256 if base == 60 else base * base) + int(x)
    r["'3301' in big number"] = str(N).count('3301')
    c = np.concatenate([[0], np.cumsum(v)]); S = set(c.tolist())
    r['runs summing to 3301'] = sum(1 for x in c if x + 3301 in S)
    r['total = 3301'] = int(sum(v) == 3301)
    if tree:
        k = 0
        for i in range(256):
            s, u = 0, i
            for _ in range(300):
                s += u                  # path sum of node numbers from i up toward the root
                if s == 3301: k += 1; break
                if s > 3301 or v[u] == u: break
                u = v[u]
        r['tree paths (node numbers) summing to 3301'] = k
    return r
rng = np.random.default_rng(13)
for name, v, base in (('base 60', v60, 60), ('base 59', v59, 59)):
    real = checks(v, base, base == 59)
    ref = {k: [] for k in real}
    for _ in range(5000):
        R = [int(x) for x in rng.integers(0, 256 if base == 60 else 252, 256)]
        if base == 59:      # random rooted tree as parent array for the path test: random values otherwise
            pass
        for k, x in checks(R, base, False).items(): ref[k].append(x)
    print(f'\n{name}: total of values {sum(v)}')
    for k, x in real.items():
        if k in ref and ref[k]:
            R = np.array(ref[k]); print(f'  {k:42s} {x:4d}   random {R.mean():6.2f}  P(>= real) {np.mean(R >= x):.3f}')
        else: print(f'  {k:42s} {x:4d}')
for name, v in (('base 60', v60), ('base 59', v59)):
    s = ''.join(map(str, v)); i = s.find('3301')
    if i >= 0:
        pos = 0
        for k, x in enumerate(v):
            if pos + len(str(x)) > i: break
            pos += len(str(x))
        print(f'{name}: 3301 in written-out values starts in value #{k}:', v[k:k + 4], [grp[j] for j in range(k, k + 4)])
