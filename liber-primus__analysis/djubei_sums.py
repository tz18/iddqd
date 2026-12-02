"""GP sums in and around the two DJU BEI copies (p42 section 13, p70 section 15): words, clause, line, page, paragraph,
section, with factorizations; plus perfect-square sums across all unsolved paragraphs, pages, lines and clauses with the
expected count (density of squares near each sum, 1/(2 sqrt n)), and paragraph extents and rune counts."""
import sys, os, collections, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lp_common import UNS, VAL, LAT, GP, PR
P = set(PR); V = np.array(VAL)
def fac(n):
    f, dd, m = [], 2, n
    while dd * dd <= m:
        while m % dd == 0: f.append(dd); m //= dd
        dd += 1
    if m > 1: f.append(m)
    return '*'.join(map(str, f))
s = ''.join(GP[r['c']] for r in UNS)
for i in [k for k in range(len(s) - 5) if s.startswith('ᛞᛄᚢᛒᛖᛁ', k)]:
    r = UNS[i]; print(f'\n== page {r["page"]}, section {r["seg"]}, paragraph {r["para"]}')
    for lab, rs in (('DJU BEI', UNS[i:i + 6]), ('clause', [x for x in UNS if x['clause'] == r['clause']]),
                    ('line', [x for x in UNS if x['page'] == r['page'] and x['line'] == r['line']]),
                    ('page', [x for x in UNS if x['page'] == r['page']]), ('paragraph', [x for x in UNS if (x['seg'], x['para']) == (r['seg'], r['para'])]),
                    ('section', [x for x in UNS if x['seg'] == r['seg']])):
        t = int(sum(VAL[x['c']] for x in rs)); print(f'   {lab:10s} runes {len(rs):5d} sum {t:7d} = {fac(t)}{"  PRIME" if t in P else ""}{"  SQUARE " + str(math.isqrt(t)) + "^2" if math.isqrt(t) ** 2 == t else ""}')
def units(key):
    g = collections.OrderedDict()
    for r in UNS: g.setdefault(key(r), []).append(r['c'])
    return [np.array(v) for v in g.values()]
print()
for lab, key in (('paragraph', lambda r: (r['seg'], r['para'])), ('page', lambda r: r['page']), ('line', lambda r: (r['page'], r['line'])), ('clause', lambda r: r['clause'])):
    sums = [int(V[u].sum()) for u in units(key)]
    print(f'{lab:9s}: {len(sums)} units, square sums {[(x, math.isqrt(x)) for x in sums if math.isqrt(x) ** 2 == x]} (expected {sum(1 / (2 * math.sqrt(x)) for x in sums):.2f})')
paras = collections.OrderedDict()
for r in UNS: paras.setdefault((r['seg'], r['para']), []).append(r)
print('\nparagraphs (section, paragraph, pages, runes, sum):')
for k, v in paras.items(): print('  ', k, f"{v[0]['page']}-{v[-1]['page']}", len(v), int(sum(VAL[x['c']] for x in v)))
