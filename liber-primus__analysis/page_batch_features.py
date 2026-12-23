"""What separates the colour-exported pages from the grayscale-exported ones (images 17-74)?
Per image: colour mode, coloured pixels (chroma > 24) and where they sit, ink fraction (gray < 128), ink outside rune boxes
(= graphics, rings, dots, page numbers), runes on the page, text lines, section(s). Then the groups side by side."""
import json, numpy as np
from PIL import Image
d = json.load(open('../liber-primus__explorer/data/lp.json'))
L = {int(str(p['img']).split('.')[0]): p for p in d['pages']}
gray = set(list(range(33, 39)) + [41, 42] + list(range(45, 49)) + list(range(58, 66)) + [67, 68, 69])
rows = []
for im in range(17, 75):
    a = np.asarray(Image.open(f'../liber-primus__images--full/{im:02d}.jpg').convert('RGB')).astype(int)
    g = a.mean(2); chroma = a.max(2) - a.min(2); col = chroma > 24
    ink = g < 128; mask = np.zeros(g.shape, bool); p = L.get(im); nr = 0; lines = 0; segs = []
    if p:
        for l in p['lines']:
            rs = [t for t in l['t'] if t[0] == 'r' and len(t) >= 6]; nr += len(rs); lines += bool(rs); segs.append(l['s'])
            for t in l['t']:
                if len(t) >= 6: mask[max(0, t[3] - 6):t[5] + 6, max(0, t[2] - 6):t[4] + 6] = True
    out = ink & ~mask
    ys, xs = np.where(col)
    where = f'y {ys.min()}-{ys.max()}, x {xs.min()}-{xs.max()}' if len(ys) else ''
    rows.append(dict(im=im, mode='gray' if im in gray else 'colour', col=int(col.sum()), where=where, ink=ink.mean(), outside=int(out.sum()),
                     runes=nr, lines=lines, segs=sorted(set(segs)), bg=float(np.median(g))))
print(f'{"img":>3s} {"mode":6s} {"seg":>7s} {"runes":>5s} {"lines":>5s} {"ink%":>5s} {"ink outside text px":>19s} {"coloured px":>11s}  colour location')
for r in rows:
    print(f'{r["im"]:3d} {r["mode"]:6s} {str(r["segs"]):>7s} {r["runes"]:5d} {r["lines"]:5d} {100 * r["ink"]:5.2f} {r["outside"]:19d} {r["col"]:11d}  {r["where"]}')
import collections
for m in ('colour', 'gray'):
    rr = [r for r in rows if r['mode'] == m]
    print(f'\n{m}: {len(rr)} pages; median runes {np.median([r["runes"] for r in rr]):.0f}; median ink outside text {np.median([r["outside"] for r in rr]):.0f} px; '
          f'pages with real colour (>5000 px) {sum(r["col"] > 5000 for r in rr)}; ~1k colour {sum(500 < r["col"] <= 5000 for r in rr)}; none {sum(r["col"] <= 500 for r in rr)}')
