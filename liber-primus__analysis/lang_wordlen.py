"""Word lengths of the unsolved pages vs other languages, transliterated into runes.
Texts: Project Gutenberg (sources/lang/, header/footer cut, English lines dropped from bilingual books), Blake and the
solved LP for English. Transliteration: accents stripped, ß->SS, æ->AE, ø->O, þ/ð->TH, then letter by letter
(one rune per letter, Q->CW, K->C, V->U, Z->S) or LP spelling (TH, NG/ING, EA, EO, OE, AE, IA/IO as one rune).
Measures: share of 1..9 and 10+ rune words, mean, total variation distance (TV) to the unsolved distribution,
lag-1 correlation of consecutive word lengths inside clauses, clause-final vs other words (clauses end at . ! ? ; :)."""
import os, re, glob, unicodedata, numpy as np
from collections import defaultdict
from lp_common import UNS
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'sum_preserving.py')).read()
exec(src[src.index('L2I = {'):src.index('bl = re.findall')])
ENG = set('the and of to is in that with for which this from are be his have not by as was'.split())
NAMES = dict(la='Latin', de='German', fr='French', it='Italian', es='Spanish', cy='Welsh', fi='Finnish', sv='Swedish',
             is_='Icelandic', eo='Esperanto')

def clean(t):
    a = t.find('*** START'); b = t.find('*** END')
    t = t[t.find('\n', a) + 1 if a >= 0 else 0: b if b > 0 else None]
    keep = []
    for line in t.splitlines():
        w = re.findall(r'[a-z]+', line.lower())
        if w and sum(x in ENG for x in w) >= 2: continue
        keep.append(line)
    return '\n'.join(keep)

def translit(t):
    t = t.replace('ß', 'ss').replace('æ', 'ae').replace('Æ', 'AE').replace('ø', 'o').replace('Ø', 'O')
    t = t.replace('þ', 'th').replace('Þ', 'TH').replace('ð', 'th').replace('Ð', 'TH').replace('œ', 'oe')
    return ''.join(ch for ch in unicodedata.normalize('NFKD', t) if not unicodedata.combining(ch))

def clauses(t, dig):
    out = []
    for cl in re.split(r'[.!?;:]+', t):
        ws = [len(spell(w, dig)) for w in re.findall(r"[A-Za-z]+", cl)]
        ws = [x for x in ws if x]
        if ws: out.append(ws)
    return out

def measure(cls):
    L = np.array([x for c in cls for x in c])
    h = np.bincount(np.minimum(L, 10), minlength=11)[1:] / len(L)
    a = [(c[i], c[i + 1]) for c in cls for i in range(len(c) - 1)]
    a = np.array(a); lag = np.corrcoef(a[:, 0], a[:, 1])[0, 1]
    fin = np.mean([c[-1] for c in cls if len(c) > 2]); mid = np.mean([x for c in cls if len(c) > 2 for x in c[1:-1]])
    return h, L.mean(), lag, fin - mid, len(L)

# unsolved
cl = defaultdict(list); wl = defaultdict(int); order = []
for r in UNS:
    if r['word'] not in wl: order.append(r['word'])
    wl[r['word']] += 1
w2c = {r['word']: r['clause'] for r in UNS}
for w in order: cl[w2c[w]].append(wl[w])
U = measure(list(cl.values()))
print('shares of 1..9, 10+ rune words | mean | TV to unsolved | lag-1 in clause | clause-final minus mid | words')
def row(name, m):
    h, mean, lag, fd, n = m
    print(f'{name:34s} ' + ' '.join(f'{x:.3f}' for x in h) + f' | {mean:4.2f} | TV {0.5 * np.abs(h - U[0]).sum():.3f} | {lag:+.3f} | {fd:+.2f} | {n}')
row('UNSOLVED', U)
texts = {'English (Blake)': open('sources/blake/_ALL.txt').read()}
for f in sorted(glob.glob('sources/lang/*.txt')):
    code = os.path.basename(f).split('_')[0]
    lang = NAMES.get(code, NAMES.get(code + '_', code))
    texts.setdefault(lang, ''); texts[lang] += clean(open(f, encoding='utf-8', errors='replace').read()) + '\n'
res = []
for lang, t in texts.items():
    t = translit(t)
    for dig, tag in ((False, 'letters'), (True, 'LP spelling')):
        m = measure(clauses(t, dig)); res.append((0.5 * np.abs(m[0] - U[0]).sum(), f'{lang}, {tag}', m))
for tv, name, m in sorted(res, key=lambda x: x[0]): row(name, m)
