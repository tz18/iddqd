"""Crib dragging on the U15 delay line (outside report, replicated in replicate_u15_delay.py / u15_full_search_null.py).
Model: c_i = c_(i-1) + GP(p_i) + X_i,  X_i = X_(i-28) + 24 for u mod 80 in [8, 36)  =>  for those i
    w_i = d_i - d_(i-28) - 24 = GP(p_i) - GP(p_(i-28))  (mod 29).
Geometry: in every 80-rune frame the linked runes form ONE continuous 56-rune run (u mod 80 = 60..79, 0..35):
half A = its first 28 runes, half B = its last 28, and B[k] is tied to A[k]. 24 runs -> 24 two-time pads of 28 letters.
Drag: every vocabulary word (solved-LP words + frequent Blake words, >= 4 runes, LP spelling) at every offset inside A
or inside B of every run; the partner letters in the other half are implied up to GP-residue collisions (F/I/D share
residue 2, etc.; residues 4, 6, 26, 27, 28 belong to no rune -> placement impossible). Partner fragment is scored with
a 5-gram LM (Blake + solved LP; first letters with lower orders; collisions resolved greedily).
Null: the same drag with w + c, c = 1..28 (= every wrong shift). Statistic: number of placements whose partner scores
better than threshold T nats/letter, for crib length bands; plus the top hits.
Power: the whole thing on planted text (held-out Blake, 1903 runes) with the same run geometry."""
import re, sys, numpy as np
from lp_common import UNS, R, VAL
src = open('sum_preserving.py').read()
exec(src[src.index('L2I = {'):src.index('bl = re.findall')])
Q = 29; gp = np.array(VAL) % Q
NM = "F U TH O R C G W H N I J EO P X S T B E M L NG OE D A AE Y IA EA".split()
# ---------------- LM with every order kept
words_blake = re.findall(r'[A-Za-z]+', open('sources/blake/_ALL.txt').read())
blake = np.array([r for w in words_blake for r in spell(w, True)], np.int64)
held = blake[-60000:]; train = np.concatenate([blake[:-60000], np.array([r['p'] for r in R if r['p'] is not None])])
D = 0.75; LPn = [None]
cnt1 = np.bincount(train, minlength=Q).astype(float); P = cnt1 / cnt1.sum(); LPn.append(np.log(P))
for n in range(2, 6):
    c = np.bincount(sum(train[i:len(train) - n + 1 + i] * Q ** (n - 1 - i) for i in range(n)), minlength=Q ** n).astype(float).reshape(-1, Q)
    h = c.sum(1, keepdims=True); n1 = (c > 0).sum(1, keepdims=True)
    lower = np.tile(P.reshape(-1, Q), (Q, 1))
    with np.errstate(invalid='ignore', divide='ignore'):
        P = np.where(h > 0, np.maximum(c - D, 0) / h + D * n1 / h * lower, lower).ravel()
    LPn.append(np.log(P))
# ---------------- vocabulary
from collections import Counter
lpw = Counter(); cur = []; last = None
for r in R:
    if r['p'] is None: continue
    key = (r['page'], r['word'])
    if key != last and cur: lpw[tuple(cur)] += 1; cur = []
    cur.append(r['p']); last = key
if cur: lpw[tuple(cur)] += 1
bw = Counter(tuple(spell(w.upper(), True)) for w in words_blake)
vocab = {w for w, n in lpw.items() if len(w) >= 4 and n >= 2} | {w for w, n in bw.most_common(4000) if len(w) >= 4 and None not in w}
vocab = sorted(vocab, key=lambda w: (len(w), w)); print(f'vocabulary: {len(vocab)} words (4..{max(map(len, vocab))} runes)', flush=True)
# ---------------- runs
CAND = np.full((Q, 3), -1)
for r in range(Q):
    l = np.where(gp == r)[0]; CAND[r, :len(l)] = l
def runs_from_w(wfun, n):
    """list of (A positions, w array of 28 with -1 where unusable)"""
    out = []
    for F in range(0, n + 80, 80):
        B = np.arange(F + 8, F + 36); A = B - 28
        ok = (A >= 1) & (B < n)
        if ok.sum() < 8: continue
        w = np.full(28, -1); w[ok] = wfun(B[ok]); out.append((F, w))
    return out
def drag(runs, c):
    """all placements for shift offset c; returns arrays (score per letter, word id, run, side, offset, partner letters)"""
    W = np.stack([r[1] for r in runs]); valid = W >= 0; W = (W + c) % Q
    res = []
    for wid, word in enumerate(vocab):
        L = len(word); g = gp[list(word)]
        for side in (0, 1):                        # 0: crib in A, partner in B;  1: crib in B, partner in A
            for k in range(28 - L + 1):
                ww = W[:, k:k + L]; vv = valid[:, k:k + L].all(1)
                pr = (g[None, :] + ww) % Q if side == 0 else (g[None, :] - ww) % Q     # partner residues (runs x L)
                cand = CAND[pr]                                                          # runs x L x 3
                ok = vv & (cand[:, :, 0] >= 0).all(1)
                if not ok.any(): continue
                idx = np.where(ok)[0]; cd = cand[idx]; ctx = np.zeros(len(idx), np.int64); s = np.zeros(len(idx)); let = []
                for t in range(L):
                    n = min(t, 4) + 1; cm = ctx % Q ** (n - 1)
                    lp = np.where(cd[:, t] >= 0, LPn[n][cm[:, None] * Q + np.maximum(cd[:, t], 0)], -np.inf)
                    j = lp.argmax(1); x = cd[np.arange(len(idx)), t, j]; s += lp.max(1); ctx = ctx * Q + x; let.append(x)
                res.append((s / L, np.full(len(idx), wid), idx, np.full(len(idx), side), np.full(len(idx), k), np.stack(let, 1)))
    return res
def summarise(res, T):
    sc = np.concatenate([r[0] for r in res]); L = np.array([len(vocab[i]) for r in res for i in r[1]])
    return {b: int(np.sum((sc > T) & (L >= lo) & (L <= hi))) for b, (lo, hi) in {'4-5': (4, 5), '6-7': (6, 7), '8+': (8, 99)}.items()}
def experiment(label, wfun, n, T=-2.3, show=25):
    runs = runs_from_w(wfun, n)
    counts = [summarise(drag(runs, c), T) for c in range(Q)]
    print(f'\n== {label}: {len(runs)} runs, {sum((r[1] >= 0).sum() for r in runs)} linked pairs; placements with partner > {T} nats/letter', flush=True)
    for b in counts[0]:
        null = np.array([cn[b] for cn in counts[1:]])
        print(f'   crib length {b}: real {counts[0][b]}, wrong shifts mean {null.mean():.1f} sd {null.std():.1f} max {null.max()}  '
              f'-> z {(counts[0][b] - null.mean()) / max(null.std(), 1e-9):+.1f}, rank {1 + np.sum(null >= counts[0][b])} of 29', flush=True)
    res = drag(runs, 0)
    sc = np.concatenate([r[0] for r in res]); o = np.argsort(-sc)
    rows = [(r, i) for r in res for i in range(len(r[0]))]
    Ls = np.array([len(vocab[r[1][i]]) for r, i in rows])
    print(f'   top hits with crib >= 6 runes (crib | run frame, half, offset | partner):')
    shown = 0
    for j in o:
        if Ls[j] < 6: continue
        r, i = rows[j]; F = runs[r[2][i]][0]
        print(f'     {sc[j]:+.2f}  {"-".join(NM[x] for x in vocab[r[1][i]]):24s} | frame {F:5d} {"AB"[r[3][i]]}{r[4][i]:2d} | {"-".join(NM[x] for x in r[5][i])}')
        shown += 1
        if shown >= show: break
# ---------------- planted power check, then real
rng = np.random.default_rng(15)
for t in range(2):
    st = rng.integers(0, len(held) - 2000); p = held[st:st + 1903]
    experiment(f'PLANTED Blake text #{t + 1}', lambda B, p=p: (gp[p[B]] - gp[p[B - 28]]) % Q, len(p), show=8)
start = next(i for i, r in enumerate(UNS) if r['page'] == 30)
sec = np.array([r['c'] for r in UNS[start:start + 1903]])
d = np.full(len(sec), -1); d[1:] = (sec[1:] - sec[:-1]) % Q
experiment('REAL U15', lambda B: (d[B] - d[B - 28] - 24) % Q, len(sec), show=40)
