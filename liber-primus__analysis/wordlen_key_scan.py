"""Do the unsolved word breaks come from a key text? Model: the visible word lengths are those of a key text read in
order (possibly restarting). A key word matches an unsolved word if its rune length (LP spelling or letter by letter)
equals the unsolved word's length. The unsolved word-length sequence is cut into 96 probes of 30 consecutive words;
each probe is slid along each key text at every word offset; we record the best match count per probe. Chance level is
estimated by running the same scan with probes made of the unsolved lengths in shuffled order (20 shuffles).
A true source gives ~30/30 at some offset; random gives about 30% per word."""
import os, sys, re, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
from lp_common import UNS, R, d
src = open(os.path.join(HERE, 'sum_preserving.py')).read(); exec(src[src.index('L2I = {'):src.index('bl = re.findall')])
rng = np.random.default_rng(30)
c = collections.Counter(r['word'] for r in UNS); WL = np.array([c[k] for k in sorted(c)])
def lengths(t):
    ws = re.findall(r'[A-Za-z]+', t)
    a = np.array([len(spell(w.upper(), True)) for w in ws]); b = np.array([len(spell(w.upper(), False)) for w in ws])
    keep = a > 0; return a[keep], b[keep]
texts = {'Blake, all works': open(os.path.join(HERE, 'sources', 'blake', '_ALL.txt')).read(),
         'solved LP plaintext (translation)': open(os.path.join(ROOT, 'liber-primus__translation', 'liber-primus__translation.txt')).read()}
for f in sorted(os.listdir(os.path.join(HERE, 'sources', 'books'))): texts[f[:-4]] = open(os.path.join(HERE, 'sources', 'books', f)).read()
P = 30; starts = list(range(0, len(WL) - P + 1, P))
def scan(seq, A, B):
    best = []
    for s in starts:
        probe = seq[s:s + P]; n = len(A) - P + 1
        m = np.zeros(n, int)
        for j in range(P): m += (A[j:j + n] == probe[j]) | (B[j:j + n] == probe[j])
        best.append(m.max())
    return np.array(best)
for name, t in texts.items():
    A, B = lengths(t); real = scan(WL, A, B)
    nl = np.concatenate([scan(rng.permutation(WL), A, B) for _ in range(5)])
    print(f'{name:36s} {len(A):7d} words | best probe {real.max()}/30, mean of per-probe best {real.mean():.1f} | shuffled probes: max {nl.max()}, mean {nl.mean():.1f} | probes >= 20/30: {int((real >= 20).sum())}', flush=True)
