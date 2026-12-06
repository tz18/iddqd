"""Clause-end anomaly in depth: mean word length (runes) by position from the clause start and end, share of short
(<= 2 rune) words at the clause end, per section, and z against shuffling words within each clause (2000 shuffles).
Compared with English (Blake, letter by letter and LP spelling) and the solved LP (plaintext words in LP spelling)."""
import re, os, numpy as np
from collections import defaultdict
from lp_common import UNS, R
src = open('sum_preserving.py').read(); HERE = '.'
exec(src[src.index('L2I = {'):src.index('bl = re.findall')])
rng = np.random.default_rng(5)

def clauses_from(rows, key='c'):
    wl, order, w2c, w2s = defaultdict(int), [], {}, {}
    for r in rows:
        if r['word'] not in wl: order.append(r['word'])
        wl[r['word']] += 1; w2c[r['word']] = r['clause']; w2s[r['word']] = r['seg']
    cl = defaultdict(list); seg = {}
    for w in order: cl[w2c[w]].append(wl[w]); seg[w2c[w]] = w2s[w]
    return [cl[k] for k in cl], [seg[k] for k in cl]

def blake(dig):
    t = open('sources/blake/_ALL.txt').read(); out = []
    for c in re.split(r'[.!?;:]+', t):
        ws = [len(x) for x in (spell(w, dig) for w in re.findall(r'[A-Za-z]+', c)) if x]
        if ws: out.append(ws)
    return out

POS = [('1st', 0), ('2nd', 1), ('3rd', 2), ('3rd-last', -3), ('2nd-last', -2), ('last', -1)]
def profile(cls, nsh=0, minlen=4):
    cls = [c for c in cls if len(c) >= minlen]
    def stat(cs):
        out = [np.mean([c[i] for c in cs]) for _, i in POS]
        out.append(np.mean([c[-1] <= 2 for c in cs])); return np.array(out)
    real = stat(cls)
    mean = np.mean([x for c in cls for x in c]); short = np.mean([x <= 2 for c in cls for x in c])
    if not nsh: return real, mean, short, None, len(cls)
    sh = np.array([stat([list(rng.permutation(c)) for c in cls]) for _ in range(nsh)])
    return real, mean, short, (real - sh.mean(0)) / sh.std(0), len(cls)

hdr = '  '.join(f'{n:>8s}' for n, _ in POS) + '   last<=2   | all words: mean, share<=2'
print(f'clauses with >= 4 words; mean word length (runes) by position\n{"":34s}{hdr}')
def show(name, res):
    real, mean, short, z, n = res
    print(f'{name:34s}' + '  '.join(f'{x:8.2f}' for x in real[:-1]) + f'   {real[-1]*100:6.1f}%   | {mean:.2f}, {short*100:.1f}%  ({n} clauses)')
    if z is not None: print(f'{"   z vs within-clause shuffle":34s}' + '  '.join(f'{x:+8.1f}' for x in z))
U, segs = clauses_from(UNS)
show('UNSOLVED', profile(U, 2000))
S, _ = clauses_from([r for r in R if r['p'] is not None])
show('solved LP (runes as written)', profile(S, 2000))
for dig, tag in ((False, 'letters'), (True, 'LP spelling')):
    B = blake(dig); idx = rng.choice(len(B), 600, replace=False)
    show(f'Blake {tag}, all', profile(B))
    show(f'Blake {tag}, 600 clauses', profile([B[i] for i in idx], 300))
print('\nunsolved by section (clauses >= 4 words): last-word mean minus clause mean, and last-word share <= 2 runes')
for s in sorted(set(segs)):
    cs = [c for c, g in zip(U, segs) if g == s and len(c) >= 4]
    if cs:
        print(f'  segment {s:2d}: {len(cs):3d} clauses | last {np.mean([c[-1] for c in cs]):.2f} vs all {np.mean([x for c in cs for x in c]):.2f}'
              f' | last <= 2: {np.mean([c[-1] <= 2 for c in cs])*100:.0f}%')

from collections import Counter
GPc = 'ᚠᚢᚦᚩᚱᚳᚷᚹᚻᚾᛁᛄᛇᛈᛉᛋᛏᛒᛖᛗᛚᛝᛟᛞᚪᚫᚣᛡᛠ'
words = defaultdict(str); wcl = {}; order = []
for r in UNS:
    if r['word'] not in words: order.append(r['word'])
    words[r['word']] += GPc[r['c']]; wcl[r['word']] = r['clause']
last = {}
for w in order: last[wcl[w]] = w
fin = Counter(words[w] for w in last.values() if len(words[w]) <= 2)
allshort = Counter(words[w] for w in order if len(words[w]) <= 2)
print('\nunsolved clause-final words of 1-2 runes (count at clause end / count anywhere):')
print('  ' + ', '.join(f'{k} {v}/{allshort[k]}' for k, v in fin.most_common()))
print(f'  distinct 1-2 rune word forms anywhere: {len(allshort)}; most frequent: ' + ', '.join(f'{k} {v}' for k, v in allshort.most_common(8)))
