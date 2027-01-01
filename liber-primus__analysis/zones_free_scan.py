"""Adversarial price of the outside report's zones: everything free at once (zones_free_scan.c), real vs shuffled d.
Usage: python3 zones_free_scan.py <zfs.so> [seconds per section]"""
import os
os.environ['OPENBLAS_NUM_THREADS'] = '1'
import ctypes, sys, time, numpy as np, multiprocessing as mp
from four_zones_check import D, LD, LS
lib = ctypes.CDLL(sys.argv[1]); t = np.concatenate([LD, LS]).astype(np.float64); BUD = float(sys.argv[2]) if len(sys.argv) > 2 else 45
I, F = np.ctypeslib.ndpointer(np.int32), np.ctypeslib.ndpointer(np.float64)
for fn in (lib.copy_scan, lib.mirror_scan): fn.restype = ctypes.c_double; fn.argtypes = [I, ctypes.c_int, F, I]
def run(d):
    a, b = np.zeros(6, np.int32), np.zeros(6, np.int32); d = d.astype(np.int32)
    return lib.copy_scan(d, len(d), t, a), a.tolist(), lib.mirror_scan(d, len(d), t, b), b.tolist()
def work(x):
    k, seed = x; rng = np.random.default_rng(seed); end = time.time() + BUD; out = []
    while time.time() < end:
        d = D[k].copy(); y = d[1:].copy(); rng.shuffle(y); d[1:] = y; r = run(d); out.append((r[0], r[2]))
    return out
if __name__ == '__main__':
    N = mp.cpu_count(); claim = {'U15': 23.1, 'U23': 16.5, 'U33B': 9.5, 'U54': 11.1}
    sh = {'U15': 0.5, 'U33B': 0.3, 'U23': 0.15, 'U54': 0.05}; total = BUD
    for k in sh:
        BUD = total * sh[k]; r = run(D[k])
        with mp.Pool(N) as p: nm = np.array(sum(p.map(work, [(k, 100 + i) for i in range(N)]), []))
        both = nm.max(1)
        print(f'{k}: {len(nm)} shuffles. copy best {r[0]:.1f} [sum?, lag, shift, P, phase, width] {r[1]}; mirror best {r[2]:.1f} [sum?, off, shift, P, centre, k] {r[3]}\n'
              f'   shuffled best: copy {nm[:, 0].mean():.1f} sd {nm[:, 0].std():.1f} max {nm[:, 0].max():.1f}; mirror {nm[:, 1].mean():.1f} sd {nm[:, 1].std():.1f} max {nm[:, 1].max():.1f}\n'
              f'   claimed cell {claim[k]}: P(shuffled best of either kind >= claim) = {(1 + np.sum(both >= claim[k])) / (len(both) + 1):.3f}', flush=True)
