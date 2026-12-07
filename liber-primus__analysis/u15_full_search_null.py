"""Search-adjusted p for the U15 relation: the same search as u15_blind_search.py (lag 1-60, shift 0-28, phase 0-79,
period 80, width 28) over the WHOLE section, on the real d-stream and on shuffled d-streams. p = share of shuffles
whose best cell scores at least the real best."""
import numpy as np
src = open('u15_blind_search.py').read()
exec(src.split("b = search(d, 0, 960)")[0])
real = search(d, 0, len(d)); print('whole-section winner: LLR %.1f at (lag, shift, phase) = %s' % real, flush=True)
nm = []
for k in range(60):
    dd = d.copy(); x = dd[1:].copy(); rng.shuffle(x); dd[1:] = x
    nm.append(search(dd, 0, len(d))[0])
    if k % 10 == 9: print(f'  {k + 1} shuffles: max so far {max(nm):.1f}', flush=True)
nm = np.array(nm)
print(f'shuffled whole sections (60): best-cell LLR mean {nm.mean():.1f} sd {nm.std():.1f}, max {nm.max():.1f}; '
      f'real {real[0]:.1f}; z {(real[0] - nm.mean()) / nm.std():+.1f}; p(>=) {(1 + np.sum(nm >= real[0])) / 61:.3f}')
