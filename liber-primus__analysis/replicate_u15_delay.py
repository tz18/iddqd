"""Independent check of an outside report's headline claim (U15 'delay line'):
cipher c_i = c_(i-1) + GP(p_i) + X_i (mod 29), and in section U15 (our para 28 heading + para 30, 1,903 runes, start of
transcription page 30) X_i = X_(i-28) + 24 for u mod 80 in [8, 36), u = rune index in the section.
Then v = d_i - d_(i-28) - 24 = GP(p_i) - GP(p_(i-28)) (mod 29) follows the English prime-difference distribution.
Statistic: sum over claimed pairs of log(29 * P_eng(v)). Controls: every other shift s, every other phase of the zone."""
import numpy as np, re
from lp_common import UNS, R, VAL
start = next(i for i, r in enumerate(UNS) if r['page'] == 30)
sec = np.array([r['c'] for r in UNS[start:start + 1903]])
d = np.full(len(sec), -1); d[1:] = (sec[1:] - sec[:-1]) % 29
gp = np.array(VAL) % 29
pt = np.array([r['p'] for r in R if r['p'] is not None]); f = np.bincount(pt, minlength=29) / len(pt)
P = np.zeros(29)
for a in range(29):
    for b in range(29): P[(gp[a] - gp[b]) % 29] += f[a] * f[b]
LLR = np.log(29 * np.maximum(P, 1e-12))
print('English prime-difference distribution: P(v) range %.3f-%.3f, information %.3f nats/pair' % (P.min(), P.max(), np.sum(P * LLR)))
def score(s, lag=28, lo=8, hi=36, frame=80):
    u = np.arange(len(sec)); m = ((u % frame) >= lo) & ((u % frame) < hi) & (u - lag >= 1)
    i = u[m]; v = (d[i] - d[i - lag] - s) % 29
    return LLR[v].sum(), m.sum()
real, n = score(24)
ctrl_s = np.array([score(s)[0] for s in range(29) if s != 24])
ctrl_ph = np.array([score(24, lo=(8 + k) % 80, hi=(8 + k) % 80 + 28)[0] for k in range(1, 80) if abs(k) >= 6 and abs(k - 80) >= 6])
print(f'claimed relation (lag 28, shift 24, u mod 80 in [8,36)): {n} pairs, LLR {real:+.1f}')
print(f'  vs other shifts:  mean {ctrl_s.mean():+.1f} sd {ctrl_s.std():.1f} -> z {(real - ctrl_s.mean()) / ctrl_s.std():+.1f}; rank 1 of {len(ctrl_s) + 1}: {real > ctrl_s.max()}')
print(f'  vs other phases:  mean {ctrl_ph.mean():+.1f} sd {ctrl_ph.std():.1f} -> z {(real - ctrl_ph.mean()) / ctrl_ph.std():+.1f}; max control {ctrl_ph.max():+.1f}')
# direct check, language-free: share of in-zone pairs with v in the set of values English makes common
u = np.arange(len(sec)); m = ((u % 80) >= 8) & ((u % 80) < 36) & (u >= 29); i = u[m]
v = (d[i] - d[i - 28] - 24) % 29
print('  v histogram in zone vs English expectation (top 6 English values):')
top = np.argsort(P)[::-1][:6]
print('   ' + ', '.join(f'v={t}: {np.sum(v == t)} obs / {P[t] * len(v):.1f} exp (uniform {len(v) / 29:.1f})' for t in top))
rng = np.random.default_rng(1)
null = np.array([LLR[rng.integers(0, 29, n)].sum() for _ in range(20000)])
print(f'  vs uniform v (no relation): mean {null.mean():+.1f} sd {null.std():.1f} -> z {(real - null.mean()) / null.std():+.1f}, P(>=) {np.mean(null >= real):.5f}')
# other sections: does any other section show lag 28 / shift 24 at the same phase rule? (control)
