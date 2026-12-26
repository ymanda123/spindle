"""Builds one seated artist figure: body, clothes, hair and props in one small mesh with one texture."""
import numpy as np, struct, io
from PIL import Image, ImageDraw, ImageFilter
from body import *
hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def img(a): return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
def noise(S, k, r, stretch=(1, 1)):
    g = r.random((max(2, int(k * stretch[1])), max(2, int(k * stretch[0])))); return np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((S, S), Image.BICUBIC), float) / 255

class Fig:
    def __init__(s, seed=1): s.parts = []; s.r = np.random.default_rng(seed)
    def add(s, V, F, UV, im, N=None, spec=.1, src=None, size=None, two=False):
        V, F = np.asarray(V, float), np.asarray(F, int)
        if len(F): s.parts.append(dict(V=V, F=F, UV=np.asarray(UV, float), im=im, N=normals(V, F, src) if N is None else N, spec=spec, size=size, two=two))

    # --- simple solids, all with a flat or striped tile
    def tile(s, col, S=16, streak=0, vary=0, tip=None):
        c = hexc(col) if isinstance(col, str) else np.array(col); a = np.ones((S, S, 3)) * c
        if tip: a = a * (1 - smooth(.45, 1, np.linspace(0, 1, S))[:, None, None]) + hexc(tip) * smooth(.45, 1, np.linspace(0, 1, S))[:, None, None]
        if streak: a *= (1 - streak + 2 * streak * noise(S, S * .8, s.r, (1, .08)))[..., None]
        if vary: a *= (1 - vary + 2 * vary * noise(S, S // 3, s.r))[..., None]
        return img(a)
    def tube(s, pts, rad, im, n=6, flat=1., spec=.1, caps=True, up=None, uvw=(0, 1), rep=1):
        P = np.asarray(pts, float); m = len(P); rad = np.broadcast_to(rad, m) if np.ndim(rad) == 0 else np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(rad)), rad)
        D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True) + 1e-9; q = np.cross(D[0], up if up is not None else ([0, 0, 1] if abs(D[0][1]) > .8 else [0, 1, 0])); q = unit(q); V, UV, N = [], [], []
        for i in range(m):
            q = unit(q - D[i] * (q @ D[i])); k = np.cross(D[i], q)
            for j in range(n + 1):
                a = j / n * 2 * np.pi; e = q * np.cos(a) + k * np.sin(a) * flat; V.append(P[i] + e * rad[i]); N.append(unit(q * np.cos(a) * flat + k * np.sin(a))); UV.append([uvw[0] + (uvw[1] - uvw[0]) * abs(((j / n * rep) % 1.0001) * 2 - 1), .02 + .96 * i / (m - 1)])
        F = [[i * (n + 1) + j + a, i * (n + 1) + j + b, i * (n + 1) + j + c] for i in range(m - 1) for j in range(n) for a, b, c in ((0, 1, n + 1), (1, n + 2, n + 1))]
        if caps:
            for i, d in ((0, 1), (m - 1, -1)): F += [[i * (n + 1), i * (n + 1) + (j + 1 if d < 0 else j), i * (n + 1) + (j if d < 0 else j + 1)] for j in range(1, n)]
        s.add(V, F, UV, im, N, spec)
    def ball(s, c, r, im, n=10, spec=.3, M=None, half=0):
        r = np.broadcast_to(r, 3); g = [(np.pi * i / n * (1 - half), 2 * np.pi * j / (n * 2)) for i in range(n + 1) for j in range(n * 2 + 1)]
        U = np.array([[np.sin(a) * np.cos(b), np.cos(a), np.sin(a) * np.sin(b)] for a, b in g]); M = np.eye(3) if M is None else M; w = n * 2 + 1
        F = [[i * w + j + a, i * w + j + b, i * w + j + e] for i in range(n) for j in range(n * 2) for a, b, e in ((0, 1, w), (1, w + 1, w))]
        nn = U / r; nn /= np.linalg.norm(nn, axis=1, keepdims=True); s.add(U * r @ M.T + c, F, [[b / 2 / np.pi, a / np.pi] for a, b in g], im, nn @ M.T, spec)
    def box(s, c, size, im, M=None, spec=.2, uvface=False):
        M = np.eye(3) if M is None else M; V, F, UV, N = [], [], [], []
        for a in range(3):
            for d in (-1, 1):
                n = np.zeros(3); n[a] = d; u = np.zeros(3); v = np.zeros(3); u[(a + 1) % 3] = 1; v[(a + 2) % 3] = 1
                if a == 2: u, v = np.array([1., 0, 0]), np.array([0, 1., 0])
                b = len(V); show = a == 2 and d == 1
                for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    V.append(M @ ((n + u * x + v * y) * np.array(size) / 2) + c); N.append(M @ n); UV.append([(x + 1) / 2, (1 - y) / 2] if show or not uvface else [.02, .02])
                F += [[b, b + 1, b + 2], [b, b + 2, b + 3]]
        s.add(V, F, UV, im, N, spec)
    def torus(s, c, R, r, im, M=None, n=20, m=6, spec=.6, arc=1.):
        M = np.eye(3) if M is None else M; s.tube([np.array(c) + M @ np.array([np.cos(t), np.sin(t), 0]) * R for t in np.linspace(0, 2 * np.pi * arc, n)], r, im, m, spec=spec)

    # --- one mesh, one texture
    def finish(s, W=2048, budget=None):
        """Packs every tile onto one sheet and merges the parts."""
        tiles = {}
        for p in s.parts:
            k = id(p['im'])
            if k not in tiles: tiles[k] = p['im'].convert('RGBA')
        order = sorted(tiles, key=lambda k: -tiles[k].height); x = y = h = 0; at = {}
        for k in order:
            t = tiles[k]; w_, h_ = t.width + 4, t.height + 4
            if x + w_ > W: x, y, h = 0, y + h, 0
            at[k] = (x + 2, y + 2); x += w_; h = max(h, h_)
        H = (y + h + 3) // 4 * 4; sheet = Image.new('RGBA', (W, H))
        for k, (x, y) in at.items():
            t = tiles[k]
            for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)): sheet.paste(t, (x + dx, y + dy))
            sheet.paste(t, (x, y))
        V, N, UV, F, S, b = [], [], [], [], [], 0
        for p in s.parts:
            k = id(p['im']); t = tiles[k]; uv = np.clip(p['UV'], 0, 1); V.append(p['V']); N.append(p['N']); F.append(p['F'] + b); b += len(p['V']); S.append(np.full(len(p['V']), p['spec']))
            UV.append((uv * [t.width - 1, t.height - 1] + .5 + at[k]) / [W, H])
        return dict(V=np.concatenate(V), N=np.concatenate(N), UV=np.concatenate(UV), F=np.concatenate(F), S=np.concatenate(S), sheet=sheet)

def occlusion(m, rays=40, dist=.35):
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    V, N, F = m['V'], m['N'], m['F']; t = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(map(int, f)) for f in F]); r = np.random.default_rng(3)
    key, inv = np.unique(np.round(np.concatenate([V, N * .5], 1), 3), axis=0, return_inverse=True); first = np.zeros(len(key), int); first[inv.ravel()] = np.arange(len(V)); D = r.normal(size=(rays, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); out = np.zeros(len(key))
    for i, v in enumerate(first):
        n = N[v]; d = D + n * 1.02; d /= np.linalg.norm(d, axis=1, keepdims=True); o = Vector(V[v] + n * .004); hit = 0
        for q in d:
            h = t.ray_cast(o, Vector(q), dist)
            if h[0] is not None: hit += 1 - (h[3] / dist) ** 1.5 * .8
            elif q[1] < 0 and -o[1] / q[1] < dist and o[1] > 0: hit += .5
        out[i] = 1 - hit / rays
    return np.clip(out[inv.ravel()] * 1.08, .12, 1)

def write(m, path):
    """'FIG1', counts, then int16 positions (0.1 mm), int8 normals + spec, uint16 uv, uint8 light, uint16/32 index, WebP sheet."""
    V, n = m['V'], len(m['V']); q = lambda a, t: np.asarray(a).astype(t).tobytes(); big = n > 65535; b = io.BytesIO(); m['sheet'].save(b, 'WEBP', quality=82, alpha_quality=70, method=6)
    pad = lambda x: x + b'\0' * (-len(x) % 4)
    data = [q(np.round(V * 10000), '<i2') + b'', q(np.column_stack([np.round(m['N'] * 127), np.round(m['S'] * 127)]), 'i1'), q(np.round(np.clip(m['UV'], 0, 1) * 65535), '<u2'), q(np.round(m['AO'] * 255), 'u1'), q(m['F'], '<u4' if big else '<u2')]
    open(path, 'wb').write(struct.pack('<4sIII', b'FIG1', n, len(m['F']) * 3, int(big)) + b''.join(map(pad, data)) + b.getvalue()); return n, len(m['F'])

def preview(m, path, cam=((.9, 1.0, 2.6), (0, .48, 0), 20), size=(500, 640), samples=12):
    import bpy
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; Z = lambda v: (v[0], -v[2], v[1]); me = bpy.data.meshes.new('f'); me.from_pydata([Z(v) for v in m['V']], [], [tuple(map(int, f)) for f in m['F']]); me.normals_split_custom_set_from_vertices([Z(v) for v in m['N']])
    u = me.uv_layers.new(); L = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', L); uv = m['UV'][L].copy(); uv[:, 1] = 1 - uv[:, 1]; u.data.foreach_set('uv', uv.ravel()); m['sheet'].save(sp := '/tmp/sheet_%d.png' % __import__('os').getpid()); ma = bpy.data.materials.new('m'); ma.use_nodes = True; nt = ma.node_tree; bs = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(sp, check_existing=False); nt.links.new(t.outputs[0], bs.inputs['Base Color']); g = nt.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .4; nt.links.new(t.outputs[1], g.inputs[0]); nt.links.new(g.outputs[0], bs.inputs['Alpha']); bs.inputs['Roughness'].default_value = .55; me.materials.append(ma); sc.collection.objects.link(bpy.data.objects.new('f', me))
    for loc, e, s_ in (((1.5, -2.5, 2.6), 90, 1.2), ((-2.2, -1.2, 1.4), 40, 1.5), ((0, 2.2, 2), 60, 1)):
        l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = s_; o = bpy.data.objects.new('l', l); o.location = loc; o.rotation_euler = (Vector((0, 0, .5)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.12, .12, .16, 1); c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); o.location = Z(cam[0]); o.rotation_euler = (Vector(Z(cam[1])) - o.location).to_track_quat('-Z', 'Y').to_euler(); c.angle = np.radians(cam[2]); sc.collection.objects.link(o); sc.camera = o
    sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.render.film_transparent = path.endswith('png'); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.render.resolution_x, sc.render.resolution_y = size; sc.render.filepath = path; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'JPEG' if path.endswith('jpg') else 'PNG'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2; bpy.ops.render.render(write_still=True)
