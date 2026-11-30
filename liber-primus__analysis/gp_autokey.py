"""Running GP sums as keys, on the real unsolved pages.
(1) Ciphertext autokey in GP-value space: p_i = c_i -/+ S_i, S_i = sum of GP values of earlier ciphertext runes (mod 29),
    restarting per section / page / clause / never; also with the previous rune's GP value only (S_i = GP(c_{i-1})).
(2) Plaintext autokey in GP-value space: p_i = c_i -/+ T_i, T_i = sum of GP values of earlier PLAINTEXT runes (decoded
    sequentially), same restarts; also previous plaintext rune's GP value only.
(3) Book running sum: key = running sum of the solved LP plaintext's GP values (mod 29), applied to the raw text and to
    the autokey-removed stream (add, subtract, multiply/divide), at offsets 0..2999.
Score: IoC x29 of the output (English ~1.7, random ~1.0); control: the same on runes shuffled within each unit."""
import os, sys, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lp_common import UNS, R, VAL, d
V = np.array(VAL); rng = np.random.default_rng(6)
C = np.array([r['c'] for r in UNS])
UNITS = {'never': np.zeros(len(C), int), 'section': np.array([r['seg'] for r in UNS]), 'page': np.array([r['page'] for r in UNS]),
         'clause': np.array([r['clause'] for r in UNS])}
INV = np.array([0] + [pow(i, -1, 29) for i in range(1, 29)])
def ioc(x):
    c = np.bincount(x, minlength=29); n = c.sum(); return (c * (c - 1)).sum() / (n * (n - 1)) * 29
def ct_autokey(c, unit, sign, prev_only):
    out = np.empty_like(c); S = 0
    for i in range(len(c)):
        if i == 0 or unit[i] != unit[i - 1]: S = 0
        out[i] = (c[i] - sign * S) % 29
        S = V[c[i]] % 29 if prev_only else (S + V[c[i]]) % 29
    return out
def pt_autokey(c, unit, sign, prev_only):
    out = np.empty_like(c); T = 0
    for i in range(len(c)):
        if i == 0 or unit[i] != unit[i - 1]: T = 0
        p = (c[i] - sign * T) % 29; out[i] = p
        T = V[p] % 29 if prev_only else (T + V[p]) % 29
    return out
def shuffled(unit):
    x = C.copy()
    for u in np.unique(unit):
        m = unit == u; x[m] = rng.permutation(x[m])
    return x
print('(1)/(2) GP-value autokey (IoC x29; control = same on runes shuffled within the unit)')
for fname, f in (('ciphertext', ct_autokey), ('plaintext', pt_autokey)):
    for uname, unit in UNITS.items():
        for sign in (1, -1):
            for prev in (False, True):
                r = ioc(f(C, unit, sign, prev)); ctl = [ioc(f(shuffled(unit), unit, sign, prev)) for _ in range(3)]
                print(f'   {fname:10s} restart {uname:8s} {"minus" if sign == 1 else "plus ":5s} {"prev rune only" if prev else "running sum   "}: IoC {r:.4f} (control {np.mean(ctl):.4f})')
print('\n(3) running GP sum of the solved LP plaintext as key, offsets 0..2999 (best over offsets)')
sol = np.array([r['p'] for r in R if d['segments'][r['seg']]['solved']])
K = np.cumsum(V[sol]) % 29; K = np.concatenate([K, K, K, K, K, K])
SEG = UNITS['section']; Dd = (C[1:] - C[:-1]) % 29; keep = SEG[1:] == SEG[:-1]; Dd = Dd[keep]
for sname, s in (('raw', C), ('autokey-removed', Dd)):
    best = []
    for op in ('sub', 'add', 'div'):
        b = 0
        for off in range(3000):
            k = K[off:off + len(s)]
            x = (s - k) % 29 if op == 'sub' else (s + k) % 29 if op == 'add' else (s * INV[k]) % 29
            if op == 'div': x = x[k != 0]
            b = max(b, ioc(x))
        best.append((op, round(b, 4)))
    rk = np.cumsum(rng.integers(0, 109, len(K))) % 29; ctl = max(ioc((s - rk[o:o + len(s)]) % 29) for o in range(0, 3000))
    print(f'   {sname:16s} best IoC by op {best} | control (random running sum, sub): {ctl:.4f}')
