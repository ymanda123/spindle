"""Hair, hats, glasses, jewellery and props, all modelled here."""
from looks import *

def mask_uv(n, lo=.1, hi=.95): return np.linspace(lo, hi, n)
class Dressed(Look):
    def __init__(s, a, seed):
        super().__init__(a, seed); h = s.hd; s.skull = s.Q[h]; s.neckp = s.bone('neck_01')[0]
        for k, v in a.get('hair', []): getattr(s, 'h_' + k)(**v)
        for k, v in a.get('extra', []): getattr(s, 'x_' + k)(**v)
    # --- hair
    def strands(s, n, sel, seed=0):
        """Evenly spread points on the scalp with their normals, in face units and world."""
        F = BASE.src[BASE.idx]; F = F[np.isin(F, s.hd).all(1)]; P = s.un(s.Q); c = P[F].mean(1); hat = any(k in ('cap', 'beanie', 'cowboy', 'fedora', 'bucket', 'durag', 'phones_') for k, _ in s.a.get('extra', [])); F = F[(s.scalp(c) > .5) & sel(c) & ((c[:, 1] < s.g('hatline', .22) - .25 * (c[:, 2] > .1)) | (not hat))]; A_ = s.Q[F]; ar = np.linalg.norm(np.cross(A_[:, 1] - A_[:, 0], A_[:, 2] - A_[:, 0]), axis=1); r = np.random.default_rng(seed + 5); i = r.choice(len(F), n * 8, p=ar / ar.sum()); u = r.random((n * 8, 2)); u[u.sum(1) > 1] = 1 - u[u.sum(1) > 1]
        X = A_[i, 0] + u[:, :1] * (A_[i, 1] - A_[i, 0]) + u[:, 1:] * (A_[i, 2] - A_[i, 0]); keep = [0]; d = np.linalg.norm(X - X[0], axis=1)
        for _ in range(n - 1): k = int(d.argmax()); keep.append(k); d = np.minimum(d, np.linalg.norm(X - X[k], axis=1))
        N = s.Nq[F[i[keep]]].mean(1); return X[keep], N / np.linalg.norm(N, axis=1, keepdims=True)
    def fall(s, p, d, L, n=9, g=.35, off=.012, curl=0, ph=0, body=True, free=0):
        """A strand that leaves the scalp in direction d, drops and slides over the head and shoulders."""
        st = L / (n - 1); p = np.array(p, float); d = unit(d); out = [p.copy()]; e1 = unit(np.cross(d, [.3, .2, 1]))
        for i in range(n - 1):
            d = unit(d + np.array([0, -1, 0]) * g * (1 if i >= free else 0)); q = p + d * st
            u = s.un(q); e = np.array([1 + off / s.h[0], 1.02 + off / s.h[1], 1 + off / s.h[2]]); uu = u * [1.06, 1, 1.02]; uu[2] *= 1; k = np.linalg.norm(uu / e)
            if k < 1 and u[1] > -.75: q = s.head(u / max(k, .3))
            if body:
                t = s.neckp; rel = q - t; k = np.linalg.norm(rel / [.075, 10, .075])
                if k < 1 and rel[1] > -.05: q[[0, 2]] = t[[0, 2]] + rel[[0, 2]] / max(k, .2)
                sh = s.neckp + [0, -.17, -.02]; rel = q - sh; k = np.linalg.norm(rel / [.235, .175, .15]); 
                if k < 1: q = sh + rel / max(k, .3)
                ch = s.neckp + [0, -.33, .0]; rel = q - ch; k = np.linalg.norm(rel / [.19, .30, .165])
                if k < 1: q = ch + rel / max(k, .3)
            d = unit(q - p); p = q; out.append(p.copy())
        out = np.array(out)
        if curl:
            t = np.linspace(0, 1, n); a = ph + t * L * curl['turns'] * 2 * np.pi; out = out + (np.cos(a)[:, None] * e1 + np.sin(a)[:, None] * np.cross(e1, [0, 1, 0])) * curl['r'] * np.minimum(1, t * 4)[:, None]
        return out
    def hairtile(s, c, tip=None, S=48): return s.f.tile(c, S, streak=.34, tip=tip)
    def h_locs(s, n=70, L=(.2, .3), r=.0085, c=None, tip=None, lift=.35, g=.4, tied=False, sel=None, mix=None, face=.2, sides=6, bump=.12, flat=1., curl=0, pts=10, off=.012):
        c = c or s.a['hc']; T = [s.hairtile(c, tip)] + [s.hairtile(m, tip) for m in (mix or [])]; X, N = s.strands(n, sel or (lambda p: p[..., 1] > -9)); R = s.f.r
        for i, (p, d) in enumerate(zip(X, N)):
            u = s.un(p); out = unit([np.sign(u[0]) * (.4 + .6 * abs(u[0])), .0, -.45 + .2 * u[2]]); d = unit(d * lift + out * (1 - lift) + [0, .05, 0]); l = R.uniform(*L)
            if u[2] > .35 and abs(u[0]) < .75: d = unit(d + [np.sign(u[0] or 1) * face * 3, .25, -.9])
            q = s.fall(p - d * .004, d, l, pts, g * R.uniform(.8, 1.2), off + r * R.uniform(.6, 2.2), curl, R.uniform(0, 6.3)); rr = r * R.uniform(.85, 1.15) * (1 + bump * np.sin(np.arange(12) * 2.1 + i)); rr[-1] *= .55
            s.f.tube(q, rr, T[i % len(T)], sides, flat, .14)
    def h_shell(s, th=.006, c=None, tip=None, flow=(0, .55, -.75), size=256, spec=.3, sel=None, rough=.0):
        """Hair combed close to the head; the strands run towards `flow` (face units)."""
        B = BASE; ids = B.src; F = B.idx; P = s.un(s.Q); a = np.zeros(B.N, bool); a[s.hd] = 1; f = F[a[ids[F]].all(1)]; m = s.scalp(P); m = m * (sel(P) if sel else 1); f = f[m[ids[f]].max(1) > .02]; u, inv = np.unique(ids[f], return_inverse=True); V = s.Q[u] + s.Nq[u] * (th * smooth(0, .8, m[u])[:, None] - .0015)
        fl = np.array(flow); d = P[u] - fl; d = unit_rows(d - fl * 0); w = unit(fl); e = unit(np.cross(w, [1, 0, .01])); q = np.cross(w, e); ang = np.arctan2(P[u] @ q, P[u] @ e); R = np.arccos(np.clip((unit_rows(P[u]) @ w), -1, 1)); UV = np.stack([.5 + .49 * R / np.pi * np.cos(ang), .5 + .49 * R / np.pi * np.sin(ang)], 1)
        S = size; yy, xx = np.mgrid[0:S, 0:S] / S - .5; an = np.arctan2(yy, xx); rad = np.hypot(xx, yy); base = hexc(c or s.a['hc']); g = np.random.default_rng(4); t = np.interp((an + np.pi) / 2 / np.pi * 360, np.arange(361), np.convolve(np.r_[g.random(361)], [.25, .5, .25], 'same')); t2 = np.interp((an + np.pi) / 2 / np.pi * 110, np.arange(111), g.random(111)); col = base * (.5 + .55 * t + .3 * t2)[..., None]
        if tip: k = smooth(.12, .4, rad)[..., None]; col = col * (1 - k) + hexc(tip) * (.6 + .6 * t)[..., None] * k
        f2 = inv.reshape(-1, 3); s.f.add(V, f2, UV, img(col), normals(V, f2), spec, two=True)
    def h_pony(s, at=(0, .95, -.55), n=46, L=(.16, .24), r=.011, up=.9, spread=.55, c=None, tip=None, g=.25, back=.5, tie='#d8a8c0', curl=0, flat=.35):
        T = [s.hairtile(c or s.a['hc'], tip), s.hairtile(c or s.a['hc'], tip)]; o = s.head(np.array(at)); ax = unit(s.hR @ np.array([0, up, -back])); R = s.f.r; e = unit(np.cross(ax, [1, 0, 0])); k = np.cross(ax, e); s.f.torus(o + ax * .012, .021, .009, s.f.tile(tie), np.stack([e, k, ax], 1), 14, 6, .2); s.f.tube([o - ax * .02, o + ax * .02], .02, T[0], 10)
        for i in range(n):
            a = i * 2.4; q = np.sqrt((i + .5) / n); d = unit(ax + (e * np.cos(a) + k * np.sin(a)) * q * spread); s.f.tube(s.fall(o + ax * .014 + (e * np.cos(a) + k * np.sin(a)) * q * .015, d, R.uniform(*L), 11, g, .015, curl, a, free=1), [r * .7, r * 1.3, r * 1.2, r * .9, r * .25], T[i % 2], 6, flat, .28)
    def h_bun(s, at=(0, 1.1, -.35), r=.05, n=60, th=.011, c=None, loose=.35, L=.16, tip=None):
        T = s.hairtile(c or s.a['hc'], tip); o = s.head(np.array(at)); R = s.f.r; s.f.ball(o, r * .8, T, 8, .1)
        for i in range(n):
            d = unit(R.normal(size=3) + [0, .3, 0]); t = unit(np.cross(d, R.normal(size=3))); m = 9; a = np.linspace(0, L / r, m); rr = r * (1 + loose * R.uniform(-.3, 1) * np.linspace(.2, 1, m)); s.f.tube(np.array([o + (d * np.cos(x) + t * np.sin(x)) * q for x, q in zip(a, rr)]), [th * .6, th, th, th * .4], T, 5, 1, .12)
    def h_front(s, L=.2, r=.012, c=None, tip=None, x=.42, at=.72, n=3, curl=0, out=1.):  # strands framing the face
        T = s.hairtile(c or s.a['hc'], tip)
        for q in (-1, 1):
            for i in range(n):
                p = s.head([q * (x * .4 + i * .07), at + .12 - i * .02, .72 - i * .05]); s.f.tube(s.fall(p, unit([q * (.75 + i * .2) * out, -.25, .5]), L * (1 - i * .12), 12, .30, .010 + i * .003, curl, i + q), [r * .5, r, r * 1.1, r * .9, r * .2], T, 6, .35, .28)
    def h_long(s, n=90, L=(.36, .46), r=.02, c=None, tip=None, part=0., curl=0, g=.45, spec=.3, flat=.16, vol=.014, mix=None, back=-.3):
        """Long loose hair in flat locks, parted at `part`."""
        hat = any(k in ('cap', 'beanie', 'cowboy', 'fedora', 'bucket') for k, _ in s.a.get('extra', [])); R = s.f.r
        if not hat: s.h_shell(.009, c, None, (part, .95, .30), spec=spec)
        T = [s.hairtile(c or s.a['hc'], tip, 64)] + [s.hairtile(m, tip, 64) for m in mix or []]; X, N = s.strands(int(n * 1.7), lambda p: (p[..., 1] > -.5) & ((np.abs(p[..., 0] - part) > .42) | (p[..., 2] < -.3)) & (p[..., 1] < .75))
        for i, (p, d) in enumerate(zip(X, N)):
            u = s.un(p); q = np.array([(u[0] - part) * .55, -1.1, (u[2] - .1) * .35 + back * .3]); q = unit(q - d * (q @ d) * .85); l = R.uniform(*L) - .06 * max(0, .4 - u[1]) ; s.f.tube(s.fall(p + d * .002, q, l, 13, g, vol * .5 * R.uniform(.5, 1.5), curl, R.uniform(0, 6)), [r * .6, r, r * 1.1, r, r * .8, r * .15], T[i % len(T)], 6, flat, spec)
    def h_item(s, id, c=None, tip=None, inflate=0, size=400):  # a MakeHuman haircut, recoloured
        im = tex(J(f'items/{id}.json')['texture'], 512); s.wear(id, s.recolor(im, c or s.a['hc']), .2, size, inflate)
    def h_puffs(s, n=2, r=.055, x=.75, y=.85, z=-.15, c=None):
        for q in ([-1, 1] if n == 2 else [0]): s.h_bun((q * x, y, z), r, 70, .008, c, .25, .12)
    def h_afro(s, r=.055, n=420, th=.0075, c=None, L=.07):
        s.h_locs(n, (L * .8, L * 1.2), th, c, None, .95, .02, curl=dict(turns=16, r=.006), pts=7, sides=4, face=0, off=.004)
    def h_braids(s, n=2, L=.42, r=.017, c=None, tip=None, x=.8, z=-.3, y=-.3):  # thick plaits
        s.h_shell(.007, c, None, (0, .9, -.1)); T = s.hairtile(c or s.a['hc'], tip)
        for q in ([-1, 1] if n == 2 else [0]):
            P = s.fall(s.head([q * x, y, z]), unit([q * .5, -.6, .35 if n == 2 else -.4]), L, 16, .4, .02)
            for k in range(3): a = np.linspace(0, L * 60, 48); C = np.stack([np.interp(np.linspace(0, 15, 48), np.arange(16), P[:, j]) for j in range(3)], 1); s.f.tube(C + np.stack([np.sin(a + k * 2.094) * r * .75, 0 * a, np.sin(2 * (a + k * 2.094)) * r * .4], 1), [r * .7, r * .7, r * .65, r * .3], T, 6, 1, .2)
            s.f.tube([P[-1], P[-1] + [0, -.035, 0]], [r * .6, r, r * .3], T, 6)
    # --- on the head
    def cap_shell(s, th, line, im, spec=.08, sel=None, uv=None):
        old = s.a.get('line'); s.a['line'] = line; B = BASE; P = s.un(s.Q); a = np.zeros(B.N, bool); a[s.hd] = 1; f = B.src[B.idx]; f = f[a[f].all(1)]; m = s.scalp(P) if sel is None else sel(P); f = f[m[f].max(1) > .02]; u, inv = np.unique(f, return_inverse=True); f = inv.reshape(-1, 3); e = np.maximum(np.linalg.norm(P[u], axis=1), .01); V = s.Q[u] + s.Nq[u] * (th * smooth(0, .3, m[u]) - .001)[:, None]
        for _ in range(3):  # iron out ears and creases
            A_ = np.zeros_like(V); c = np.zeros(len(V))
            for x, y in ((0, 1), (1, 2), (2, 0)): np.add.at(A_, f[:, x], V[f[:, y]]); np.add.at(c, f[:, x], 1)
            V = V * .5 + A_ / c[:, None] * .5
        V = V + normals(V, f) * th * .25; q = P[u]; UV = np.stack([.5 + .16 * np.arctan2(q[:, 0], q[:, 2]), .5 - .4 * q[:, 1]], 1) if uv is None else uv(q); s.f.add(V, f, np.clip(UV, 0, 1), im, normals(V, f), spec, two=True)
        s.a['line'] = old if old else s.a.pop('line') and [-.75, -.62, -.12, .30, .46, .56, .62]
    def x_beanie(s, c='#222222', cuff=True):
        im = s.f.tile(c, 64); y = np.arange(64); a = np.asarray(im, float) / 255 * (.8 + .25 * (np.sin(y * np.pi / 2) > 0))[None, :, None]; im = img(a); s.cap_shell(.022, [-.35, -.3, .0, .2, .3, .36, .4], im)
        if cuff: s.band([-.12, .34], .014, im, .017)
    def band(s, yz, th, im, r, spec=.06, flat=1.6):  # a ring round the head: height at the back and front
        p = []; 
        for t in np.linspace(0, 2 * np.pi, 33): z = np.cos(t); x = np.sin(t); y = yz[0] + (yz[1] - yz[0]) * (z + 1) / 2; k = np.sqrt(max(.2, 1 - max(0, y) ** 2 * .5)); p.append(s.head([x * k * 1.0, y, z * k * .97]) + s.hR @ np.array([x, 0, z]) * th * .6)
        s.f.tube(p, r, im, 8, .5, spec, caps=False, up=s.hR @ np.array([0, 1., 0]), rep=1)
    def x_cap(s, c='#1a1a1c', back=False, brim=None, flat=False, logo=None):
        im = s.f.tile(c, 64, vary=.08); s.cap_shell(.017, [-.05, 0, .12, .28, .36, .42, .45], im); d = -1 if back else 1; T = s.f.tile(brim or c, 32, vary=.06); V, F, UV = [], [], []; n = 13
        for k, th in enumerate((0, -.008)):
            for i, r in enumerate((0, .5, 1)):
                for j in range(n): a = (j / (n - 1) - .5) * 2.3; x = np.sin(a); L = .075 * r * np.cos(a * .62) ** .6; V.append(s.head([x * .93, (.30 if not back else -.02) - (0 if flat else .22 * x * x * (r * .6 + .4)) - .10 * r, d * np.cos(a) * .98]) + s.hR @ np.array([x * .3 * r * .06, th, d * (L + .012)])); UV.append([j / (n - 1), r])
        w = n
        for k in range(2):
            for i in range(2):
                for j in range(n - 1): b = k * 3 * w + i * w + j; F += [[b, b + 1, b + w], [b + 1, b + w + 1, b + w]]
        for j in range(n - 1): b = 2 * w + j; e = 5 * w + j; F += [[b, b + 1, e], [b + 1, e + 1, e]]
        s.f.add(V, F, UV, T, None, .1, two=True); s.f.ball(s.head([0, 1.1, -.02]), .007, T, 5)
    def x_cowboy(s, c='#e9dfca', bandc='#5a4632', w=.105):
        im = s.f.tile(c, 48, vary=.05); V, F, UV = [], [], []; n = 40; prof = [(1.0, .02, 0), (1.02, .30, 0), (.93, .75, 0), (.62, .95, 0), (.0, .84, 0)]; rows = [(1 + .25 * i, 0, i / 4) for i in range(4, -1, -1)]
        for r, h, q in rows + prof:
            for j in range(n + 1): t = j / n * 2 * np.pi; x, z = np.sin(t), np.cos(t); out = (r - 1) if h == 0 else 0; k = r if h else 1; curl = .055 * (out ** 1.6) * abs(x) ** 2.2 - .018 * out * abs(z); dent = -.035 * np.exp(-(x * r / .35) ** 2) * (h > .7) ; V.append(s.head([x * k * 1.05, .40, z * k * 1.0]) + s.hR @ np.array([x * out * w, h * .125 + curl + dent + .0, z * out * w * 1.15])); UV.append([(j / n * 4) % 1 if 0 else j / n, q if h == 0 else h])
        m = n + 1
        for i in range(len(rows) + len(prof) - 1):
            for j in range(n): b = i * m + j; F += [[b, b + 1, b + m], [b + 1, b + m + 1, b + m]]
        s.f.add(V, F, UV, im, None, .1, two=True); s.f.tube([s.head([np.sin(t) * 1.07, .42, np.cos(t) * 1.02]) + s.hR @ np.array([0, .012, 0]) for t in np.linspace(0, 2 * np.pi, 33)], .009, s.f.tile(bandc), 6, 1, .4, caps=False)
    def x_fedora(s, c='#17171b', bandc='#55524f', tip=.10, side=.10, up=0, size=1.06):  # MakeHuman's fedora, tipped over the brow
        it = Item('fedora01'); V = it.fit(s.P) / 10; o = s.c.copy(); S = 384; x, y, z = (V - V.mean(0)).T; lo = np.percentile(V[:, 1], 25); PM, m = posmap(V[it.src], np.clip(it.uv, 0, 1), it.idx, S); l = np.asarray(tex(it.info['texture'], S).convert('L').resize((S, S)), float) / 255; l = l / l[m].mean()
        cy = V[np.hypot(x, z) < .06][:, 1]; r = np.hypot(PM[..., 0] - o[0], PM[..., 2] - o[2]); y0 = s.c[1] + s.h[1] * .50; s.hatinfo = (V.min(0), V.max(0), s.c, s.h)
        b = ((PM[..., 1] > y0) & (PM[..., 1] < y0 + .034) & (r < .118))[..., None]; im = np.where(b, hexc(bandc), hexc(c)) * (.65 + .35 * l[..., None]); s.hatim = img(im)
        M = rot((1, 0, 0), tip) @ rot((0, 0, 1), side); 
        def mv(v):  # wider brim, snapped down in front
            q = v / 10 - o; r = np.hypot(q[:, 0], q[:, 2] * .85); b = np.clip(r - .098, 0, None) * (q[:, 1] < s.h[1] * .62); q[:, [0, 2]] *= (1 + b * 3.2)[:, None]; q[:, 1] -= b * np.clip(q[:, 2] / (r + 1e-6), 0, 1) * 1.1; return ((q * size) @ M.T + o + [0, up, 0]) * 10
        s.wear('fedora01', img(im), .16, 384, move=mv)
    def x_collar(s, c='#b01a1c', h=.05, r=(.064, .078), gap=.55, spec=.5, ribs=9, tip=.12):  # a stand-up jacket collar, open at the front
        x, R = s.bone('neck_01'); S = 128; yy = np.mgrid[0:S, 0:S][0] / S; im = img(np.repeat((hexc(c) * (.62 + .55 * np.abs(np.sin(yy * np.pi * ribs)) ** .5)[..., None]), 1, 1)); V, F, UV = [], [], []; n = 36
        for k, (th, dh) in enumerate(((0, 0), (.006, 0))):
            for i, q in enumerate((0, .5, 1)):
                for j in range(n + 1): t = gap + (2 * np.pi - 2 * gap) * j / n; e = 1 - np.exp(-min(j, n - j) / 2.); rr = r[0] + (r[1] - r[0]) * q + th - .002 * q; V.append(x + R @ np.array([np.sin(t) * rr * 1.04, -.018 + h * q * (.75 + .25 * e) + .012 * (-np.cos(t)), np.cos(t) * rr * 1.05 + .004 + tip * 0])); UV.append([j / n, q])
        w = n + 1
        for k in range(2):
            for i in range(2):
                for j in range(n): b = (k * 3 + i) * w + j; F += [[b, b + 1, b + w], [b + 1, b + w + 1, b + w]]
        for j in range(n): b = 2 * w + j; e = 5 * w + j; F += [[b, b + 1, e], [b + 1, e + 1, e]]
        s.f.add(V, F, UV, im, None, spec, two=True)
    def x_curls(s, L=(.09, .15), r=.0027, n=7, c=None, spec=.45):  # loose wet curls falling over the forehead and temples
        T = s.hairtile(c or s.a['hc']); g = np.random.default_rng(8)
        for i in range(n):
            q = -1 if i % 2 else 1; k = i // 2; p = s.head([q * (.62 + .09 * (k % 4)), .36 - .02 * k, .74 - .14 * (k % 4)]); f = s.fall(p, unit([q * .5, -.5, .45]), g.uniform(*L), 26, .5, .008, dict(turns=38, r=.005), i * 1.7, body=False); s.f.tube(f, [r * .6, r, r * .8, r * .5, r * .12], T, 5, 1, spec)
    def x_bucket(s, c='#2a2a2e', c2=None):
        im = s.f.tile(c, 48, vary=.12); V, F, UV = [], [], []; n = 36
        for q, (r, y) in enumerate([(1.42, .12), (1.08, .42), (.98, 1.02), (.88, 1.16), (0, 1.2)]):
            for j in range(n + 1): t = j / n * 2 * np.pi; V.append(s.head([np.sin(t) * r * 1.03, y, np.cos(t) * r * .98])); UV.append([j / n, q / 4])
        for i in range(4):
            for j in range(n): b = i * (n + 1) + j; F += [[b, b + 1, b + n + 1], [b + 1, b + n + 2, b + n + 1]]
        s.f.add(V, F, UV, im, None, .06, two=True)
    def x_durag(s, c='#111114'):
        s.cap_shell(.008, [-.6, -.5, -.02, .22, .32, .40, .44], s.f.tile(c, 48, streak=.12), .5); s.band([-.35, .38], .008, s.f.tile(c, 24), .012, .4)
        for q in (-1, 1): s.f.tube(s.fall(s.head([q * .1, -.3, -.98]), [q * .25, -.4, -.8], .2, 9, .4, .02), [.012, .02, .024], s.f.tile(c, 32, streak=.1), 6, .2, .4)
    def x_mask(s, c='#0c0c0e', holes=True, spec=.1, studs=None, slit=False, th=.007):  # balaclava
        def sel(P):
            e = lambda x: np.hypot((np.abs(P[:, 0]) - x) / .27, (P[:, 1] - .03) / .13); k = np.minimum(1, smooth(.9, 1.15, e(.36))); 
            if slit: k = np.where(P[:, 2] > .2, smooth(.13, .2, np.abs(P[:, 1] - .03)), 1)
            m = np.hypot(P[:, 0] / .30, (P[:, 1] + .56) / .12); return np.where(P[:, 2] > 0, np.minimum(k, smooth(.9, 1.15, m) if holes else 1), 1.)
        s.cap_shell(th, None, s.f.tile(c, 64, vary=.1), spec, sel)
        if studs:
            P = s.un(s.Q); ids = [i for i in s.hd if sel(P[i:i + 1])[0] > .9]; T = s.f.tile(studs)
            for i in s.f.r.choice(ids, 150, replace=False): s.f.ball(s.Q[i] + s.Nq[i] * th * 1.2, .0045, T, 3, .9)
    def x_shades(s, shape='square', frame='#0c0c0e', lens='#15151a', lens2=None, w=.32, h=.17, y=.05, metal=False, spec=.95, gem=None):
        Fm = s.f.tile(frame, gem and 16 or 8, vary=gem and .4 or 0); a = np.linspace(0, 1, 48)[:, None, None]; g = hexc(lens2 or lens) * (1 - a) + hexc(lens) * a; g = np.repeat(g, 48, 1); yy, xx = np.mgrid[0:48, 0:48] / 48; g = g + (.35 * np.exp(-((xx + yy - .62) / .07) ** 2) + .18 * np.exp(-((xx + yy - .85) / .04) ** 2))[..., None]; Lm = img(g); zf = s.un(s.skull)[:, 2]
        P = s.un(s.skull); br = P[(np.abs(P[:, 0]) < .12) & (P[:, 1] > .0) & (P[:, 1] < .22)][:, 2].max(); z0 = br + .06
        def pt(x, yv, dz=0): return s.head([x, y + yv, z0 + dz - .42 * abs(x) ** 2.2])
        for q in (-1, 1):
            pts = []; cx = .37; n = 28
            for t in np.linspace(0, 2 * np.pi, n + 1):
                c_, s_ = np.cos(t), np.sin(t)
                if shape == 'round': X, Y = c_ * w * .82, s_ * h * 1.55
                elif shape == 'cat': X, Y = np.sign(c_) * abs(c_) ** .7 * w, np.sign(s_) * abs(s_) ** .75 * h * (1 if s_ < 0 else 1.1) + .10 * max(0, c_) ** 2 * (s_ > -.3)
                elif shape == 'aviator': X, Y = np.sign(c_) * abs(c_) ** .75 * w * (1 if s_ > 0 else .82), np.sign(s_) * abs(s_) ** .75 * h * (1.0 if s_ > 0 else 1.7)
                elif shape == 'shield': X, Y = np.sign(c_) * abs(c_) ** .35 * (w * 1.24), np.sign(s_) * abs(s_) ** .35 * h
                else: X, Y = np.sign(c_) * abs(c_) ** .42 * w, np.sign(s_) * abs(s_) ** .42 * h
                pts.append((cx + X, Y))
            W3 = np.array([pt(q * X, Y) for X, Y in pts]); s.f.tube(W3, .0022 if metal else .0036, Fm, 6, 1, .7, caps=False); c3 = pt(q * cx, 0, .02); N = s.hR @ unit([q * .15, .05, 1]); n_ = len(W3); s.f.add(np.vstack([c3, W3]), [[0, i, i + 1] if q > 0 else [0, i + 1, i] for i in range(1, n_)], [[.5, .5]] + [[.5 + .48 * np.cos(t), .5 - .48 * np.sin(t)] for t in np.linspace(0, 2 * np.pi, n_)], Lm, np.repeat([N], n_ + 1, 0), spec)
            s.f.tube([pt(q * (cx + w), .05), s.head([q * .98, y + .05, .55]), s.head([q * 1.02, y + .02, .0])], .003 if metal else .005, Fm, 5, 1, .5)
        s.f.tube([pt(-.09, .06, .0), pt(0, .075, .02), pt(.09, .06, .0)], .0022 if metal else .004, Fm, 6, 1, .6)
    def x_phones(s, c='#e8e8ee', c2='#1a1a1e'):
        T, D = s.f.tile(c), s.f.tile(c2); s.f.tube([s.head([np.sin(t) * 1.17, -.02 + np.cos(t) * 1.14, -.05]) for t in np.linspace(-1.55, 1.55, 17)], .009, T, 6, 1.6, .5)
        for q in (-1, 1): M = np.stack([s.hR[:, 1], s.hR[:, 0] * q, s.hR[:, 2]], 1); s.f.ball(s.head([q * 1.1, -.03, -.03]), (.038, .02, .032), T, 9, .6, M); s.f.ball(s.head([q * 1.03, -.03, -.03]), (.04, .014, .034), D, 9, .1, M)
    def x_hoops(s, r=.022, c='#e8c060', drop=.018):
        for q in (-1, 1): s.f.torus(s.head([q * 1.03, -.36, -.08]) + [q * .004, -r, 0], r, .0022, s.f.tile(c), rot((0, 1, 0), np.pi / 2), 18, 5, .95)
    def x_studs(s, c='#e8f4ff'):
        for q in (-1, 1): s.f.ball(s.head([q * 1.03, -.3, -.02]) + [q * .003, 0, .004], .0055, s.f.tile(c, vary=.3), 4, 1)
    def x_crown(s, c='#e8c060', n=9): 
        for i in range(n): t = i / n * 2 * np.pi; p = s.head([np.sin(t) * .8, .72, np.cos(t) * .78]); s.f.tube([p, p + s.hR @ np.array([np.sin(t) * .015, .06 + .02 * (i % 2 == 0), np.cos(t) * .015])], [.008, .002], s.f.tile(c), 4, 1, .9)
        s.band([.70, .74], .004, s.f.tile(c), .008, .9)
    # --- round the neck and in the hands
    def x_chain(s, L=.30, r=.0055, c='#f0c860', pend=None, w=.085, y=-.02, ice=False, front=.13):
        o = s.neckp + [0, y, 0]; T = s.f.tile(c, 16, vary=.5 if ice else .2); n = int(L * 2 / (r * 1.9)); V, F, UV, N = [], [], [], []; pts = []
        for i in range(n):
            t = (i / (n - 1) - .5) * 2; x = w * np.sin(t * np.pi / 2) ** 1 if 1 else 0; yy = -L * .62 * (1 - abs(t) ** 1.7); z = -.03 + (front + .03) * np.cos(t * np.pi / 2) ** .6; pts.append(o + [x, yy, z])
        pts = np.array(pts); tr = s._tree(); 
        for i, p in enumerate(pts):
            h = tr.ray_cast(Vector((p[0], p[1], .8)), Vector((0, 0, -1)), 1.2) if p[2] > o[2] + .02 else (None,)
            if h[0] is not None and abs(h[0][2] - p[2]) < .14: pts[i, 2] = h[0][2] + r * .7
        k = np.convolve(np.r_[pts[0, 2], pts[0, 2], pts[:, 2], pts[-1, 2], pts[-1, 2]], np.ones(5) / 5, 'valid'); pts[:, 2] = np.maximum(pts[:, 2], k)
        for i, p in enumerate(pts): s.f.ball(p, r, T, 3, .95)
        if pend:
            m = pts[n // 2]; P_ = s.f.tile(pend.get('c', c), 16, vary=.5); k = pend.get('k', 'disc'); q = pend.get('s', .02); c3 = m + [0, -q - r, q * .35]
            if k == 'cross': s.f.box(c3 + [0, -q * .3, 0], (q * .45, q * 2.6, q * .4), P_, spec=.95); s.f.box(c3 + [0, q * .25, 0], (q * 1.6, q * .45, q * .4), P_, spec=.95)
            elif k == 'heart': s.f.ball(c3 + [-q * .4, q * .2, 0], (q * .55, q * .55, q * .3), P_, 6, .95, rot((0, 0, 1), .5)); s.f.ball(c3 + [q * .4, q * .2, 0], (q * .55, q * .55, q * .3), P_, 6, .95); s.f.ball(c3 + [0, -q * .25, 0], (q * .6, q * .7, q * .28), P_, 6, .95)
            else: s.f.ball(c3, (q, q, q * .3), P_, 7, .95)
    def _tree(s):
        if not hasattr(s, '_t'):
            V, F, b = [], [], 0
            for p in s.f.parts[:4]: V += [tuple(v) for v in p['V']]; F += [tuple(int(i) + b for i in f) for f in p['F']]; b = len(V)
            s._t = BVHTree.FromPolygons(V, F)
        return s._t
    def hand(s, q): x, r = s.bone('hand_' + q); m = s.bone('middle_01_' + q)[0]; i = s.bone('index_01_' + q)[0]; k = s.bone('pinky_01_' + q)[0]; d = unit(m - x); a = unit(i - k); n = np.cross(d, a); mid = s.bone('middle_02_' + q)[0]; n = n if n @ (mid - m) > 0 else -n; return m, d, a, n
    def x_mic(s, q='r', c='#17171a', head='#b8bcc4'):
        m, d, a, n = s.hand(q); o = m + n * .026 - d * .012; ax = a; mouth = s.head([0, -.5, 1.05]); ax = unit(ax * .6 + unit(mouth - o) * .7); s.f.tube([o - ax * .10, o + ax * .05, o + ax * .075], [.0125, .0145, .019], s.f.tile(c), 10, 1, .5); s.f.ball(o + ax * .092, .0245, s.f.tile(head, 32, vary=.5), 8, .7)
    def x_cash(s, n=13):
        a, b = s.hand('l'), s.hand('r'); o = (a[0] + b[0]) / 2 + [0, .0, .012]; im = bill()
        for i in range(n):
            t = (i / (n - 1) - .5) * 2.1; M = rot((1, 0, 0), -.18) @ rot((0, 0, 1), -t); c = o + M @ np.array([0, .085, 0]) + [0, 0, .0022 * (i - n / 2)]; w, h = .033, .078; V = [c + M @ np.array([x * w, y * h, .004 * (y > 0) * x]) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; N = M @ np.array([0, 0, 1.]); s.f.add(V, [[0, 1, 2], [0, 2, 3]], [[0, 1], [1, 1], [1, 0], [0, 0]] and [[1, 1], [1, 0], [0, 0], [0, 1]], im, np.repeat([N], 4, 0), .05)
    def x_rings(s, q='lr', c='#49c8c0', band='#d8dce4'):
        for h in q:
            for f in ('index', 'ring', 'middle')[:2]: p = s.bone(f + '_01_' + h)[0] * .45 + s.bone(f + '_02_' + h)[0] * .55; d = unit(s.bone(f + '_02_' + h)[0] - s.bone(f + '_01_' + h)[0]); m = s.hand(h)[3]; s.f.ball(p - m * .012, .0085, s.f.tile(c, vary=.4), 5, 1); e = unit(np.cross(d, m)); s.f.torus(p, .0105, .0022, s.f.tile(band), np.stack([e, m, d], 1), 12, 4, .9)
    def x_handheld(s, q='r'):
        m, d, a, n = s.hand(q); S = 96; im = Image.new('RGB', (S, S * 9 // 20), '#101014'); D = ImageDraw.Draw(im); D.rectangle((20, 4, 76, 39), fill='#ff7a1a'); D.ellipse((36, 10, 58, 32), fill='#2a1408'); D.ellipse((42, 14, 52, 24), fill='#ffd24a'); D.ellipse((5, 14, 15, 24), fill='#777780'); D.ellipse((81, 14, 91, 24), fill='#777780'); o = m + n * .02 + d * .045; f = unit(np.array([.12, .25, 1])); r = unit(np.cross([0, 1, 0], f)); M = np.stack([r, np.cross(f, r), f], 1); s.f.box(o + f * .012, (.15, .068, .014), im, M, .6, True)
    def x_camcorder(s, q='r', c='#15161a'):  # a small video camera with its screen folded out, no maker's name
        m, d, a, n = s.hand(q); f = unit([.10, .02, 1]); r = unit(np.cross([0, 1, 0], f)); u = np.cross(f, r); M = np.stack([r, u, f], 1); o = m + n * .034 + u * .018; T = s.f.tile(c, 32, vary=.08); K = s.f.tile('#c9ced6'); G = s.f.tile('#07080c')
        s.f.tube([o - f * .062, o - f * .058, o + f * .040, o + f * .046], [.024, .029, .031, .029], T, 20, 1.12, .55); s.f.tube([o + f * .044, o + f * .066, o + f * .068], [.027, .027, .024], K, 20, 1, .8); s.f.ball(o + f * .060, (.021, .021, .012), G, 10, .95, M); s.f.box(o + u * .030 - f * .012, (.026, .014, .060), T, M, .4)
        S = 96; yy, xx = np.mgrid[0:S, 0:S] / S; b = (np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy)) < .07)[..., None]; im = img(np.where(b, hexc('#15161a'), hexc('#20242c') * (1 + 1.2 * np.exp(-((xx + yy - .8) / .12) ** 2))[..., None])); h = o + r * .034; M2 = M @ rot((0, 1, 0), .25); s.f.box(h + M2[:, 0] * .046, (.084, .054, .009), im, M2, .6, True); s.f.ball(h, (.006, .026, .006), K, 6, .7, M); s.f.ball(o - r * .031 + u * .016 + f * .02, .004, s.f.tile('#e02a2a'), 5, .9)
        s.f.torus(o - r * .020, .040, .007, T, np.stack([f, u, r], 1), 18, 5, .15)
    def x_bed(s, w=.94, back=-.52, front=.86, h=.14, sheet='#bdbcc4', wood='#a98f70'):  # a small bed the figure rests on; the mattress top is under the hips
        hips = s.Q[(np.abs(s.Q[:, 0]) < .15) & (np.abs(s.Q[:, 2]) < .12)]; top = np.percentile(hips[:, 1], 1) + .018; g = np.random.default_rng(3); L = front - back; zc = (front + back) / 2; from scipy.ndimage import gaussian_filter as gf
        def cloth(S, k=.10, seed=1):
            r = np.random.default_rng(seed); a = gf(r.normal(size=(S, S)), (S / 60, S / 14)); b = gf(r.normal(size=(S, S)), (S / 16, S / 50)); a, b = a / a.std(), b / b.std(); return a, b, img(hexc(sheet) * (.93 + k * .40 * (a + b) + .02 * r.normal(size=(S, S)))[..., None])
        def pad(c, size, im, M=np.eye(3), n=40, p=5., bump=None, spec=.05):  # a rounded, slightly rumpled cushion
            a = np.linspace(0, np.pi, n // 2 + 1); b = np.linspace(0, 2 * np.pi, n * 2 + 1); A_, B_ = np.meshgrid(a, b, indexing='ij'); se = lambda x, q: np.sign(x) * np.abs(x) ** (2 / q); X = se(np.sin(A_), 3) * se(np.cos(B_), p); Z = se(np.sin(A_), 3) * se(np.sin(B_), p); Y = np.cos(A_); Y = np.sign(Y) * np.abs(Y) ** .55
            if bump is not None: Y = Y + bump(X, Z) * (Y > 0) * np.sin(A_)
            V = np.stack([X, Y, Z], -1).reshape(-1, 3) * np.array(size) / 2; k = n * 2 + 1; F = [[i * k + j + e for e in t] for i in range(n // 2) for j in range(n * 2) for t in ((0, 1, k), (1, k + 1, k))]; UV = np.stack([.5 + .48 * X, .5 + .48 * Z], -1).reshape(-1, 2); src = np.unique(np.round(V, 5), axis=0, return_inverse=True)[1].ravel(); s.f.add(V @ M.T + c, F, UV, im, normals(V, np.array(F), src) @ M.T, spec, two=True)
        r1, r2, im = cloth(640); look = lambda X, Z: (r1 + r2)[np.clip(((Z + 1) / 2 * 639).astype(int), 0, 639), np.clip(((X + 1) / 2 * 639).astype(int), 0, 639)] * .045
        W_ = s.f.tile(wood, 96, streak=.12); pad([0, top - h / 2, zc], (w, h, L), im, bump=look, n=72, p=11); s.f.box([0, top - h - .025, zc], (w + .04, .06, L + .04), W_); s.f.box([0, top + .06, back - .035], (w + .06, .46, .045), W_)
        for x in (-1, 1):
            for z in (back + .04, front - .04): s.f.tube([[x * (w / 2 - .05), top - h - .05, z], [x * (w / 2 - .05), top - h - .12, z]], [.026, .018], W_, 10)
        for x, z, t, y, k in ((-.25, back + .10, -1.12, .225, 5), (.25, back + .10, -1.12, .225, 6), (.02, back + .20, -.98, .215, 7)): pad([x, top + y, z], (.52, .17, .38), cloth(320, .06, k)[2], rot((0, 0, 1), .05 * np.sign(x - .01)) @ rot((1, 0, 0), -t), n=44, p=4, bump=lambda X, Z: .05 * np.sin(X * 5 + k) * np.cos(Z * 4))
        # A blanket from the waist down, resting on the legs and hanging over the sides.
        from scipy.ndimage import grey_dilation, zoom
        nx, nz = 121, 111; xs = np.linspace(-w / 2 - .035, w / 2 + .035, nx); zs = np.linspace(-.15, front + .03, nz); B = BASE.rig['bones']; leg = [i for i, b in enumerate(B) if b['name'].split('_')[0] in ('thigh', 'calf', 'foot', 'ball', 'pelvis', 'spine') and b['name'] not in ('spine_02', 'spine_03')]; q = s.Q[(s.W[:, leg].sum(1) > .5) & (s.Q[:, 1] < np.where(s.Q[:, 2] < .09, .13, .46))]; H = np.full((nz, nx), top + .012)
        i, j = np.round((q[:, 2] - zs[0]) / (zs[1] - zs[0])).astype(int), np.round((q[:, 0] - xs[0]) / (xs[1] - xs[0])).astype(int); k = (i >= 0) & (i < nz) & (j >= 0) & (j < nx); np.maximum.at(H, (i[k], j[k]), q[k, 1] + .022); H = grey_dilation(H, (7, 7))
        for _ in range(26): H = np.maximum(H, gf(H, 2.2, mode='nearest') - .0012)
        H = gf(H, 1.6, mode='nearest'); a, b, im = cloth(560, .10, 11); g2 = np.random.default_rng(21); rk = np.zeros((nz, nx)); X, Z = np.meshgrid(xs, zs)
        for _ in range(26):  # long soft creases fanning out from the knee
            t = g2.uniform(0, np.pi); c0 = g2.uniform(-1, 1) * .5, g2.uniform(0, front); u = (X - c0[0]) * np.cos(t) + (Z - c0[1]) * np.sin(t); v = -(X - c0[0]) * np.sin(t) + (Z - c0[1]) * np.cos(t); rk += g2.uniform(.004, .010) * np.exp(-(v / .016) ** 2 - (u / .17) ** 2)
        H = H + rk; over = np.clip((np.abs(X) - (w / 2 - .02)) / .055, 0, 1); end = np.clip((Z - (front - .02)) / .05, 0, 1); d = np.maximum(over, end); H = H * (1 - d ** 1.5) + (top - h - .015 + .012 * np.sin(Z * 38 + X * 30)) * d ** 1.5
        V = np.stack([X, H, Z], -1).reshape(-1, 3); F = [[r_ * nx + c_ + e for e in t] for r_ in range(nz - 1) for c_ in range(nx - 1) for t in ((0, nx, 1), (1, nx, nx + 1))]; UV = np.stack([(X - xs[0]) / (xs[-1] - xs[0]), (Z - zs[0]) / (zs[-1] - zs[0])], -1).reshape(-1, 2); s.f.add(V, F, UV, im, None, .04, two=True)
        s.f.tube(np.stack([xs, H[1] + .004, np.full(nx, zs[0] + .012)], 1)[::2], [.012, .021, .023, .021, .012], im, 10, 1, .04)
        s.bedtop = top
    def x_glove(s, q='r', c='#c9ccd6', th=.0028, cuff=.05):  # a sparkling glove over the hand and wrist
        B = BASE; hb = [i for i, b in enumerate(B.rig['bones']) if b['name'].endswith('_' + q) and b['name'].split('_')[0] in ('hand', 'index', 'middle', 'ring', 'pinky', 'thumb')]; w = s.W[:, hb].sum(1); x, a = s.bone('hand_' + q)[0], s.bone('lowerarm_' + q)[0]; d = (s.Q - x) @ unit(a - x); on = (w > .4) | ((d > -.03) & (d < cuff) & (np.linalg.norm(s.Q - x, axis=1) < .09)); f = B.src[B.idx]; f = f[on[f].all(1)]; u, inv = np.unique(f, return_inverse=True); f = inv.reshape(-1, 3)
        S = 96; g = np.random.default_rng(2); im = hexc(c) * (.55 + .75 * g.random((S, S, 1)) ** 1.6); im = np.where(g.random((S, S, 1)) > .93, 1, im); P = s.Q[u]; e = unit(np.cross(unit(a - x), [0, 0, 1])); UV = np.stack([(P @ e * 9) % 1, (P @ unit(a - x) * 9) % 1], 1); s.f.add(P + s.Nq[u] * th, f, UV, img(im), s.Nq[u], .8)
    # --- the three desert characters, our own designs
    def drape(s, top, r, c, h=.10, seed=0, band=None, n=72, rows=7, spec=.06):  # a folded cloth ring: shoulder wrap or cowl. top: height above the neck joint, r: (upper, lower) radius
        x, R = s.bone('neck_01'); S = 192; yy, xx = np.mgrid[0:S, 0:S] / S; g = np.random.default_rng(seed); im = hexc(c) * (.84 + .16 * noise(S, 90, g))[..., None] * (.80 + .28 * np.abs(np.sin(xx * np.pi * 22 + 2 * np.sin(yy * 5))) ** .6)[..., None]
        if band: im = np.where(((yy > .80) & (yy < .93))[..., None], hexc(band), im)
        V, F, UV = [], [], []
        for i in range(rows):
            q = i / (rows - 1)
            for j in range(n + 1):
                t = j / n * 2 * np.pi; w = .006 * np.sin(t * 9 + q * 3 + seed) + .004 * np.sin(t * 17 + q * 5); rr = r[0] + (r[1] - r[0]) * q ** .8 + w * (.3 + q); V.append(x + [np.sin(t) * rr * 1.45 if r[1] > .12 else np.sin(t) * rr, top - h * q ** 1.25 - .03 * np.cos(t) * q * (r[1] > .12), np.cos(t) * rr * 1.05 + .012]); UV.append([j / n, q])
        for i in range(rows - 1):
            for j in range(n): b = i * (n + 1) + j; F += [[b, b + n + 1, b + 1], [b + 1, b + n + 1, b + n + 2]]
        s.f.add(V, F, UV, img(im), None, spec, two=True)
    def x_wrap(s, c, band=None, h=.13, r=(.072, .155), top=.035, seed=1): s.drape(top, r, c, h, seed, band)
    def x_cowl(s, c, h=.06, seed=2): s.drape(.055, (.066, .088), c, h, seed); s.drape(.030, (.074, .098), c, h, seed + 3)
    def x_shards(s, c=('#8fe0d2', '#e9fff8', '#3fa79c'), metal='#c98552', n=15):  # a copper collar with long pieces of sea glass standing off it
        x, R = s.bone('neck_01'); M = s.f.tile(metal, 16, vary=.15); s.f.tube([x + [np.sin(t) * .118, .012 - .030 * np.cos(t), np.cos(t) * .108 + .014] for t in np.linspace(0, 2 * np.pi, 41)], .0062, M, 8, 1, .9, caps=False); T = [s.f.tile(k, 24, vary=.2) for k in c]
        for i in range(n):
            t = (i / (n - 1) - .5) * 4.6; L = .055 + .045 * np.cos(t / 2) ** 2 + .012 * (i % 3); o = x + [np.sin(t) * .118, .012 - .030 * np.cos(t), np.cos(t) * .108 + .014]; d = unit([np.sin(t) * .75, -.75, np.cos(t) * .62]); s.f.tube([o, o + d * L * .3, o + d * L], [.006, .0125, .001], T[i % 3], 5, .45, .95)
    def x_sash(s, col, c2):  # a striped cloth belt round the waist
        A, R = s.bone('spine_01'); q = s.Q; l = (q - A) @ R; torso = s.W[:, [s.ps['n'][k] for k in ('pelvis', 'spine_01', 'spine_02', 'spine_03')]].sum(1) > .6; l = l[torso & (np.abs(l[:, 1] - .03) < .03)]; c = (l.max(0) + l.min(0)) / 2; h = (l.max(0) - l.min(0)) / 2 + .020; S = 32
        im = img(np.where((np.arange(S) % 8 < 3)[:, None, None], hexc(c2), hexc(col)) * np.ones((1, S, 1))); n = 48; V, F, UV = [], [], []
        for i, (y, b) in enumerate(((-.034, 0), (-.030, .009), (0, .013), (.030, .009), (.034, 0))):
            for j in range(n + 1): t = j / n * 2 * np.pi; V.append(A + R @ np.array([c[0] + np.sin(t) * (h[0] + b), .03 + y + .004 * np.sin(3 * t), c[2] + np.cos(t) * (h[2] + b)])); UV.append([j / n, i / 4])
        for i in range(4):
            for j in range(n): b = i * (n + 1) + j; F += [[b, b + 1, b + n + 1], [b + 1, b + n + 2, b + n + 1]]
        s.f.add(V, F, UV, im, None, .08, two=True)
    def x_sails(s, c='#f2b33d', c2='#e4572e', wood='#6b4a2f'):  # two folded kite sails on a back frame
        x, R = s.bone('spine_03'); o = x + [0, .02, -.135]; W_ = s.f.tile(wood, 24, streak=.12); S = 128; yy, xx = np.mgrid[0:S, 0:S] / S; im = img(np.where(((yy * 5 + xx * .8) % 1 < .32)[..., None], hexc(c2), hexc(c)) * (.90 + .12 * np.sin(xx * 30))[..., None]); s.f.box(o, (.15, .17, .035), W_, spec=.2)
        for q in (-1, 1):
            a = o + [q * .05, -.08, -.02]; tip = o + [q * .36, .50, -.10]; low = o + [q * .33, .03, -.15]; n = 10; V, F, UV = [], [], []
            for i in range(n + 1):
                for j in range(n + 1): u, v = i / n, j / n; p = a * (1 - u) + (low * (1 - v) + tip * v) * u; V.append(p + np.array([0, -.02 * np.sin(np.pi * v) * u, -.05 * np.sin(np.pi * v) * u])); UV.append([u, v])
            for i in range(n):
                for j in range(n): b = i * (n + 1) + j; F += [[b, b + 1, b + n + 1], [b + 1, b + n + 2, b + n + 1]]
            s.f.add(V, F, UV, im, None, .1, two=True); s.f.tube([a, tip], [.008, .004], W_, 7); s.f.tube([a, low], [.007, .004], W_, 7); s.f.ball(tip, .010, s.f.tile('#d9a441'), 6, .9)
    def x_lanterns(s, metal='#c9973f', glow='#ffd27a', n=5):  # a yoke behind the shoulders with small lamps hanging from it
        x, R = s.bone('spine_03'); o = x + [0, .10, -.15]; M = s.f.tile(metal, 24, vary=.12); G = s.f.tile(glow); P = np.array([o + [np.sin(t) * .36, np.cos(t) * .36 + .02, 0] for t in np.linspace(-1.9, 1.9, 41)]); s.f.tube(P, .0085, M, 8, 1, .9)
        for i, t in enumerate(np.linspace(-1.75, 1.75, n)):
            p = o + [np.sin(t) * .36, np.cos(t) * .36 + .02, 0]; L = .035 + .02 * (i % 2); s.f.tube([p, p - [0, L, 0]], .0018, M, 4, 1, .8); c = p - [0, L + .034, 0]; s.f.ball(c, (.020, .027, .020), G, 8, .9)
            for dy, r in ((.026, .016), (-.026, .016), (0, .0215)): s.f.torus(c + [0, dy, 0], r, .0028, M, rot((1, 0, 0), np.pi / 2), 16, 5, .9)
    def x_guitar(s, c='#b8763a'):
        o = s.neckp + [-.02, -.36, .24]; M = rot((0, 0, 1), .32) @ rot((0, 1, 0), -.10); T = s.f.tile(c, 48, streak=.12); D = s.f.tile('#2a1a12'); n = 40; out = [(np.cos(t) * (.165 if np.cos(t) < 0 else .15), np.sin(t) * (.125 - .028 * np.exp(-((np.cos(t) - .12) / .3) ** 2) - .022 * (np.cos(t) > .1))) for t in np.linspace(0, 2 * np.pi, n + 1)]
        V, F, UV = [], [], []
        for z in (-.045, .045): b = len(V); V += [o + M @ np.array([0, 0, z])] + [o + M @ np.array([x, y, z]) for x, y in out]; UV += [[.5, .5]] + [[.5 + x * 2.8, .5 + y * 2.8] for x, y in out]; F += [[b, b + i, b + i + 1] if z > 0 else [b, b + i + 1, b + i] for i in range(1, n + 1)]
        k = n + 2; b = len(V); V2 = [v for v in V]; F += [[i, i + 1, k + i] for i in range(1, n + 1)] + [[i + 1, k + i + 1, k + i] for i in range(1, n + 1)]; s.f.add(V, F, UV, T, None, .4); s.f.ball(o + M @ np.array([.045, 0, .044]), (.034, .034, .003), D, 8, .1, M); s.f.box(o + M @ np.array([.29, 0, .046]), (.32, .034, .018), s.f.tile('#3a2418'), M, .3); s.f.box(o + M @ np.array([.48, 0, .04]), (.075, .052, .014), T, M, .3); s.f.box(o + M @ np.array([-.075, 0, .05]), (.014, .08, .008), D, M)
        for i in range(6): s.f.tube([o + M @ np.array([-.075, (i - 2.5) * .006, .055]), o + M @ np.array([.45, (i - 2.5) * .0045, .058])], .0006, s.f.tile('#e8e8e8'), 3, 1, .9)
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def unit_rows(v): return v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-9)
_bill = []
def bill():
    if not _bill:
        im = Image.new('RGB', (128, 56), '#dfe9d2'); d = ImageDraw.Draw(im); d.rectangle((3, 3, 124, 52), outline='#4f7a56', width=2); d.ellipse((46, 8, 82, 48), fill='#a9c4a0', outline='#4f7a56'); d.ellipse((57, 14, 71, 30), fill='#6d9470'); d.pieslice((52, 28, 76, 56), 180, 360, fill='#6d9470')
        for x, y in ((8, 6), (100, 6), (8, 38), (100, 38)): d.text((x, y), '100', fill='#2f5a3a')
        for y in (22, 27, 32): d.line((10, y, 40, y), fill='#9db896'); d.line((88, y, 118, y), fill='#9db896')
        _bill.append(im)
    return _bill[0]
