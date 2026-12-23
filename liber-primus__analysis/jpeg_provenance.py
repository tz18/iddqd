"""JPEG production metadata of the 75 Liber Primus page images (liber-primus__images--full/00..74.jpg; the --unsolved
and lp_outguessed sets are byte-identical copies). Parses markers directly (no image library):
  SOF: frame type, size, number of components (1 = grayscale, 3 = colour), sampling factors
  DQT: quantisation tables (hashed; also libjpeg-quality estimate from table 0)
  APP0 JFIF / APP1 Exif / APP2 ICC (profile description, creator) / APP14 Adobe / COM comments
  DHT: Huffman tables standard or optimised (hash)
Then: for colour (3-component) images, whether any pixel is actually coloured needs decoding - done with Pillow if
available. Output: one row per page + groups of identical 'production signatures'."""
import hashlib, os, struct, sys
from collections import defaultdict
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'liber-primus__images--full')
STD_LUMA = [16, 11, 10, 16, 24, 40, 51, 61, 12, 12, 14, 19, 26, 58, 60, 55, 14, 13, 16, 24, 40, 57, 69, 56, 14, 17, 22, 29, 51, 87, 80, 62,
            18, 22, 37, 56, 68, 109, 103, 77, 24, 35, 55, 64, 81, 104, 113, 92, 49, 64, 78, 87, 103, 121, 120, 101, 72, 92, 95, 98, 112, 100, 103, 99]
ZZ = [0, 1, 8, 16, 9, 2, 3, 10, 17, 24, 32, 25, 18, 11, 4, 5, 12, 19, 26, 33, 40, 48, 41, 34, 27, 20, 13, 6, 7, 14, 21, 28, 35, 42, 49, 56,
      57, 50, 43, 36, 29, 22, 15, 23, 30, 37, 44, 51, 58, 59, 52, 45, 38, 31, 39, 46, 53, 60, 61, 54, 47, 55, 62, 63]
def quality(q0):                      # q0 in zigzag order -> estimate libjpeg quality from luminance table
    nat = [0] * 64
    for i, z in enumerate(ZZ): nat[z] = q0[i]
    best = None
    for Qy in range(1, 101):
        s = 5000 / Qy if Qy < 50 else 200 - 2 * Qy
        t = [min(255, max(1, (v * s + 50) // 100)) for v in STD_LUMA]
        err = sum(abs(a - b) for a, b in zip(t, nat))
        if best is None or err < best[0]: best = (err, Qy)
    return best[1] if best[0] == 0 else f'~{best[1]} (non-standard, err {best[0]})'
def parse(path):
    b = open(path, 'rb').read(); i = 2; info = defaultdict(list); info['size'] = len(b)
    while i < len(b):
        if b[i] != 0xFF: break
        m = b[i + 1]; i += 2
        if m in (0xD8, 0x01) or 0xD0 <= m <= 0xD7: continue
        if m == 0xD9: break
        L = struct.unpack('>H', b[i:i + 2])[0]; seg = b[i + 2:i + L]
        if m == 0xDA: info['markers'].append('SOS'); break
        name = {0xC0: 'SOF0', 0xC1: 'SOF1', 0xC2: 'SOF2', 0xC4: 'DHT', 0xDB: 'DQT', 0xDD: 'DRI', 0xFE: 'COM'}.get(m, f'APP{m - 0xE0}' if 0xE0 <= m <= 0xEF else hex(m))
        info['markers'].append(name)
        if name.startswith('SOF'):
            prec, h, w, nc = seg[0], *struct.unpack('>HH', seg[1:5]), seg[5]
            comps = [(seg[6 + 3 * k], seg[7 + 3 * k] >> 4, seg[7 + 3 * k] & 15, seg[8 + 3 * k]) for k in range(nc)]
            info['sof'] = (name, w, h, nc, tuple((c[1], c[2]) for c in comps))
        elif name == 'DQT':
            j = 0
            while j < len(seg):
                pq, tq = seg[j] >> 4, seg[j] & 15; n = 64 * (2 if pq else 1)
                vals = list(seg[j + 1:j + 1 + n]) if not pq else list(struct.unpack('>64H', seg[j + 1:j + 1 + n]))
                info['dqt'].append((tq, tuple(vals))); j += 1 + n
        elif name == 'DHT': info['dht'].append(hashlib.md5(seg).hexdigest()[:6])
        elif name == 'APP0': info['app0'].append(seg[:5].rstrip(b'\0').decode('latin1') + (f' v{seg[5]}.{seg[6]:02d} units{seg[7]} dens{struct.unpack(">HH", seg[8:12])}' if seg[:4] == b'JFIF' else ''))
        elif name == 'APP1': info['app1'].append(seg[:6].rstrip(b'\0').decode('latin1'))
        elif name == 'APP2' and seg.startswith(b'ICC_PROFILE\0'):
            prof = seg[14:]; desc = ''
            if len(prof) > 132:
                cmm = prof[4:8].decode('latin1'); creator = prof[80:84].decode('latin1'); cs = prof[16:20].decode('latin1')
                n = struct.unpack('>I', prof[128:132])[0]
                for k in range(n):
                    sig, off, sz = struct.unpack('>4sII', prof[132 + 12 * k:144 + 12 * k])
                    if sig == b'desc':
                        t = prof[off:off + sz]
                        if t[:4] == b'desc': ln = struct.unpack('>I', t[8:12])[0]; desc = t[12:12 + ln - 1].decode('latin1')
                        elif t[:4] == b'mluc': nrec, rs = struct.unpack('>II', t[8:16]); l2, o2 = struct.unpack('>II', t[20:28]); desc = t[o2:o2 + l2].decode('utf-16-be')
                info['icc'].append(f'{desc!r} cmm={cmm} creator={creator} space={cs} ({len(prof)} B)')
        elif name == 'APP14': info['app14'].append(seg[:5].decode('latin1') + f' transform={seg[11] if len(seg) > 11 else "?"}')
        elif name == 'COM': info['com'].append(seg[:60].decode('latin1', 'replace'))
        i += L
    return info
rows = {}
for p in range(75):
    rows[p] = parse(os.path.join(D, f'{p:02d}.jpg'))
try:
    from PIL import Image; import numpy as np; HAVE_PIL = True
except Exception: HAVE_PIL = False
def colour_pixels(p):
    im = np.asarray(Image.open(os.path.join(D, f'{p:02d}.jpg')).convert('RGB')).astype(int)
    sp = im.max(2) - im.min(2); return int((sp > 24).sum()), int(sp.max())
sigs = defaultdict(list)
print(f'{"pg":>3s} {"kind":5s} {"size":>9s} {"WxH":>10s} comps sampling      quality  DQT-hash DHT     APP0 / ICC / other')
for p, r in rows.items():
    sof = r['sof']; kind = 'gray' if sof[3] == 1 else 'color'
    dq = hashlib.md5(repr(sorted(r['dqt'])).encode()).hexdigest()[:6]; q0 = dict(r['dqt']).get(0)
    q = quality(q0) if q0 else '?'
    dh = '+'.join(r['dht'])[:13]
    extra = '; '.join(r['app0'] + r['icc'] + r['app14'] + r['app1'] + r['com'])
    cp = ''
    if HAVE_PIL and kind == 'color': n, mx = colour_pixels(p); cp = f' | coloured px {n} (max chroma {mx})'
    print(f'{p:3d} {kind:5s} {r["size"]:9d} {sof[1]:>4d}x{sof[2]:<5d} {sof[3]:5d} {str(sof[4]):14s} {str(q):>7s}  {dq}   {dh:13s} {extra}{cp}')
    sigs[(sof[0], kind, sof[4], dq, bool(r['icc']), tuple(r['icc']), tuple(r['app0']), tuple(r['markers'][:6]))].append(p)
print('\nproduction signatures (identical SOF type, colour mode, sampling, quant tables, ICC, APP0, marker order):')
def ranges(ps):
    out, s = [], ps[0]
    for a, b in zip(ps, ps[1:] + [None]):
        if b != a + 1: out.append(f'{s}-{a}' if a != s else f'{s}'); s = b
    return ', '.join(out)
for k, ps in sorted(sigs.items(), key=lambda kv: kv[1][0]):
    print(f'  pages {ranges(ps):45s} ({len(ps):2d}): {k[0]}, {k[1]}, sampling {k[2]}, DQT {k[3]}, ICC {k[5][0] if k[5] else "none"}, APP0 {k[6]}, markers {k[7]}')
