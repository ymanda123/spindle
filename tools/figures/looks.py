"""What each artist's figure wears, and the code that puts it on."""
from figure import *
BASE = Base()
SEAT = dict(legs=dict(r=dict(to=(-.17, -.02, .50), pole=(-.25, 1, .5), foot=(-.1, -.12, 1)), l=dict(to=(-.10, -.035, .40), pole=(1, .12, .75), foot=(-.75, -.12, .65))))
RECLINE = dict(legs=dict(r=dict(to=(-.115, .0, .77), pole=(-.2, 1, .1), foot=(-.12, .85, .5)), l=dict(to=(.10, -.015, .64), pole=(.12, 1, .2), foot=(.12, .25, 1))))  # leaning back on pillows, one knee up
ARMS = {
 'film': dict(arms=dict(r=dict(to=(-.27, .43, .06), pole=(-.8, -.8, .1), hand=((.05, .95, .3), (.75, -.1, .6))), l=dict(to=(.13, .58, -.40), pole=(1, .25, .25), hand=((-.8, .35, -.3), (-.2, .1, 1)))), curl=dict(r=.8, l=.4)),
 'cash': dict(arms=dict(l=dict(to=(.075, .37, .33), pole=(.8, -.55, .1), hand=((-.45, .85, .1), (-.55, .1, -.7))), r=dict(to=(-.075, .37, .33), pole=(-.8, -.55, .1), hand=((.45, .85, .1), (.55, .1, -.7)))), curl=dict(l=.75, r=.75)),
 'fist': dict(arms=dict(l=dict(to=(.36, .12, .30), pole=(.7, .1, -.6), hand=((.0, -.15, 1), (0, -1, 0))), r=dict(to=(-.17, .42, .32), pole=(-.8, -.7, 0), hand=((.1, .96, .2), (.6, .0, .7)))), curl=dict(l=.35, r=1.45)),
 'pose': dict(arms=dict(l=dict(to=(.15, .75, -.10), pole=(1, .30, .2), hand=((-.75, .45, -.2), (-.3, -.1, 1))), r=dict(to=(-.22, .44, .33), pole=(-.7, -.8, 0), hand=((.1, .85, .45), (.4, -.3, .8)))), curl=dict(l=.5, r=.7)),
 'mic': dict(arms=dict(r=dict(to=(-.11, .475, .285), pole=(-.9, -.6, .1), hand=((.45, .75, .1), (.65, -.2, -.7))), l=dict(to=(.33, .10, .30), pole=(.8, .1, -.6), hand=((.1, -.3, 1), (0, -1, -.1)))), curl=dict(r=1.15, l=.35)),
 'low': dict(arms=dict(r=dict(to=(-.145, .435, .30), pole=(-.9, -.6, .1), hand=((.5, .72, .1), (.6, -.2, -.75))), l=dict(to=(.34, .10, .30), pole=(.8, .1, -.6), hand=((.1, -.3, 1), (0, -1, -.1)))), curl=dict(r=1.15, l=.35)),
 'strum': dict(arms=dict(l=dict(to=(.36, .37, .27), pole=(.9, -.6, -.2), hand=((-.2, .75, .5), (-.75, -.1, -.6))), r=dict(to=(-.17, .30, .27), pole=(-1, .1, -.1), hand=((.75, -.45, .15), (.1, -.1, -1)))), curl=dict(l=.8, r=.35)),
 'rest': dict(arms=dict(r=dict(to=(-.16, .36, .42), pole=(-1, -.2, -.2), hand=((.45, -.45, .75), (.2, -.9, -.2))), l=dict(to=(.36, -.02, -.10), pole=(.5, .2, -1), hand=((.45, -.25, .5), (0, -1, 0)))), curl=dict(r=.45, l=.15)),
}
def dim(im, k):  # darker irises, same whites
    a = np.asarray(im, float) / 255; l = a[..., :3].mean(-1, keepdims=True); return img(np.dstack([a[..., :3] * (k + (1 - k) * smooth(.35, .6, l)), a[..., 3:]])) if k < 1 else im
class Look:
    def __init__(s, a, seed):
        B = BASE; s.a = a; s.f = Fig(seed); g, age, mu, we, af, as_, ca = a['b']; s.male = g > .5; s.g = lambda k, d=None: a.get(k, d)
        P = s.P = B.morph(g, age, mu, we, dict(african=af, asian=as_, caucasian=ca), a.get('face', {}), a.get('expr', {}), a.get('sculpt', {}))
        rec = a.get('lean', 0); sp = {**(RECLINE if rec else SEAT), **ARMS[a.get('arms', 'mic')]}; tn = dict(pelvis=[((1, 0, 0), -.12 - rec)], spine_01=[((1, 0, 0), .10)], spine_02=[((1, 0, 0), .08)], neck_01=[((1, 0, 0), .03)], head=[((1, 0, 0), a.get('nod', -.02)), ((0, 1, 0), a.get('turn', 0)), ((0, 0, 1), a.get('tilt', 0))])
        s.ps = pose(B, P, {**sp, 'turns': tn}); W = np.zeros((B.N, len(B.rig['bones'])))
        for j in range(B.J.shape[1]): np.add.at(W, (np.arange(B.N), B.J[:, j]), B.W[:, j])
        s.W = W; s.o = s.ps['o']; s.Q = apply(s.ps, P, W)
        ids = B.src[B.idx.ravel()]; hd = np.unique(ids[W[ids][:, s.ps['n']['head']] > .7]); s.hd = hd; h = P[hd] / 10; s.c = (h.max(0) + h.min(0)) / 2; s.h = (h.max(0) - h.min(0)) / 2
        n = s.ps['n']['head']; s.hR = s.ps['R'][n]; s.head = lambda q: (np.asarray(q, float) * s.h + s.c - s.ps['H'][n]) @ s.hR.T + s.ps['X'][n]  # face units (-1..1) to the world
        s.un = lambda p: (((np.asarray(p) - s.ps['X'][n]) @ s.hR) + s.ps['H'][n] - s.c) / s.h
        e = Item('low-poly').fit(P) / 10; e = (e[e[:, 0] > 0].mean(0) - s.c) / s.h; s.eye = abs(e[0]), e[1]
        s.body(); s.dress(); s.brows()
    def bone(s, n): i = s.ps['n'][n]; return s.ps['X'][i], s.ps['R'][i]

    # --- skin
    def scalp(s, q):  # 0..1, how much hair grows at a point on the head (face units)
        t = q[..., 2]; line = np.interp(t, [-1, -.5, 0., .35, .62, .8, 1.2], s.g('line', [-.75, -.62, -.12, .30, .46, .56, .62])); return smooth(-.05, .05, q[..., 1] - line + .05 * np.sin(q[..., 0] * 40) * .4)
    def body(s):
        a, B = s.a, BASE; S = 2048; age = 'young' if a['b'][1] < .7 else 'middleage'; g = 'male' if s.male else 'female'
        L = np.asarray(tex(f'skin_{age}_caucasian_{g}.jpg', S).convert('RGB'), float) / 255; D = np.asarray(tex(f'skin_{age}_african_{g}.jpg', S).convert('RGB'), float) / 255; t = a['tone']; im = L * (1 - t) + D * t
        w = np.sin(np.pi * t) * .45; c = hexc('#c07548'); sl = np.where(c <= .5, im - (1 - 2 * c) * im * (1 - im), im + (2 * c - 1) * (np.sqrt(im) - im)); im = im * (1 - w) + sl * w; im *= np.array(a.get('tint', (1, 1, 1)))
        ids = B.src; Vr = np.column_stack([(s.P / 10 - s.c) / s.h])[ids]; F = B.idx; onhead = (s.W[ids][:, s.ps['n']['head']] > .5); fh = F[onhead[F].all(1)]
        PM, m = posmap(Vr, np.column_stack([B.uv[:, 0], B.uv[:, 1]]), fh, 1024); PM = np.asarray([np.asarray(Image.fromarray(PM[..., k]).resize((S, S), Image.BILINEAR)) for k in range(3)]).transpose(1, 2, 0); m = np.asarray(Image.fromarray(m).resize((S, S)))
        hc = hexc(a['hc']); r = s.f.r; n = noise(S, 700, r)
        k = s.scalp(PM) * m * s.g('scalp', 1)
        if a.get('bald'): k = k * 0; lum0 = im.mean(-1, keepdims=True); base = np.median(im[m & (s.scalp(PM) < .1)], 0); k2 = (smooth(-.1, .1, PM[..., 1] - np.interp(PM[..., 2], [-1, 0, .6, 1], [-.7, -.2, .3, .5])) * m)[..., None]; im = im * (1 - k2) + base * (.93 + .1 * n[..., None]) * k2
        im = im * (1 - k[..., None]) + hc * (.75 + .5 * n[..., None]) * k[..., None]
        mk = lambda n: np.asarray(Image.open(A + f'masks/mask_{n}.png').convert('L').resize((S, S)), float)[..., None] / 255
        if a.get('beard'):
            sh = a['beard']; am, y0 = sh if isinstance(sh, tuple) else (sh, None); M = mk('beard') * (.6 + .8 * n[..., None]) * am
            if y0 == 'goatee': M = M * (np.abs(PM[..., :1]) < .42)
            if y0 == 'chin': M = M * (PM[..., 1:2] < -.55)
            im = im * (1 - np.clip(M, 0, 1)) + hexc(a.get('bc', a['hc'])) * .8 * np.clip(M, 0, 1)
        for nm, i in (('eyeshadow', 0), ('lips', 2)):
            am, c = a.get('mk', (0, '#000000', 0, '#000000'))[i:i + 2]
            if am: M = mk(nm) * am; l = im.mean(-1, keepdims=True); im = im * (1 - M) + M * (hexc(c) * (.45 + l * .95))
        for fn in a.get('paintskin', []): im = fn(s, im, PM, m)
        full = img(im); s.skinrgb = im
        hide = np.zeros(B.N, bool)
        for it in [Item(i) for i in s.items()]: hide[it.hides] = 1
        if a.get('outfit') in ('donitz_monk_robe', 'ours_sorcerer_robe'): hide |= s.W[:, [s.ps['n'][b + q] for b in ('thigh_', 'calf_') for q in 'lr']].sum(1) > .5  # no knees through the cloth
        ok = ~hide[ids[F]].any(1) & ~(onhead[F].any(1) & ((B.uv[F, 0] > .27) & (B.uv[F, 0] < .45) & (B.uv[F, 1] > .6) & (B.uv[F, 1] < .86)).all(1)); head = onhead[F].any(1) & ok & (B.uv[F, 0].min(1) > .6); Nn = normals(s.Q, ids[F]); s.Nq = Nn
        for sel, sz in ((head, 1050), (ok & ~head, 560)):
            f = F[sel]
            if not len(f): continue
            u, inv = np.unique(f, return_inverse=True); uv = B.uv[u]; lo, hi = uv.min(0), uv.max(0); q = max((hi - lo)); box = tuple((np.array([lo[0], lo[1], hi[0], hi[1]]) * S).astype(int)); cr = full.crop(box); cr = cr.resize((max(4, int(cr.width * sz / max(cr.size))), max(4, int(cr.height * sz / max(cr.size)))), Image.LANCZOS)
            s.f.add(s.Q[ids[u]], inv.reshape(-1, 3), (uv - lo) / (hi - lo), cr, Nn[ids[u]], -.3)  # below zero: skin
    def items(s): a = s.a; return [i for i in ([a.get('outfit')] if a.get('outfit') else [a.get('top'), a.get('bottom')]) + [a.get('shoes', 'shoes02'), a.get('hairitem'), a.get('hatitem')] if i]
    def skirt(s, W, v):  # long robes: cloth between the legs follows both, and the hem follows the shins instead of the feet
        n = s.ps['n']; W = W.copy()
        for q in 'lr': W[:, n['calf_' + q]] += W[:, n['foot_' + q]] + W[:, n['ball_' + q]]; W[:, [n['foot_' + q], n['ball_' + q]]] = 0
        k = smooth(-.13, .13, v[:, 0])
        for b in ('thigh_', 'calf_'): t = W[:, n[b + 'l']] + W[:, n[b + 'r']]; W[:, n[b + 'l']] = t * k; W[:, n[b + 'r']] = t * (1 - k)
        return W
    def settle(s, Q, F, W):  # smooths the part of a robe that lies over the legs
        n = s.ps['n']; k = np.clip(W[:, [n[b + q] for b in ('thigh_', 'calf_') for q in 'lr']].sum(1), 0, 1)[:, None] * .5; Q = Q.copy()
        e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); u, c = np.unique(e, axis=0, return_counts=True); k[np.unique(u[c == 1])] = 0  # the hem stays where it is
        for _ in range(5):
            A_ = np.zeros_like(Q); c = np.zeros(len(Q))
            for x, y in ((0, 1), (1, 2), (2, 0)):
                for p, q in ((x, y), (y, x)): np.add.at(A_, F[:, p], Q[F[:, q]]); np.add.at(c, F[:, p], 1)
            Q = Q * (1 - k) + A_ / np.maximum(c, 1)[:, None] * k
        return Q
    def wear(s, id, im, spec=.08, size=256, inflate=0, drop=None, move=None):
        it = Item(id); V = it.fit(s.P); 
        if inflate: V = V + normals(V, it.src[it.idx]) * inflate * 10
        if move is not None: V = move(V)
        W = it.skin(BASE); W = s.skirt(W, V / 10 - s.o) if id in ('donitz_monk_robe', 'ours_sorcerer_robe') else W; Q = apply(s.ps, V, W); F = it.idx; long = id in ('donitz_monk_robe', 'ours_sorcerer_robe'); Q = s.settle(Q, it.src[F], W) if long else Q; f = F if drop is None else F[~drop(V[it.src] / 10 - s.o)[F].any(1)]
        lo, hi = it.uv[f].reshape(-1, 2).min(0), it.uv[f].reshape(-1, 2).max(0); lo, hi = np.clip(lo, 0, 1), np.clip(hi, 0, 1); im = im.crop((int(lo[0] * im.width), int(lo[1] * im.height), int(np.ceil(hi[0] * im.width)), int(np.ceil(hi[1] * im.height)))); im = im.resize((size, max(8, int(size * im.height / im.width))) if im.width >= im.height else (max(8, int(size * im.width / im.height)), size), Image.LANCZOS)
        if long:  # the cloth folds over itself, so each side gets its own layer and its own light
            N = normals(Q, it.src[f])[it.src]
            for d, g in ((.0015, f), (-.0015, f[:, ::-1])): s.f.add(Q[it.src] + N * d, g, (it.uv - lo) / (hi - lo), im, N * np.sign(d), spec, two=True)
            return it, V
        s.f.add(Q[it.src], f, (it.uv - lo) / (hi - lo), im, normals(Q, it.src[f])[it.src], spec(V[it.src] / 10 - s.o) if callable(spec) else spec, two=True); return it, V

    # --- clothes: the garment's own folds and stitching, repainted by position
    def dress(s):
        a = s.a; n = s.ps['lm']; lm = dict(sh=n['upperarm_l'][0], el=n['lowerarm_l'][0], wr=n['hand_l'][0], neck=n['neck_01'][0], knee=n['calf_l'][0]); s.lm = lm
        for slot, id in (('outfit', a.get('outfit')), ('top', a.get('top') if not a.get('outfit') else None), ('bottom', a.get('bottom') if not a.get('outfit') else None), ('shoes', a.get('shoes', 'shoes02'))):
            if not id: continue
            it = Item(id); S = 1280 if slot != 'shoes' else 512; V = it.fit(s.P); vp = V[it.src] / 10 - s.o; PM, m = posmap(np.column_stack([vp, normals(V, it.src[it.idx])[it.src]]), np.clip(it.uv, 0, 1), it.idx, S)
            T = np.asarray(tex(it.info['texture'], S).convert('RGBA').resize((S, S)), float) / 255; l = T[..., :3].mean(-1); from scipy.ndimage import gaussian_filter as gf, distance_transform_edt as edt
            i = edt(~m, return_distances=False, return_indices=True); l = l[i[0], i[1]]; mm = gf(m.astype(float), 25) + 1e-3; loc = gf(l * m, 25) / mm; l = np.clip(.5 + (l - loc) * 1.6, .1, 1.1) * 2  # folds only, evenly lit
            x, y, z, nz = PM[..., 0], PM[..., 1], PM[..., 2], PM[..., 5]; sh, el, wr = lm['sh'], lm['el'], lm['wr']; ax = np.abs(x); arm = ax - sh[0] * .92; L1 = np.linalg.norm(el - sh); q = np.stack([ax, y, z], -1); t1 = (q - sh) @ unit(el - sh) / L1; t2 = 1 + (q - el) @ unit(wr - el) / np.linalg.norm(wr - el); t = np.where(t1 > 1, t2, t1); isarm = (ax > sh[0] * .95) & (y > -.12 if slot != 'bottom' else False)
            t = np.where(isarm, t, -1); C = dict(x=x, y=y, z=z, ax=ax, front=nz > 0, nx=PM[..., 3], ny=PM[..., 4], nz=nz, t=t, arm=isarm, n=noise(S, 90, s.f.r), n2=noise(S, 300, s.f.r), S=S, lm=lm, waist=-.0)
            if slot == 'outfit': top = y > a.get('waist', .02); top |= isarm; u = s.paint(a['tc'], C); d = s.paint(a['bc_'], C); c = np.where(top[..., None], u, d)
            else: c = s.paint(a[{'top': 'tc', 'bottom': 'bc_', 'shoes': 'sc'}[slot]] if slot != 'shoes' or 'sc' in a and a['sc'] != 'keep' else '#e8e8ea', C)
            if slot == 'shoes': c = np.where((y < y[m].min() + .022)[..., None], hexc(a.get('sole', '#f2f2f2')), c)
            k = a.get('folds', {}).get(slot, .35 if slot == 'shoes' else .8); im = T[..., :3] if slot == 'shoes' and a.get('sc') == 'keep' else c * (1 - k + k * l[..., None]); alpha = np.ones((S, S))
            s.wear(id, img(np.dstack([im, alpha])), (lambda v: np.where((v[:, 1] > a.get('waist', .02)) | (np.abs(v[:, 0]) > sh[0]), a['shine'], .1)) if slot == 'outfit' and 'shine' in a else a.get('spec', {}).get(slot, .08), 900 if slot == 'outfit' else 700 if slot == 'top' else 520 if slot == 'bottom' else 300, {'top': .011, 'outfit': .003, 'bottom': .002}.get(slot, 0), drop=(lambda v: v[:, 1] < a['hem']) if slot in ('outfit', 'bottom') and 'hem' in a else (lambda v: v[:, 1] > .0) if slot == 'bottom' and a.get('top') == 'toigo_fisherman_sweater' else None)
    def paint(s, p, C):
        if callable(p): return p(C)
        return np.ones((C['S'], C['S'], 3)) * hexc(p)
    def brows(s):
        a = s.a; r = lambda im, c, k=.85: (lambda x: img(np.dstack([hexc(c) * np.clip((x[..., :3].mean(-1, keepdims=True) / max(.05, x[..., :3][x[..., 3] > .5].mean())) ** k, .3, 2), x[..., 3]])))(np.asarray(im, float) / 255)
        s.recolor = r; it = Item(a.get('brow', 'eyebrow001')); P0 = s.P; Nr = normals(P0, BASE.src[BASE.idx]); V = it.fit(P0); n = (Nr[it.refs] * it.w[..., None]).sum(1); n /= np.linalg.norm(n, axis=1, keepdims=True); up = np.array([0, 1, 0]) - n * n[:, 1:2]; up /= np.linalg.norm(up, axis=1, keepdims=True); V = V + up * a.get('bh', .8) / 10 * 1 + n * .01; Q = apply(s.ps, V, it.skin(BASE)); lo, hi = it.uv.min(0), it.uv.max(0)
        T = r(tex(it.info['texture'], 512), a.get('browc', a['hc'])); T = T.crop((int(lo[0] * 512), int(lo[1] * 512), int(hi[0] * 512) + 1, int(hi[1] * 512) + 1)); T.thumbnail((320, 320)); s.f.add(Q[it.src], it.idx, (it.uv - lo) / (hi - lo), T, normals(Q, it.src[it.idx])[it.src], .05)
        for id, im, sz, sp in (('low-poly', dim(tex(BASE.index['eyeColors'][a.get('eyes', 'brown')], 512), a.get('eyedark', 1)), 260, .9), ('eyelashes01', tex(J('items/eyelashes01.json')['texture'], 256), 128, 0), ('teeth_front', tex(J('items/teeth_front.json')['texture'], 128), 64, .4)): s.wear(id, im, sp, sz)
