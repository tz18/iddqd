"""The 5-dot graphic (images 24, 40, 73; same point set, mirrored) as a sliding grille over the unsolved pages.
Dots and rune boxes share the 2400x3600 pixel frame. Sliding: hole 1 is put on the centre of every rune in reading order;
each other hole reads the rune whose box centre is nearest to it (within half a rune pitch / half a line pitch), if any.
The grille stream = the runes read, group by group, holes in a fixed order.
Orientations: as on image 24, flipped top-bottom (as on 40), flipped left-right (as on 73), both. Hole orders: top-to-bottom,
left-to-right, and each orientation's own dot order. Anchor hole: each of the 5 dots in turn.
Rearranging runes cannot change their (flat, IoC 1.002) frequencies, so a grille alone cannot yield English. Test that can:
the doublet shortage marks runes consecutive in the ENCRYPTION order (written order: 0.66%). If the grille defined that
order, consecutive runes in the grille stream would show the shortage. Null: 300 random 5-hole grilles with the same
bounding box (730 x 300 px). Also: IoC of the grille stream at periods 1-12 (a periodic key in grille order)."""
import json, numpy as np
d = json.load(open('../liber-primus__explorer/data/lp.json'))
GP = "ᚠᚢᚦᚩᚱᚳᚷᚹᚻᚾᛁᛄᛇᛈᛉᛋᛏᛒᛖᛗᛚᛝᛟᛞᚪᚫᚣᛡᛠ"; IDX = {g: i for i, g in enumerate(GP)}
DOTS = np.array([(1297, 2867), (1527, 2936), (797, 3106), (1479, 3128), (992, 3167)], float)   # image 24
pages = []
for p in d['pages']:
    rs = [t for l in p['lines'] if 7 <= l['s'] <= 15 for t in l['t'] if t[0] == 'r' and len(t) >= 6]
    if len(rs) >= 20:
        xy = np.array([((t[2] + t[4]) / 2, (t[3] + t[5]) / 2) for t in rs]); c = np.array([IDX[t[1]] for t in rs])
        pages.append((p['page'], xy, c))
PX, PY = 27.5, 94        # half rune pitch, half line pitch (tolerances)
def grille_stream(offsets, anchor_order=True):
    out = []
    for _, xy, c in pages:
        for i in range(len(c)):
            grp = []
            for o in offsets:
                q = xy[i] + o; dd = np.abs(xy - q); m = (dd[:, 0] <= PX) & (dd[:, 1] <= PY)
                if m.any(): j = np.where(m)[0][np.argmin(((xy[m] - q) ** 2).sum(1))]; grp.append(c[j])
            out += grp
            out.append(-1)                                        # group separator (pairs across groups not counted)
    return np.array(out)
def doublets(s):
    a, b = s[:-1], s[1:]; ok = (a >= 0) & (b >= 0); return (a[ok] == b[ok]).sum() / ok.sum(), ok.sum()
def ioc_period(s, P):
    s = s[s >= 0]; v = []
    for k in range(P):
        col = s[k::P]; n = len(col); cnt = np.bincount(col, minlength=29); v.append(29 * (cnt * (cnt - 1)).sum() / (n * (n - 1)))
    return np.mean(v)
def orient(D, flip_tb, flip_lr):
    D = D.copy()
    if flip_tb: D[:, 1] = -D[:, 1]
    if flip_lr: D[:, 0] = -D[:, 0]
    return D
results = []
for name, tb, lr in (('as on image 24', 0, 0), ('flipped top-bottom (image 40)', 1, 0), ('flipped left-right (image 73)', 0, 1), ('both flips', 1, 1)):
    D = orient(DOTS, tb, lr)
    for order_name, order in (('top-to-bottom', np.argsort(D[:, 1])), ('left-to-right', np.argsort(D[:, 0])), ('listed order', np.arange(5))):
        for anchor in range(5):
            offs = D[order] - D[anchor]
            s = grille_stream(offs); r, n = doublets(s); results.append((name, order_name, anchor, r, n, s))
rng = np.random.default_rng(5)
null = []
for _ in range(300):
    R = np.c_[rng.uniform(0, 730, 5), rng.uniform(0, 300, 5)]; R = R[np.argsort(R[:, 1])]
    null.append(doublets(grille_stream(R - R[rng.integers(5)]))[0])
null = np.array(null)
print(f'written order doublets: 0.66%;  random 5-hole grilles (same box): mean {null.mean():.2%}, sd {null.std():.2%}, min {null.min():.2%}')
print(f'{"orientation":32s} {"hole order":14s} anchor  doublets (pairs)   z vs random grilles')
for name, on, a, r, n, s in results:
    print(f'{name:32s} {on:14s} {a + 1:6d}  {r:6.2%} ({n:6d})   {(r - null.mean()) / null.std():+5.1f}')
best = min(results, key=lambda x: x[3])
print(f'\nlowest of {len(results)} grille variants: {best[3]:.2%} ({best[0]}, {best[1]}, anchor {best[2] + 1}); '
      f'P(random grille <= it) {np.mean(null <= best[3]):.3f}')
s = results[0][5]
print('IoC of grille stream (image-24 orientation, top-to-bottom, anchor 1) at periods 1-12: ' + ', '.join(f'{ioc_period(s, P):.3f}' for P in range(1, 13)))
