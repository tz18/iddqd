import sys, os, json
sys.path.insert(0, '/home/user/iddqd/liber-primus__analysis')
from lp_common import UNS, VAL, GP, LAT, PR, R
HERE = os.path.dirname(os.path.abspath(__file__))
CT = json.load(open(os.path.join(HERE, '..', 'ciphertext.json')))['clauses']
def uns_clauses():
    out = []; cur_cl = None; cur_w = None
    for r in UNS:
        if r['clause'] != cur_cl:
            out.append([]); cur_cl = r['clause']; cur_w = None
        if r['word'] != cur_w:
            out[-1].append([]); cur_w = r['word']
        out[-1][-1].append(r['c'])
    return out
UC = uns_clauses()
def flat(cl): return [c for w_ in [w for c_ in cl for w in c_] for c in w_]
def words(cl): return [w for c_ in cl for w in c_]
