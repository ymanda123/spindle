"""Put a figure made by the other scripts (head to waist) on the bed from extras.py.
python bed.py <id> <folder with out/> <out.bin>; needs the same Python as make.py. The look in artists.py gives the pose, the bed and what is worn under the blanket."""
import sys, os, zlib, struct, io, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy
from artists import *
from scipy.spatial import cKDTree
from scipy.optimize import minimize
id_ = id; id, d, out = sys.argv[1:4]; LEAN = .50; CUT = .05
a = dict(LOOKS[id]); a['extra'] = [e for e in a['extra'] if e[0] != 'bed']; bed = dict(LOOKS[id]['extra'])['bed']; L = Dressed(a, zlib.crc32(id.encode()) % 9999)
R = rot((1, 0, 0), LEAN); up = np.concatenate([p['V'] for p in L.f.parts]) @ R.T; T = up[up[:, 1] > CUT]; pants = next(p for p in L.f.parts if p['two'] and p['V'][:, 1].min() < 0 and p['V'][:, 2].max() > .6); L.f.parts = []; L.x_bed(**bed); beds = L.f.parts + [pants]
z = np.load(f'{d}/out/{id}_bake.npz'); V, N, F, uv = z['P'].astype(float), z['N'].astype(float), z['F'], z['uv']; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
# line the model up with the posed figure it was drawn from: size, turn and place
r = np.random.default_rng(1); S = V[r.choice(len(V), 3000)]; T = T[r.choice(len(T), 14000)]; kd = cKDTree(T); c0 = (V.max(0) + V.min(0)) / 2; c1 = (T.max(0) + T.min(0)) / 2; k0 = np.ptp(T[:, 1]) / np.ptp(V[:, 1])
E = lambda p: rot((0, 1, 0), p[0]) @ rot((1, 0, 0), p[1]) @ rot((0, 0, 1), p[2]); mv = lambda X, p: (X - c0) @ E(p).T * k0 * p[3] + c1 + np.array(p[4:])
def cost(p): q = mv(S, p); return np.minimum(kd.query(q)[0], .08).mean() + np.minimum(cKDTree(q).query(T[::9])[0], .08).mean() + .5 * max(0, abs(p[1]) - .08) + .5 * max(0, .9 - p[3])  # big hair must not make it shrink or tip over
best = min((minimize(cost, [y, 0, 0, 1, 0, 0, 0], method='Nelder-Mead', options=dict(maxiter=900, initial_simplex=np.vstack([[y, 0, 0, 1, 0, 0, 0]] + [np.array([y, 0, 0, 1, 0, 0, 0]) + np.eye(7)[i] * s for i, s in enumerate((.2, .2, .1, .08, .04, .04, .04))]))) for y in (-.4, 0, .4)), key=lambda r: r.fun); print('fit', round(best.fun, 4), best.x.round(3))
V = mv(V, best.x) @ R; N = N @ E(best.x).T @ R
# white cloth in the picture is made a little darker, so it doesn't glare in the app
W = 3072; Z = 2440; sheet = Image.new('RGB', (W, W), '#f0f0f2'); pic = np.asarray(Image.open(f'{d}/out/{id}_sheet.png').convert('RGB').resize((Z, Z), Image.LANCZOS)).astype(np.float32); lum = pic.mean(-1, keepdims=True); pic *= 1 - .13 * np.clip((lum - 150) / 60, 0, 1) * np.clip((40 - np.ptp(pic, axis=-1, keepdims=True)) / 20, 0, 1); sheet.paste(Image.fromarray(pic.astype(np.uint8)), (0, 0)); Vs, Ns, Us, Fs, Ss = [V], [N], [uv * Z / W], [F], [np.full(len(V), -.6)]; b = len(V); at = {}; x, y = 0, Z + 6
for p in beds:
    k = id_(p['im'])
    if k not in at:
        t = p['im'].convert('RGB'); m = 610 / max(t.size); t = t.resize((round(t.width * m), round(t.height * m)), Image.LANCZOS) if m < 1 or t.width > 300 else t
        if y == Z + 6 and x + t.width > W: x, y = Z + 6, 0
        at[k] = (x, y, *t.size); sheet.paste(t, (x, y)); x, y = (x + t.width + 6, y) if y == Z + 6 else (x, y + t.height + 6)
    X, Y, w, h = at[k]; Us.append((np.clip(p['UV'], 0, 1) * [w - 5, h - 5] + [X + 2.5, Y + 2.5]) / W); Vs.append(p['V']); Ns.append(p['N']); Fs.append(p['F'] + b); b += len(p['V']); Ss.append(np.full(len(p['V']), p['spec']))
m = dict(V=np.concatenate(Vs), N=np.concatenate(Ns), UV=np.concatenate(Us), F=np.concatenate(Fs), S=np.concatenate(Ss), sheet=sheet); m['V'][:, 1] -= m['V'][:, 1].min(); m['V'][:, 2] -= .14; m['AO'] = occlusion(m); m['AO'][:len(V)] = m['AO'][:len(V)] * .75 + .25
print(id, write(m, out), m['V'].min(0).round(2), m['V'].max(0).round(2), os.path.getsize(out) // 1024, 'KB')
if '--preview' in sys.argv: m['sheet'] = sheet.convert('RGBA'); preview(m, f'/tmp/ref/{id}_a.jpg', ((.7, 1.35, 3.6), (0, .42, 0), 22), (900, 800), 12)
