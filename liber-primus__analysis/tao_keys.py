"""The Tao Te Ching as a key for the unsolved pages (Legge's Tao Teh King and Giles's Sayings of Lao Tzu, from Wikisource,
in sources/books/), in LP spelling and letter by letter: (1) the full model (history_hypotheses.evaluate: rare-rune shift,
mod-28 or multiplicative inner layer, ciphertext autokey; best of 160 settings, IoC and structure), (2) the key-bucket
test (any per-position table) on the raw and autokey-removed streams, key from the text's start, (3) chapter 1 alone and
chapter 42 alone as the key start. Controls: random keys of the same length."""
import os, sys, re
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.argv = ['x']
src = open(os.path.join(HERE, 'sum_preserving.py')).read(); exec(src[src.index('L2I = {'):src.index('bl = re.findall')])
exec(open(os.path.join(HERE, 'history_hypotheses.py')).read().split("# ---------------- key sources ----------------")[0])
from lp_common import UNS
C = np.array([r['c'] for r in UNS]); SEG = np.array([r['seg'] for r in UNS]); rng = np.random.default_rng(81)
def bucket(c, k):
    tot = w = 0
    for v in range(29):
        x = c[k == v]
        if len(x) < 30: continue
        cnt = np.bincount(x, minlength=29); n = len(x); tot += (cnt * (cnt - 1)).sum() / (n * (n - 1)) * 29 * n; w += n
    return tot / w
Dd = (C[1:] - C[:-1]) % 29
texts = {}
for f in ('tao_legge', 'tao_sayings_giles'):
    t = open(os.path.join(HERE, 'sources', 'books', f + '.txt')).read()
    for dig in (True, False):
        texts[f'{f} ({"LP" if dig else "letters"})'] = np.array([v for w in re.findall(r'[A-Za-z]+', t) for v in spell(w.upper(), dig)], int)
t = open(os.path.join(HERE, 'sources', 'books', 'tao_legge.txt')).read()
for ch, pat in (('chapter 1', r'The Tâo that can be trodden'), ('chapter 42', r'The Tâo produced One')):
    m = re.search(pat, t)
    if m:
        texts[f'Legge from {ch} (LP)'] = np.array([v for w in re.findall(r'[A-Za-z]+', t[m.start():]) for v in spell(w.upper(), True)], int)
print(f'{"key":38s} {"runes":>7s} | full model IoC / struct | bucket raw / autokey-removed')
for name, K in texts.items():
    KK = np.resize(K, 20000); bi, bs = evaluate(KK)
    br, bd = bucket(C, KK[:len(C)]), bucket(Dd, KK[:len(Dd)])
    print(f'{name:38s} {len(K):7d} | {bi:.4f} / {bs:5.2f} | {br:.4f} / {bd:.4f}', flush=True)
ctl = []
for _ in range(5):
    R0 = rng.integers(0, 29, 20000); bi, bs = evaluate(R0); ctl.append((bi, bs, bucket(C, R0[:len(C)]), bucket(Dd, R0[:len(Dd)])))
ctl = np.array(ctl)
print(f'{"random keys (5)":38s} {"":7s} | {ctl[:, 0].mean():.4f} / {ctl[:, 1].mean():5.2f} (max {ctl[:, 0].max():.4f} / {ctl[:, 1].max():.2f}) | {ctl[:, 2].mean():.4f} / {ctl[:, 3].mean():.4f}')
print('English: full-model IoC ~1.7; bucket test with a true key ~1.7-2.3 (calibrated on solved sections)')
