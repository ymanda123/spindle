"""Reads the CC0 MakeHuman data shipped with VRM Avatar Maker (MIT) and turns it into a posed, dressed body.
The morphing and garment fitting follow that project's web/lib/avatar-core.js."""
import gzip, json, os, numpy as np
from PIL import Image
A = os.environ.get('AVATAR_ASSETS', '/home/user/ffunch/vrm-avatar-maker/web/assets/')
KIND = dict(f=np.float32, I=np.uint32, h=np.int16, H=np.uint16)

def unpack(path, layout):
    raw = gzip.open(path).read(); out = {}
    for k, e in layout.items():
        off, n, kind = e[:3]; flag = e[3] if len(e) > 3 else None; t = KIND[kind]
        b = np.frombuffer(raw, np.uint8, n * t().nbytes, off)
        if flag:
            v = (b[:n].astype(np.uint16) | b[n:2 * n].astype(np.uint16) << 8).view(t)
            out[k] = v.reshape(3, -1).T.copy() if flag == 'xyz' else v.copy()
        else: out[k] = b.view(t).copy()
    return out

J = lambda p: json.load(open(A + p))
def sparse(d, names): return {n: (np.cumsum(d[n + ':g'].astype(np.int64) + 0) - 1 + 0, d[n + ':d'].reshape(-1, 3)) for n in names if n + ':g' in d}
class Base:
    def __init__(s):
        b, m, r, mo, f = J('base.json'), J('macros.json'), J('rig.json'), J('modifiers.json'), J('faces.json')
        d = unpack(A + 'base.bin.gz', b['layout']); s.rest = d['positions'].reshape(-1, 3).astype(float); s.N = len(s.rest)
        s.src = d['source'].astype(int); s.uv = d['uv'].reshape(-1, 2) * [1, -1] + [0, 1]; s.idx = d['indices'].reshape(-1, 3).astype(int)
        s.t = sparse(unpack(A + 'macros.bin.gz', m['layout']), m['targets'])
        if m.get('more'): s.t.update(sparse(unpack(A + m['more']['file'] + '.gz', m['more']['layout']), m['targets']))
        s.t.update(sparse(unpack(A + 'modifiers.bin.gz', mo['layout']), mo['targets'])); s.faces = sparse(unpack(A + 'faces.bin.gz', f['layout']), f['targets'])
        s.mods = {x['id']: x for x in mo['modifiers']}; s.macro = m['macro']['macrotargets']; s.q = m['quant']; s.rig = r
        k = unpack(A + 'skin.bin.gz', r['layout']); s.J = k['joints'].reshape(s.N, -1).astype(int); s.W = k['weights'].reshape(s.N, -1); s.index = J('index.json')
    def comp(s, name, v):
        for p in s.macro[name]['parts']:
            if p['lowest'] < v < p['highest']:
                k = (v - p['lowest']) / (p['highest'] - p['lowest']); return [(p[n], w) for n, w in (('low', 1 - k), ('high', k)) if p[n]]
        return []
    def target(s, name):  # one of MakeHuman's own CC0 face shapes, kept in targets/
        if name not in s.t:
            r = [l.split() for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'targets', name + '.target')) if l[0] != '#' and l.strip()]
            s.t[name] = np.array([int(x[0]) for x in r]), np.array([[float(v) for v in x[1:4]] for x in r]) / s.q
        return s.t[name]
    def morph(s, gender, age, muscle, weight, race, face, expr={}, sculpt={}):
        P = s.rest.copy(); c = {k: s.comp(k, v) for k, v in dict(gender=gender, age=age, muscle=muscle, weight=weight).items()}; st = []; tot = sum(race.values())
        for r, rw in race.items():
            for a, aw in c['age']:
                for g, gw in c['gender']: st.append((f'{r}-{g}-{a}', rw / tot * gw * aw))
        for g, gw in c['gender']:
            for a, aw in c['age']:
                for mu, mw in c['muscle']:
                    for we, ww in c['weight']: st.append((f'universal-{g}-{a}-{mu}-{we}', gw * aw * mw * ww))
        for k, v in face.items():
            for t in s.mods[k].get('decr' if v < 0 else 'incr', []): st.append((t, abs(v)))
        for n, w in st:
            if w > .001 and n in s.t: i, d = s.t[n]; P[i] += d * (w * s.q)
        for n, w in sculpt.items():
            for t in ([f'l-{n}', f'r-{n}'] if n.split('-')[0] in ('eye', 'cheek') else [n]): i, d = s.target(t); P[i] += d * (w * s.q)
        for n, w in expr.items(): i, d = s.faces[n]; P[i] += d * (w * s.q)
        return P

class Item:
    cache = {}
    def __init__(s, id):
        s.id = id; s.info = J(f'items/{id}.json'); d = unpack(A + f'items/{id}.bin.gz', s.info['layout'])
        s.src = d['source'].astype(int); s.uv = d['uv'].reshape(-1, 2) * [1, -1] + [0, 1]; s.idx = d['indices'].reshape(-1, 3).astype(int)
        s.refs = d['refs'].reshape(-1, 3).astype(int); s.w = d['weights'].reshape(-1, 3); s.off = d['offsets'].reshape(-1, 3); s.hides = d['delete'].astype(int)
    def fit(s, P):
        k = [abs(P[e[0], a] - P[e[1], a]) / e[2] if (e := s.info['scale'].get(n)) else 1 for a, n in enumerate('xyz')]
        return (P[s.refs] * s.w[..., None]).sum(1) + s.off * np.array(k)
    def skin(s, base):  # blended weights, as a dense matrix
        W = np.zeros((len(s.refs), len(base.rig['bones'])))
        for k in range(3):
            for j in range(base.J.shape[1]): np.add.at(W, (np.arange(len(W)), base.J[s.refs[:, k], j]), s.w[:, k] * base.W[s.refs[:, k], j])
        W = np.clip(W, 0, None); return W / W.sum(1, keepdims=True)

unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-12)
def rot(axis, a):
    x, y, z = unit(axis); K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]); return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K
def between(a, b):
    a, b = unit(a), unit(b); c = np.cross(a, b); return rot(c, np.arctan2(np.linalg.norm(c), a @ b)) if np.linalg.norm(c) > 1e-6 else np.eye(3)
def frame(d, axis): d = unit(d); a = unit(axis - d * (d @ axis)); return np.stack([d, a, np.cross(d, a)], 1)

def pose(base, P, spec):
    """spec: turns {bone: [(axis, angle)...]}, legs/arms {side: dict(to, pole, hand=(dir, palm))}, curl {side: angle}. Metres from the pelvis."""
    B = base.rig['bones']; C = base.rig['cubes']; at = lambda e: P[C[e['cube']]].mean(0) if 'cube' in e else P[e['mean']].mean(0) if 'mean' in e else P[list(e.values())[0]].mean(0)
    H = np.array([at(b['head']) for b in B]) / 10; T = np.array([at(b['tail']) for b in B]) / 10; n = {b['name']: i for i, b in enumerate(B)}
    R = np.zeros((len(B), 3, 3)); X = np.zeros((len(B), 3)); done = set(); o = H[n['pelvis']].copy()
    lm = {k: (H[i] - o, T[i] - o) for k, i in n.items()}
    palm = {}
    for s in 'lr':
        h = T[n['hand_' + s]] - H[n['hand_' + s]]; q = np.cross(h, H[n['index_01_' + s]] - H[n['pinky_01_' + s]]); palm[s] = unit(q if q[1] < 0 else -q)
    for i, b in enumerate(B):
        nm, p = b['name'], b['parent']
        if p < 0: R[i] = np.eye(3); X[i] = 0; continue
        X[i] = 0 if nm == 'pelvis' else X[p] + R[p] @ (H[i] - H[p])
        if i in done: continue
        R[i] = R[p]
        for ax, a in spec.get('turns', {}).get(nm, []): R[i] = R[i] @ rot(ax, a)
        limb = {'thigh': ('legs', 'calf', 'foot', -1), 'upperarm': ('arms', 'lowerarm', 'hand', 1)}.get(nm[:-2]); s = nm[-1]
        if limb and s in spec.get(limb[0], {}):
            L = spec[limb[0]][s]; j, k = n[limb[1] + '_' + s], n[limb[2] + '_' + s]; a, c = np.linalg.norm(H[j] - H[i]), np.linalg.norm(H[k] - H[j]); D = np.array(L['to']) - X[i]; dist = min(np.linalg.norm(D), (a + c) * .995); D = unit(D)
            ca = np.clip((a * a + dist * dist - c * c) / (2 * a * dist), -1, 1); pole = np.array(L['pole'], float); pole = unit(pole - D * (pole @ D)); up = D * ca + pole * np.sqrt(1 - ca * ca); knee = X[i] + up * a; lo = unit(X[i] + D * dist - knee)
            ax = np.cross(up, lo); ax = ax if np.linalg.norm(ax) > .02 else np.cross(up, -pole); r0, r1 = H[j] - H[i], H[k] - H[j]; f = np.array([0, 0, limb[3]])
            R[i] = frame(up, ax) @ frame(r0, np.cross(unit(r0), f)).T; R[j] = frame(lo, ax) @ frame(r1, np.cross(unit(r0), f)).T; done.add(j)
            if 'hand' in L: h, q = L['hand']; q = np.array(q, float); R[k] = frame(h, q) @ frame(T[k] - H[k], palm[s]).T; done.add(k)
            elif 'foot' in L: R[k] = frame(L['foot'], np.array([0, 1., .01])) @ frame(T[k] - H[k], np.array([0, 1., .01])).T; done.add(k)
        fin = nm.split('_')[0]
        if fin in ('index', 'middle', 'ring', 'pinky', 'thumb'):
            c = spec.get('curl', {}).get(s, .35); c = c.get(fin, .3) if isinstance(c, dict) else c * (.45 if fin == 'thumb' else 1)
            R[i] = R[p] @ rot(np.cross(unit(T[i] - H[i]), palm[s]), c)
    return dict(R=R, X=X, H=H, n=n, lm=lm, o=o)

def apply(ps, V, W):  # V in decimetres at rest, W dense weights
    v = V / 10; out = np.zeros_like(v)
    for i in range(len(ps['H'])):
        w = W[:, i]; m = w > 1e-4
        if m.any(): out[m] += w[m, None] * ((v[m] - ps['H'][i]) @ ps['R'][i].T + ps['X'][i])
    return out

def normals(V, F, src=None):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); src = np.arange(len(V)) if src is None else src; a = np.zeros((src.max() + 1, 3))
    for k in range(3): np.add.at(a, src[F[:, k]], n)
    a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-12; return a[src]

def tex(name, size=None):
    im = Image.open(A + 'textures/' + name).convert('RGBA'); return im.resize((size, size * im.height // im.width), Image.LANCZOS) if size else im
def posmap(V, UV, F, S):
    """Rest position of every texel, so clothes can be painted by where they sit on the body."""
    from scipy.ndimage import distance_transform_edt
    M = np.zeros((S, S, V.shape[1]), np.float32); m = np.zeros((S, S), bool); T = np.stack([UV[:, 0] * S, UV[:, 1] * S], 1)
    for f in F:
        a, b, c = T[f]; x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)).astype(int) - 1; x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int) + 1
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, S), min(y1, S)
        if x1 <= x0 or y1 <= y0: continue
        d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); u = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / d; v = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / d
        k = (u > -.05) & (v > -.05) & (u + v < 1.05); M[y0:y1, x0:x1][k] = (V[f[0]] + u[..., None] * (V[f[1]] - V[f[0]]) + v[..., None] * (V[f[2]] - V[f[0]]))[k]; m[y0:y1, x0:x1] |= k
    i = distance_transform_edt(~m, return_distances=False, return_indices=True); return M[i[0], i[1]], m
