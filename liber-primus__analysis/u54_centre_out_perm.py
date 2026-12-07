"""Reading test for the U54 mirror (outside report: X_(c+k) = X_(c-k) + 12, centres u = 11 mod 50; confirmed here,
z +5.3, best of 29 shifts x 50 phases). Under c_i = c_(i-1) + GP(p_i) + X_i the pairs give
  v_k = d_(c+k) - d_(c-k) - 12 = GP(p_(c+k)) - GP(p_(c-k))  (mod 29).
A reading is an order for the record's letters. For each record and reading, a beam search finds the letters that
maximise  English 5-gram log-probability + sum_k log( f*[GP difference = v_k] + (1-f)/29 ),  f = 0.9.
Readings: A1 centre-out interleaved c, c-1, c+1, c-2, c+2, ...;  A2 c, c+1, c-1, ...;
two texts (source side / target side): B both outward, C written order (source forward, target forward),
D both inward, E source outward + target inward.
Decision (fixed null): real score vs the same search on the SAME v values shuffled within the record (keeps their
distribution, breaks only their order). Power: planted English v (held-out Blake, same reading, 10% of pairs corrupted)
vs shuffles of itself. The original uniform-v control was invalid (real v is English-difference distributed because the
mirror is real, so it beats uniform v under any reading); see results/u54_centre_out_uniformnull.txt. BEAM 1000.
LM: interpolated absolute-discount 5-gram on Blake in LP spelling (held-out tail excluded) + solved LP plaintext."""
import re, numpy as np
from lp_common import UNS, R, VAL
src = open('sum_preserving.py').read(); HERE = '.'
exec(src[src.index('L2I = {'):src.index('bl = re.findall')])
rng = np.random.default_rng(54)
Q = 29; gp = np.array(VAL) % Q
# ---------------- language model
blake = np.array([r for w in re.findall(r'[A-Za-z]+', open('sources/blake/_ALL.txt').read()) for r in spell(w, True)], np.int64)
held = blake[-60000:]; train = np.concatenate([blake[:-60000], np.array([r['p'] for r in R if r['p'] is not None])])
N = 5; D = 0.75
cnt = [None] + [np.bincount(sum(train[i:len(train) - n + 1 + i] * Q ** (n - 1 - i) for i in range(n)), minlength=Q ** n).astype(np.float64) for n in range(1, N + 1)]
P = cnt[1] / cnt[1].sum()
for n in range(2, N + 1):
    c = cnt[n].reshape(-1, Q); h = c.sum(1, keepdims=True); n1 = (c > 0).sum(1, keepdims=True)
    lower = np.tile(P.reshape(-1, Q), (Q, 1)) if n > 2 else np.tile(P, (Q, 1))
    with np.errstate(invalid='ignore', divide='ignore'):
        Pn = np.where(h > 0, np.maximum(c - D, 0) / h + D * n1 / h * lower, lower)
    P = Pn.ravel()
LOGP = np.log(P).astype(np.float32)     # index: ctx(4 letters)*29 + x
CTX = Q ** 4
def lm_text(x):                           # log-prob of a letter sequence (first 4 letters scored with shorter context via padding)
    ctx, s = 0, 0.0
    for t in x: s += LOGP[ctx * Q + t]; ctx = (ctx * Q + t) % CTX
    return s
print(f'LM: {len(train)} training runes; held-out Blake {lm_text(held[:5000]) / 5000 / np.log(2):.2f} bits/rune (uniform {np.log2(29):.2f})', flush=True)
f = 0.9; OBS = np.log(np.array([(1 - f) / Q, f + (1 - f) / Q]))
# ---------------- data
s0 = next(i for i, r in enumerate(UNS) if r['page'] == 69); sec = np.array([r['c'] for r in UNS[s0:]])
d = np.full(len(sec), -1); d[1:] = (sec[1:] - sec[:-1]) % Q
records = []
for c in range(11, len(sec), 50):
    K = min(25, c - 1, len(sec) - 1 - c)
    records.append((c, np.array([(d[c + k] - d[c - k] - 12) % Q for k in range(1, K + 1)])))
print('records (centre u, pairs):', [(c, len(v)) for c, v in records], flush=True)
BEAM = 1000
def prune(keys, sc, ctxs):
    o = np.argsort(-sc); keys, sc = keys[o], sc[o]
    _, first = np.unique(keys, return_index=True); first = np.sort(first)[:BEAM]
    return o[first]     # indices into the caller's (unsorted) arrays; returning `first` was a bug
def beam_interleaved(v, order):      # order 'A1': src then tgt within a pair; 'A2': tgt then src
    ctx = np.arange(Q, dtype=np.int64); sc = LOGP[ctx].astype(np.float64); hist = [ctx.copy()]; back = []
    letters = ctx.copy()
    for k in range(len(v)):
        for half in (0, 1):
            nc = (ctx[:, None] * Q + np.arange(Q)[None, :]) % CTX
            s = sc[:, None] + LOGP[(ctx[:, None] * Q + np.arange(Q)[None, :])]
            if half == 1:      # second letter of the pair: observation term against the first
                first = ctx % Q
                if order == 'A1': diff = (gp[np.arange(Q)][None, :] - gp[first][:, None]) % Q
                else:             diff = (gp[first][:, None] - gp[np.arange(Q)][None, :]) % Q
                s = s + OBS[(diff == v[k]).astype(int)]
            s = s.ravel(); keys = nc.ravel(); par = np.repeat(np.arange(len(ctx)), Q); let = np.tile(np.arange(Q), len(ctx))
            keep = prune(keys, s, None)
            ctx, sc = keys[keep], s[keep]; back.append((par[keep], let[keep]))
    i = int(np.argmax(sc)); out = []
    for par, let in reversed(back): out.append(let[i]); i = par[i]
    return sc.max(), [hist[0][i]] + out[::-1]
def beam_two(v, rev_src, rev_tgt):
    K = len(v); idx = np.arange(K)
    vs = v[::-1] if rev_src else v       # step t uses pair k = order; both texts walk the same pair order
    # pair order for the walk: source text order defines k sequence; target must use same pairs, so we require both
    # sides to walk pairs in the same direction (B: both outward, D: both inward) or opposite (C, E).
    if rev_src == rev_tgt:
        kseq = idx[::-1] if rev_src else idx
        ctx = np.zeros(1, np.int64); sc = np.zeros(1); back = []
        for k in kseq:
            a = np.arange(Q); b = np.arange(Q)
            na = (ctx[:, None, None] // CTX) ; ca = ctx // CTX; cb = ctx % CTX
            s = (sc[:, None, None] + LOGP[ca[:, None, None] * Q + a[None, :, None]] + LOGP[cb[:, None, None] * Q + b[None, None, :]]
                 + OBS[(((gp[b][None, :] - gp[a][:, None]) % Q) == v[k]).astype(int)][None, :, :])
            nca = (ca[:, None, None] * Q + a[None, :, None]) % CTX; ncb = (cb[:, None, None] * Q + b[None, None, :]) % CTX
            keys = (nca * CTX + ncb).ravel(); s = s.ravel()
            keep = prune(keys, s, None); ctx, sc = keys[keep], s[keep]
        return sc.max(), None
    else:   # opposite directions: score each side's LM on its own direction -> do it as the two-text DP on pairs walked
        # in source direction, with the target LM applied backwards: equivalent to target read in reverse order of the walk
        kseq = idx[::-1] if rev_src else idx
        # target LM in reverse walk order cannot be scored incrementally; approximate by rescoring: beam on source LM +
        # observation with target letters chosen to maximise unigram, then exact rescoring of the target text
        ctx = np.zeros(1, np.int64); sc = np.zeros(1); back = []
        uni = np.log(cnt[1] / cnt[1].sum())
        for k in kseq:
            a = np.arange(Q); b = np.arange(Q)
            s = sc[:, None, None] + LOGP[(ctx[:, None, None]) * Q + a[None, :, None]] + uni[b][None, None, :] \
                + OBS[(((gp[b][None, :] - gp[a][:, None]) % Q) == v[k]).astype(int)][None, :, :]
            s2 = s.max(2); bb = s.argmax(2)
            keys = ((ctx[:, None] * Q + a[None, :]) % CTX).ravel(); s2 = s2.ravel()
            par = np.repeat(np.arange(len(ctx)), Q); keep = prune(keys, s2, None)
            back.append((par[keep], np.tile(a, len(ctx))[keep], bb.ravel()[keep])); ctx, sc = keys[keep], s2[keep]
        i = int(np.argmax(sc)); A, B = [], []
        for par, a, b in reversed(back): A.append(a[i]); B.append(b[i]); i = par[i]
        A, B = A[::-1], B[::-1]
        return lm_text(A) + lm_text(B[::-1]) + sum(OBS[int(((gp[bb_] - gp[aa]) % Q) == v[k])] for aa, bb_, k in zip(A, B, kseq)), None
READ = {'A1 centre-out (c, c-1, c+1, ...)': lambda v: beam_interleaved(v, 'A1')[0],
        'A2 centre-out (c, c+1, c-1, ...)': lambda v: beam_interleaved(v, 'A2')[0],
        'B two texts, both outward': lambda v: beam_two(v, False, False)[0],
        'D two texts, both inward': lambda v: beam_two(v, True, True)[0],
        'C two texts, written order': lambda v: beam_two(v, True, False)[0],
        'E source outward, target inward': lambda v: beam_two(v, False, True)[0]}
def plant(K, name):
    st = rng.integers(0, len(held) - 200); x = held[st:st + 2 * K + 1]
    if name.startswith('A1'): cen, srcs, tgts = x[0], x[1::2][:K], x[2::2][:K]
    elif name.startswith('A2'): cen, tgts, srcs = x[0], x[1::2][:K], x[2::2][:K]
    elif name.startswith('B'): srcs, tgts = x[:K], x[K:2 * K]
    elif name.startswith('D'): srcs, tgts = x[:K][::-1], x[K:2 * K][::-1]
    elif name.startswith('C'): srcs, tgts = x[:K][::-1], x[K:2 * K]
    else: srcs, tgts = x[:K], x[K:2 * K][::-1]
    v = (gp[tgts] - gp[srcs]) % Q
    bad = rng.random(K) < (1 - f); v[bad] = rng.integers(0, Q, bad.sum()); return v
import sys
name = [k for k in READ if k.startswith(sys.argv[1])][0]; fn = READ[name]
rng = np.random.default_rng(int.from_bytes(sys.argv[1].encode(), 'little'))
NC, NP, NPC = 20, 4, 10
def z_vs_perm(v, n):
    real = fn(v); ctrl = np.array([fn(rng.permutation(v)) for _ in range(n)])
    return (real - ctrl.mean()) / ctrl.std(), np.mean(ctrl >= real)
zs, zps, line = [], [], []
for c, v in records:
    if len(v) < 20: continue
    z, frac = z_vs_perm(v, NC); zs.append(z)
    zp = [z_vs_perm(plant(len(v), name), NPC)[0] for _ in range(NP)]; zps += zp
    line.append(f'u{c}: z {z:+.1f} (shuffles >= real {frac:.0%}; planted median {np.median(zp):+.1f})')
print(f'{name:36s} ' + ' | '.join(line) + f' || combined z {np.sum(zs) / np.sqrt(len(zs)):+.1f}; planted median z {np.median(zps):+.1f}, {np.mean(np.array(zps) > 2):.0%} >2', flush=True)
if name.startswith('A1'):
    NM = "F U TH O R C G W H N I J EO P X S T B E M L NG OE D A AE Y IA EA".split()
    for c, v in records:
        if len(v) < 20: continue
        sc, let = beam_interleaved(v, 'A1'); print(f'  best A1 decode u{c} (centre-out order):', '-'.join(NM[l] for l in let), flush=True)
