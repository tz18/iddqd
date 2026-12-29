"""The claim: read the 256 bytes of the base-60 block (pages 64-66) as pointers (i -> B[i]), and they 'form a tree'.
Any map from 256 slots into 0..255 is a functional graph: every slot has one outgoing arrow, so every connected component
holds exactly one cycle, with trees hanging into it. 'A tree' can therefore only mean: one component whose cycle is a
self-loop (a root r with B[r] = r) - exactly a parent-pointer array - or, more loosely, one component.
Reports for the block (as written, reversed, 0- and 1-based): components, cycle lengths, fixed points, tree depth, leaves,
and Monte-Carlo probabilities for a random 256-byte array."""
import json, os, string, numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
dd = json.load(open(os.path.join(ROOT, 'liber-primus__explorer', 'data', 'lp.json')))
grp = []
for pg in [p for p in dd['pages'] if p['page'] in (64, 65, 66)]:
    for l in pg['lines']:
        grp += [g for g in ''.join(t[1] if t[0] in 'hn' else ' ' for t in l['t']).split() if len(g) == 2]
AL = (string.digits + string.ascii_uppercase + string.ascii_lowercase)[:60]
B = [AL.index(a) * 60 + AL.index(b) for a, b in grp]; assert len(B) == 256 and max(B) <= 255
def analyse(f):
    n = len(f); seen = [0] * n; comp_cycles = []
    for s in range(n):                       # find cycles
        path, x = {}, s
        while x not in path and not seen[x]: path[x] = len(path); x = f[x]
        if x in path and not seen[x]:
            cyc = [x]; y = f[x]
            while y != x: cyc.append(y); y = f[y]
            comp_cycles.append(len(cyc))
        for v in path: seen[v] = 1
    indeg = np.bincount(f, minlength=n); leaves = int((indeg == 0).sum())
    oncyc = set()
    for s in range(n):
        x = s
        for _ in range(n): x = f[x]
        y = x
        while True:
            oncyc.add(y); y = f[y]
            if y == x: break
    depth = 0
    for s in range(n):
        d, x = 0, s
        while x not in oncyc: x = f[x]; d += 1
        depth = max(depth, d)
    return dict(components=len(comp_cycles), cycles=sorted(comp_cycles, reverse=True), fixed=[i for i in range(n) if f[i] == i],
                leaves=leaves, max_depth=depth, on_cycle=len(oncyc), image=len(set(f)))
variants = {'as written, 0-based': B, 'reversed, 0-based': B[::-1]}
if __name__ == "__main__":
  for name, f in variants.items():
    print(f'{name:22s}', analyse(f))
  one = [b - 1 for b in B]
  print('1-based (value 0 would point outside):', sum(b == 0 for b in B), 'zero values')
  rng = np.random.default_rng(1); N = 20000; c1 = croot = 0; comps = []; deps = []; leav = []
  for _ in range(N):
    r = analyse(list(rng.integers(0, 256, 256))); comps.append(r['components']); deps.append(r['max_depth']); leav.append(r['leaves'])
    c1 += r['components'] == 1; croot += r['components'] == 1 and r['cycles'] == [1]
  comps = np.array(comps)
  print(f'random 256-byte arrays ({N}): P(one component) {c1 / N:.3f}; P(one component, cycle = single fixed point = rooted tree) {croot / N:.4f}')
  print(f'  components mean {comps.mean():.2f}; distribution ' + ', '.join(f'{k}:{(comps == k).mean():.3f}' for k in range(1, 8)))
  print(f'  leaves mean {np.mean(leav):.1f} sd {np.std(leav):.1f}; max depth mean {np.mean(deps):.1f} sd {np.std(deps):.1f}')
