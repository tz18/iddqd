"""Perfect-square GP sums of paragraphs across the whole book: solved paragraphs (plaintext and ciphertext) and unsolved
paragraphs (ciphertext). Expected count = sum over paragraphs of 1/(2*sqrt(sum)) (density of squares near the sum);
Poisson probability of at least the observed count. Paragraph = the transcription's paragraph within a section."""
import sys, os, collections, math
import numpy as np
from scipy.stats import poisson
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lp_common import R, VAL, d
V = np.array(VAL)
paras = collections.OrderedDict()
for r in R: paras.setdefault((r['seg'], r['para']), []).append(r)
rows = []
for (seg, para), rs in paras.items():
    solved = d['segments'][seg]['solved']
    ct = int(V[[r['c'] for r in rs]].sum()); pt = int(V[[r['p'] for r in rs]].sum()) if solved else None
    rows.append((seg, para, d['segments'][seg]['name'], rs[0]['page'], rs[-1]['page'], len(rs), solved, pt, ct))
def issq(n): return n is not None and math.isqrt(n) ** 2 == n
print(f'{"section":30s} {"para":>4s} {"pages":>7s} {"runes":>5s} {"pt sum":>8s} {"ct sum":>8s}')
for seg, para, name, a, b, n, solved, pt, ct in rows:
    tag = (' pt=%d^2' % math.isqrt(pt) if issq(pt) else '') + (' ct=%d^2' % math.isqrt(ct) if issq(ct) else '')
    print(f'{name[:30]:30s} {para:4d} {a:3d}-{b:<3d} {n:5d} {pt if pt is not None else "":>8} {ct:8d}{tag}')
def summary(label, sums):
    obs = sum(issq(s) for s in sums); exp = sum(1 / (2 * math.sqrt(s)) for s in sums)
    print(f'{label:42s} paragraphs {len(sums):3d}  squares {obs}  expected {exp:.2f}  P(>= obs) {poisson.sf(obs - 1, exp):.3f}')
print()
summary('solved, plaintext', [r[7] for r in rows if r[6]])
summary('solved, ciphertext', [r[8] for r in rows if r[6]])
summary('unsolved, ciphertext', [r[8] for r in rows if not r[6]])
summary('whole book as it appears (ciphertext)', [r[8] for r in rows])
summary('whole book, plaintext where known', [r[7] if r[6] else r[8] for r in rows])
