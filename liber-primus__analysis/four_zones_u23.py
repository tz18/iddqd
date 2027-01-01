"""Steps 2 and 3 of the four-zones check. Step 2: U23 (1,021 runes, pages 23-26 unsolved-folder), claimed 'cyclic sum
P=101 L=44 +23 mod 1021': d[u] + d[v] - 23 over windows of 44 in frames of 101. The pairing v(u) is not spelled out, so scan
 lag: v = u - lag (mod 1021), window phase 0-100;  mirror: v = C - k or C-1-k, u = C + k in each frame, C = 0-100;
 global mirror: v = M - u (mod 1021), window phase 0-100; shifts 0-28, period 101 and window 44 granted free.
Null: same scan on shuffled d. Step 3: the 'deconvolution' of letter frequencies, on real pairs and on controls."""
import numpy as np, sys
from four_zones_check import *
n = 1021; d0 = D['U23'].copy(); W, P = 44, 101; NF = 10
base = (np.arange(NF) * P)[:, None] + np.arange(W)[None, :]        # frame windows at phase 0
idx = np.array([(base + ph) % n for ph in range(P)]).reshape(P, -1)  # phase x 440
def scan(d, full=False):
    L0 = np.concatenate([LS, [0.0]])                                # index 29 = no value (u = 0)
    out = []
    def table(v):                                                   # score of each u for every shift
        ok = (d >= 0) & (d[v] >= 0); t = (d + d[v]) % 29
        return np.array([np.where(ok, LS[(t - s) % 29], 0) for s in range(29)])
    def windows(T):                                                 # T: 29 x n -> 29 x 101 window sums
        cs = np.concatenate([np.zeros((29, 1)), np.cumsum(np.concatenate([T, T], 1), 1)], 1)
        st = (np.arange(P)[:, None] + np.arange(NF)[None, :] * P)
        return (cs[:, st + W] - cs[:, st]).sum(2)
    u = np.arange(n)
    for fam, rng_ in (('lag', range(1, n)), ('global mirror', range(n))):
        for q_ in rng_:
            w = windows(table((u - q_) % n if fam == 'lag' else (q_ - u) % n)); k = np.unravel_index(w.argmax(), w.shape)
            out.append((w[k], fam, q_, int(k[1]), int(k[0])))
    for off in (0, 1):
        for C in range(P):
            k = np.arange(1 - off, W + 1 - off); cen = C + np.arange(NF)[:, None] * P
            a = ((cen + k) % n).ravel(); b = ((cen - off - k) % n).ravel(); ok = (d[a] >= 0) & (d[b] >= 0); t = (d[a] + d[b])[ok]
            sc = [LS[(t - s) % 29].sum() for s in range(29)]; out.append((max(sc), f'frame mirror off {off}', C, 0, int(np.argmax(sc))))
    out.sort(reverse=True); return out if full else out[0][0]
if __name__ == '__main__':
    o = scan(d0, True)
    print('U23 best cells (LLR, family, lag/centre, phase, shift):')
    for x in o[:5]: print('   %+.1f %s %d phase %d shift %d' % x)
    s23 = [x for x in o if x[4] == 23]; print('   best with shift 23: %+.1f %s %d phase %d shift %d' % s23[0])
    rng = np.random.default_rng(1); nm = []
    for _ in range(int(sys.argv[1]) if len(sys.argv) > 1 else 40):
        d = d0.copy(); x = d[1:].copy(); rng.shuffle(x); d[1:] = x; nm.append(scan(d))
    nm = np.array(nm); print(f'shuffled U23, same scan ({len(nm)}): best LLR mean {nm.mean():.1f} sd {nm.std():.1f} max {nm.max():.1f}; share >= real best {np.mean(nm >= o[0][0]):.2f}; share >= 15.3 (claimed) {np.mean(nm >= 15.3):.2f}')
    # ---- deconvolution: difference histograms give |F(k)|^2 only; the phase must come from somewhere (LP1)
    w = np.exp(2j * np.pi * np.outer(np.arange(29), np.arange(29)) / 29); F1 = w @ q
    def recon(v):
        h = np.bincount(v, minlength=29) / len(v); m = np.sqrt(np.maximum((w @ h).real, 0)); m[0] = 1
        return (np.conj(w) @ (m * np.exp(1j * np.angle(F1)))).real / 29
    v3 = np.concatenate([vals(k) for k in Z]); r = lambda v: np.corrcoef(recon(v), q)[0, 1]
    print(f'\ndeconvolution with solved-LP phases: real 1,290 difference pairs r = {r(v3):+.3f}')
    rs = np.array([r(rng.integers(0, 29, 1729)) for _ in range(2000)])
    print(f'  same on pure uniform noise (1,729 values): r mean {rs.mean():+.3f}, 5-95% {np.percentile(rs, 5):+.3f} to {np.percentile(rs, 95):+.3f}')
    rp = []
    for _ in range(2000):                                           # correct magnitudes, random phases: what the data alone fix
        ph = np.zeros(29); a = rng.uniform(0, 2 * np.pi, 14); ph[1:15] = a; ph[28:14:-1] = -a
        rp.append(np.corrcoef((np.conj(w) @ (abs(F1) * np.exp(1j * ph))).real / 29, q)[0, 1])
    print(f'  perfect LP1 magnitudes with random phases: r mean {np.mean(rp):+.3f}, 5-95% {np.percentile(rp, 5):+.3f} to {np.percentile(rp, 95):+.3f}')
