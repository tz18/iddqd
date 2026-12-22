"""Word GP sums as intensities of 2D Gaussians placed at each word's position on the page image (user idea).
Unsolved pages (segments 7-15). Word position = centre of its rune boxes (pixels, lp.json); intensity = GP sum;
sigma = half the median line height. Summed field rendered per page (results/gp_gaussian_maps.png) and as a composite
over all pages in page-normalised coordinates (results/gp_gaussian_composite.png).
Null: the same words (positions AND rune lengths kept) refilled with random runes from the unsolved stream (300x).
A first version shuffled sums among positions; that breaks the link between word length, spacing and sum, and gave
huge spurious z (Moran z +10.6, composite z +37) - layout, not content.
Tests:
  (1) Moran's I of word sums with Gaussian-kernel neighbour weights (do big sums sit near big sums?) - per page, combined;
  (2) sum-weighted centroid offset from the unweighted centroid (is intensity pulled to one side/region of pages?);
  (3) composite map: variance of the normalised composite (a shared shape across pages raises it).
Variants of sigma: 0.5x and 2x line height for (1)."""
import json, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d = json.load(open('../liber-primus__explorer/data/lp.json'))
GP = "ᚠᚢᚦᚩᚱᚳᚷᚹᚻᚾᛁᛄᛇᛈᛉᛋᛏᛒᛖᛗᛚᛝᛟᛞᚪᚫᚣᛡᛠ"
PR = dict(zip(GP, [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109]))
pages = []
for p in d['pages']:
    words, cur, hs = [], None, []
    for l in p['lines']:
        if not 7 <= l['s'] <= 15: cur = None; continue
        for t in l['t']:
            if t[0] != 'r' or len(t) < 6: cur = None; continue
            if cur is None: cur = []; words.append(cur)
            cur.append(t); hs.append(t[5] - t[3])
        cur = None                                      # words do not continue across lines here (position-wise)
    if len(words) >= 10:
        W = np.array([[np.mean([(t[2] + t[4]) / 2 for t in w]), np.mean([(t[3] + t[5]) / 2 for t in w]), sum(PR[t[1]] for t in w), len(w)] for w in words])
        pages.append(dict(page=p['page'], w=p['w'], h=p['h'], W=W, lh=np.median(hs)))
print(f'{len(pages)} unsolved pages, {sum(len(p["W"]) for p in pages)} word fragments (words split at line ends counted per line)')
rng = np.random.default_rng(7)
ALLV = np.array([PR[t[1]] for p in d['pages'] for l in p['lines'] if 7 <= l['s'] <= 15 for t in l['t'] if t[0] == 'r' and len(t) >= 6])
def refill(p):            # NULL: same words, same lengths and positions, runes drawn at random from the unsolved stream
    Ln = p['W'][:, 3].astype(int); return np.array([ALLV[rng.integers(0, len(ALLV), k)].sum() for k in Ln], float)
def moran(xy, s, sig):
    D2 = ((xy[:, None, :] - xy[None, :, :]) ** 2).sum(-1); Wt = np.exp(-D2 / (2 * sig ** 2)); np.fill_diagonal(Wt, 0)
    z = s - s.mean(); return len(s) / Wt.sum() * (z @ Wt @ z) / (z @ z), Wt
for f in (0.5, 1.0, 2.0):
    real, null = [], []
    for p in pages:
        sig = f * p['lh'] / 2 * 2; xy = p['W'][:, :2]; s = p['W'][:, 2]
        I, Wt = moran(xy, s, sig); real.append(I)
        z = s - s.mean(); den = z @ z; k = len(s) / Wt.sum()
        null.append([k * ((r - r.mean()) @ Wt @ (r - r.mean())) / ((r - r.mean()) @ (r - r.mean())) for r in (refill(p) for _ in range(300))])
    real = np.array(real); null = np.array(null); comb_r = real.mean(); comb_n = null.mean(0)
    print(f"Moran's I (sigma = {f:.1f} x line height): mean over pages {comb_r:+.4f}; random-rune null {comb_n.mean():+.4f} sd {comb_n.std():.4f} "
          f"-> z {(comb_r - comb_n.mean()) / comb_n.std():+.1f}, P(>=) {np.mean(comb_n >= comb_r):.3f}; pages with P<.05: {int(np.sum((null >= real[:, None]).mean(1) < .05))} of {len(pages)}")
# centroid offset
def offsets(perm):
    o = []
    for p in pages:
        s = refill(p) if perm else p['W'][:, 2]; xy = p['W'][:, :2]
        o.append(((s[:, None] * xy).sum(0) / s.sum() - xy.mean(0)) / np.array([p['w'], p['h']]))
    return np.array(o)
ro = offsets(False); no = np.array([offsets(True).mean(0) for _ in range(300)])
print(f'sum-weighted centroid offset, mean over pages (fraction of page w, h): ({ro.mean(0)[0]:+.4f}, {ro.mean(0)[1]:+.4f}); '
      f'null mean ({no[:, 0].mean():+.4f}, {no[:, 1].mean():+.4f}) sd ({no[:, 0].std():.4f}, {no[:, 1].std():.4f}) -> z ({(ro.mean(0)[0] - no[:, 0].mean()) / no[:, 0].std():+.1f}, {(ro.mean(0)[1] - no[:, 1].mean()) / no[:, 1].std():+.1f})')
# fields
G = 120
def field(p, s, sig_f=1.0):
    gx, gy = np.meshgrid(np.linspace(0, p['w'], G), np.linspace(0, p['h'], int(G * p['h'] / p['w'])))
    sig = sig_f * p['lh']; xy = p['W'][:, :2]
    return sum(si * np.exp(-((gx - x) ** 2 + (gy - y) ** 2) / (2 * sig ** 2)) for (x, y), si in zip(xy, s))
def composite(perm):
    acc = None
    for p in pages:
        s = refill(p) if perm else p['W'][:, 2]
        F = field(p, s) - field(p, np.full(len(s), s.mean()))      # intensity relative to a flat-sum page (removes layout density)
        F = np.array([np.interp(np.linspace(0, F.shape[1] - 1, G), np.arange(F.shape[1]), r) for r in F])
        F = np.array([np.interp(np.linspace(0, F.shape[0] - 1, G), np.arange(F.shape[0]), c) for c in F.T]).T
        acc = F if acc is None else acc + F
    return acc / len(pages)
C = composite(False); NV = np.array([composite(True).var() for _ in range(100)])
print(f'composite (sum field minus flat-sum field, averaged over pages): variance {C.var():.1f}; random-rune null mean {NV.mean():.1f} sd {NV.std():.1f} '
      f'-> z {(C.var() - NV.mean()) / NV.std():+.1f}, P(>=) {np.mean(NV >= C.var()):.2f}')
# render
n = len(pages); cols = 9; rows = int(np.ceil(n / cols))
fig, ax = plt.subplots(rows, cols, figsize=(cols * 2.2, rows * 3.0))
for a in ax.ravel(): a.axis('off')
for a, p in zip(ax.ravel(), pages):
    a.imshow(field(p, p['W'][:, 2]), cmap='magma', origin='upper'); a.set_title(f"p{p['page']}", fontsize=8)
fig.suptitle('Word GP sums as Gaussian intensities on each unsolved page (sigma = line height)'); fig.tight_layout()
fig.savefig('results/gp_gaussian_maps.png', dpi=110)
fig, ax = plt.subplots(1, 2, figsize=(9, 5))
ax[0].imshow(C, cmap='RdBu_r', origin='upper'); ax[0].set_title('composite: sums minus flat (real)'); ax[0].axis('off')
ax[1].imshow(composite(True), cmap='RdBu_r', origin='upper'); ax[1].set_title('same, random runes in the real words (one draw)'); ax[1].axis('off')
fig.tight_layout(); fig.savefig('results/gp_gaussian_composite.png', dpi=110)
print('images: results/gp_gaussian_maps.png, results/gp_gaussian_composite.png')
