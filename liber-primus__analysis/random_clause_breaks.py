"""Does the unsolved LP differ from the same text with its clause breaks (periods) placed at random?
Runes and word breaks are kept; the real clause breaks (word gaps where the clause changes) are replaced by the same
number of breaks at random word gaps. Null A: anywhere in the stream; null B: same number per page, within the page.
1,000 layouts each. Statistics on the clause partition:
  words per clause: variance, one-word clauses, max, lag-1 correlation of consecutive clause lengths, equal neighbours
  runes per clause prime share; clause GP sum prime share; GP sum mod 29 chi2
  word lengths at edges: first, second, last word mean; last word <= 2 runes share
  rune just before / just after a break: chi2 vs flat
  breaks at a line end (break gap coincides with a line change)"""
import numpy as np
from collections import defaultdict
from lp_common import UNS, VAL
rng = np.random.default_rng(1)
W = []; cur = None
for r in UNS:
    k = (r['page'], r['word'])
    if k != cur: W.append(dict(page=r['page'], clause=r['clause'], line0=r['line'], runes=[])); cur = k
    W[-1]['runes'].append(r['c']); W[-1]['line1'] = r['line']
n = len(W)
L = np.array([len(w['runes']) for w in W]); S = np.array([sum(VAL[x] for x in w['runes']) for w in W])
first = np.array([w['runes'][0] for w in W]); last = np.array([w['runes'][-1] for w in W]); page = np.array([w['page'] for w in W])
gap_line = np.array([W[i]['line1'] != W[i + 1]['line0'] or W[i]['page'] != W[i + 1]['page'] for i in range(n - 1)])
real = np.array([W[i]['clause'] != W[i + 1]['clause'] for i in range(n - 1)])
isp = np.zeros(20000, bool); isp[2] = True
for k in range(3, 20000): isp[k] = all(k % d for d in range(2, int(k ** .5) + 1))
def stats(brk):
    cut = np.where(brk)[0] + 1
    st = np.r_[0, cut]; en = np.r_[cut, n]
    cl = en - st; rl = np.add.reduceat(L, st); gs = np.add.reduceat(S, st)
    o = {}
    o['clause length (words): variance'] = cl.var()
    o['one-word clauses'] = int((cl == 1).sum())
    o['longest clause (words)'] = int(cl.max())
    o['consecutive clause lengths: corr'] = float(np.corrcoef(cl[:-1], cl[1:])[0, 1])
    o['neighbouring clauses same length'] = int((cl[:-1] == cl[1:]).sum())
    o['clause rune count prime'] = int(isp[np.minimum(rl, 19999)].sum())
    o['clause GP sum prime'] = int(isp[np.minimum(gs, 19999)].sum()) if gs.max() < 20000 else int(sum(isp[v] if v < 20000 else all(v % d for d in range(2, int(v ** .5) + 1)) for v in gs))
    m = np.bincount(gs % 29, minlength=29); o['clause GP sum mod 29 chi2'] = float(((m - m.mean()) ** 2 / m.mean()).sum())
    big = cl >= 4
    o['first word length (clauses >= 4 words)'] = L[st[big]].mean()
    o['second word length'] = L[st[big] + 1].mean()
    o['last word length'] = L[en[big] - 1].mean()
    o['last word <= 2 runes share'] = float((L[en[big] - 1] <= 2).mean())
    b = np.bincount(last[cut - 1], minlength=29); o['rune before break chi2'] = float(((b - b.mean()) ** 2 / b.mean()).sum())
    a = np.bincount(first[cut], minlength=29); o['rune after break chi2'] = float(((a - a.mean()) ** 2 / a.mean()).sum())
    o['breaks at a line end'] = int(gap_line[brk].sum())
    return o
R0 = stats(real); k = int(real.sum())
print(f'unsolved: {n} words, {k} clause breaks ({k + 1} clauses); {gap_line.sum()} of {n - 1} word gaps are line/page ends')
same_page = np.array([page[i] == page[i + 1] for i in range(n - 1)])
def null_A():
    b = np.zeros(n - 1, bool); b[rng.choice(n - 1, k, replace=False)] = True; return b
pg_gaps = defaultdict(list)
for i in range(n - 1): pg_gaps[page[i]].append(i)
pg_k = defaultdict(int)
for i in np.where(real)[0]: pg_k[page[i]] += 1
def null_B():
    b = np.zeros(n - 1, bool)
    for p, g in pg_gaps.items():
        if pg_k[p]: b[rng.choice(g, min(pg_k[p], len(g)), replace=False)] = True
    return b
for name, f in (('A: breaks anywhere', null_A), ('B: same count per page', null_B)):
    N = [stats(f()) for _ in range(1000)]
    print(f'\nnull {name} (1,000 layouts)')
    print(f'  {"statistic":40s} {"real":>9s} {"null mean":>9s} {"sd":>7s} {"z":>6s} {"P(>=)":>6s} {"P(<=)":>6s}')
    for key in R0:
        v = np.array([x[key] for x in N], float)
        print(f'  {key:40s} {R0[key]:9.3f} {v.mean():9.3f} {v.std():7.3f} {(R0[key] - v.mean()) / max(v.std(), 1e-12):+6.1f} {np.mean(v >= R0[key]):6.3f} {np.mean(v <= R0[key]):6.3f}')
