// Reshapes a loaded figure from a few lines of text: slider values, pulls and puffs of the surface, and added objects.
// The app and the editor both use this file, so a figure looks the same in both. The format is described in CUSTOMIZE.md.
import { RIGS } from './rigs.js';
import { readModel } from './glb.js';

// Sliders: name, label, what -100 does, what +100 does.
export const GROUPS = {
  face: [
    ['Head', [['headSize', 'Head size', 'Smaller', 'Bigger'], ['headWidth', 'Head width', 'Slimmer', 'Wider'], ['headBack', 'Back of the head', 'Flatter', 'Rounder'], ['headTop', 'Top of the head', 'Lower', 'Higher'], ['headTilt', 'Head tilt', 'Look down', 'Look up'], ['neck', 'Neck length', 'Shorter', 'Longer'], ['neckThick', 'Neck thickness', 'Thinner', 'Thicker']]],
    ['Forehead and eyes', [['forehead', 'Forehead height', 'Shorter', 'Taller'], ['brow', 'Eyebrows', 'Lower', 'Higher'], ['eyeSize', 'Eye size', 'Smaller', 'Bigger'], ['eyeOpen', 'Eye opening', 'Narrower', 'More open'], ['eyeGap', 'Space between eyes', 'Closer', 'Further apart']]],
    ['Nose, mouth and jaw', [['noseWidth', 'Nose width', 'Slimmer', 'Wider'], ['noseOut', 'Nose length', 'Shorter', 'Longer'], ['mouthWidth', 'Mouth width', 'Slimmer', 'Wider'], ['lips', 'Lips', 'Thinner', 'Fuller'], ['cheeks', 'Cheeks', 'Hollow', 'Full'], ['jaw', 'Jaw width', 'Slimmer', 'Wider'], ['chin', 'Chin or beard length', 'Shorter', 'Longer']]],
    ['Skin', [['skinLight', 'Skin brightness', 'Darker', 'Lighter'], ['skinWarm', 'Skin colour', 'Cooler', 'Warmer']]],
  ],
  body: [
    ['Whole body', [['size', 'Size on the disc', 'Smaller', 'Bigger'], ['build', 'Build', 'Slimmer', 'Heavier'], ['torso', 'Upper body length', 'Shorter', 'Longer']]],
    ['Shoulders to hips', [['shoulders', 'Shoulders', 'Narrower', 'Wider'], ['chest', 'Chest', 'Smaller', 'Bigger'], ['waist', 'Waist', 'Slimmer', 'Wider'], ['belly', 'Belly', 'Flatter', 'Rounder'], ['hips', 'Hips', 'Slimmer', 'Wider'], ['seat', 'Behind', 'Flatter', 'Rounder']]],
    ['Arms', [['arms', 'Upper arms', 'Thinner', 'Thicker'], ['forearms', 'Forearms', 'Thinner', 'Thicker'], ['armLength', 'Arm length', 'Shorter', 'Longer'], ['hands', 'Hands', 'Smaller', 'Bigger']]],
    ['Legs', [['thighs', 'Thighs', 'Thinner', 'Thicker'], ['calves', 'Lower legs', 'Thinner', 'Thicker'], ['legLength', 'Leg length', 'Shorter', 'Longer'], ['feet', 'Feet', 'Smaller', 'Bigger']]],
  ],
};
export const KEYS = Object.values(GROUPS).flat().flatMap(g => g[1].map(s => s[0]));
/** Sliders that do nothing on this figure: legs under a blanket, or skin that is part of a picture. */
export const missing = d => new Set([...(RIGS[d.id]?.j.length < 40 ? ['thighs', 'calves', 'legLength', 'feet', 'seat', 'hips'] : []), ...(hasSkin(d) ? [] : ['skinLight', 'skinWarm'])]);
const hasSkin = d => { for (let i = 3; i < d.nor.length; i += 4) if (d.nor[i] === -38) return true; return false; };

const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), ss = (a, b, t) => { t = clamp((t - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }, bump = r => Math.abs(r) < 1 ? (1 - r * r) ** 2 : 0;
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], len = a => Math.hypot(a[0], a[1], a[2]), unit = a => { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };

// ---------- reading the text ----------
export const COLORS = { black: '#141416', white: '#f2f0ea', grey: '#808086', gray: '#808086', silver: '#d4d8de', gold: '#e2ac3c', red: '#c8202c', orange: '#e8761e', yellow: '#f2ca2e', green: '#2f8f46', blue: '#2a5fd0', navy: '#1c2850', purple: '#7a3fc0', pink: '#f07ab0', brown: '#6b4226', tan: '#c49a6c', cream: '#efe3c8' };
const FINISH = { matte: 10, shiny: 80, metal: 123, glass: -112 };
const SHAPES = { ball: 1, box: 1, tube: 1, cone: 1, ring: 1, rope: 1, spin: 1, file: 1 };
function readObject(line) {
  const w = line.trim().split(/[\s,]+/), o = { shape: (w[1] || '').toLowerCase(), at: [0, 0, 0], size: [10], turn: [0, 0, 0], thick: null, color: '#d8d4cc', finish: 'matte', both: false, points: [] }; let i = 2;
  const nums = (lo, hi, what) => { const r = []; while (i < w.length && /^[-+]?(\d+\.?\d*|\.\d+)$/.test(w[i])) r.push(+w[i++]); if (r.length < lo || r.length > hi) throw new Error(`"${what}" needs ${lo === hi ? lo : lo + ' to ' + hi} number${hi > 1 ? 's' : ''}, but has ${r.length}`); return r; };
  if (!SHAPES[o.shape]) throw new Error(`"${w[1] || ''}" is not a shape. Use ball, box, tube, cone, ring, rope, spin or file`);
  if (o.shape === 'file') { o.file = w[i++] || ''; if (!/^[\w./-]+\.glb$/i.test(o.file) || o.file.includes('..')) throw new Error('"file" needs the name of a .glb file, such as objects/guitar.glb'); }
  if (o.shape === 'rope' || o.shape === 'spin') { const k = o.shape === 'rope' ? 3 : 2; o.points = nums(k * 2, 240, o.shape); if (o.points.length % k) throw new Error(o.shape === 'rope' ? '"rope" needs its numbers in threes: x y z for each point' : '"spin" needs its numbers in pairs: width and height'); }
  while (i < w.length) {
    const k = w[i++].toLowerCase();
    if (k === 'at') o.at = nums(3, 3, k); else if (k === 'size') { o.size = nums(1, 3, k); if (o.size.some(v => v <= 0 || v > 300)) throw new Error('"size" has to be more than 0 and at most 300'); } else if (k === 'turn') o.turn = nums(3, 3, k); else if (k === 'thick') o.thick = clamp(nums(1, 1, k)[0], .05, 100);
    else if (k === 'color' || k === 'colour') { const c = (w[i++] || '').toLowerCase(); o.color = COLORS[c] || (/^#[0-9a-f]{6}$/.test(c) ? c : ''); if (!o.color) throw new Error(`"${c}" is not a colour I know. Use a name such as gold, or a code such as #ff8800`); }
    else if (k in FINISH) o.finish = k; else if (k === 'both') o.both = true; else throw new Error(`I don't know the word "${k}"`);
  }
  if (o.shape !== 'file' && [...o.at, ...o.points].some(v => Math.abs(v) > 300)) throw new Error('Numbers have to stay between -300 and 300'); return o;
}
/** One figure's lines -> { set, marks, add, errors }. Lines it can't read are reported, never fatal. */
export function read(text) {
  const out = { set: {}, marks: [], add: [], errors: [] };
  (text || '').split('\n').forEach((raw, n) => {
    const line = raw.trim(); if (!line || line[0] === '#' || /^figure\s/i.test(line)) return;
    try {
      const w = line.split(/\s+/), k = w[0].toLowerCase();
      if (k === 'add') { if (out.add.length >= 60) throw new Error('A figure can hold 60 objects'); out.add.push({ ...readObject(line), line: n }); }
      else if (k === 'pull' || k === 'puff') { const v = w.slice(1).map(Number), c = k === 'pull' ? 7 : 5; if (v.length !== c || v.some(x => !isFinite(x) || Math.abs(x) > 300) || !(v[c - 1] > 0)) throw new Error(`"${k}" needs ${c} numbers`); out.marks.push([k, ...v]); }
      else for (const p of w) { const m = /^(\w+)=([-+]?\d+(?:\.\d+)?)$/.exec(p), id = m && KEYS.find(q => q.toLowerCase() === m[1].toLowerCase()); if (!id) throw new Error(`I can't read "${p}"`); out.set[id] = clamp(+m[2], -100, 100); }
    } catch (e) { out.errors.push({ line: n, text: line, why: e.message }); }
  });
  return out;
}
/** The whole file -> { id: lines }. */
export function split(file) { const out = {}; let id = null; for (const l of (file || '').split(/\r?\n/)) { const m = /^\s*figure\s+(\w+)/i.exec(l); if (m) { id = m[1].toLowerCase(); out[id] = ''; } else if (id && l.trim() && l.trim()[0] !== '#') out[id] += l.trim() + '\n'; } return out; }

// ---------- what is measured once per figure ----------
// Corners that share a place, so the surface's direction can be worked out across seams.
function weld(p, n) { const seen = new Map(), to = new Uint32Array(n); for (let i = 0; i < n; i++) { const k = (p[i * 3] + 32768) * 4294967296 + (p[i * 3 + 1] + 32768) * 65536 + p[i * 3 + 2] + 32768, v = seen.get(k); if (v === undefined) { seen.set(k, i); to[i] = i; } else to[i] = v; } return to; }
function directions(p, idx, m, to, n) {
  const g = new Float32Array(n * 3);
  for (let i = 0; i < m; i += 3) {
    const a = idx[i] * 3, b = idx[i + 1] * 3, c = idx[i + 2] * 3, x1 = p[b] - p[a], y1 = p[b + 1] - p[a + 1], z1 = p[b + 2] - p[a + 2], x2 = p[c] - p[a], y2 = p[c + 1] - p[a + 1], z2 = p[c + 2] - p[a + 2], x = y1 * z2 - z1 * y2, y = z1 * x2 - x1 * z2, z = x1 * y2 - y1 * x2;
    for (const q of [to[idx[i]] * 3, to[idx[i + 1]] * 3, to[idx[i + 2]] * 3]) { g[q] += x; g[q + 1] += y; g[q + 2] += z; }
  }
  for (let i = 0; i < n; i++) if (to[i] === i) { const l = Math.hypot(g[i * 3], g[i * 3 + 1], g[i * 3 + 2]) || 1; g[i * 3] /= l; g[i * 3 + 1] /= l; g[i * 3 + 2] /= l; }
  for (let i = 0; i < n; i++) { const t = to[i]; if (t !== i) { g[i * 3] = g[t * 3]; g[i * 3 + 1] = g[t * 3 + 1]; g[i * 3 + 2] = g[t * 3 + 2]; } }
  return g;
}
const PARTS = ['torso', 'head', 'armL', 'foreL', 'handL', 'armR', 'foreR', 'handR', 'thighL', 'calfL', 'footL', 'thighR', 'calfR', 'footR'];
function measure(d) {
  const r = RIGS[d.id]; if (!r) return null; const n = d.n, J = i => r.j.slice(i * 3, i * 3 + 3), legs = r.j.length > 40, h = r.h, O = h.slice(0, 3), HX = h.slice(3, 6), HY = h.slice(6, 9), HZ = h.slice(9, 12);
  const at = (x, y, z) => [0, 1, 2].map(k => O[k] + x * HX[k] + y * HY[k] + z * HZ[k]), pel = J(0), neck = J(1), T = unit(sub(neck, pel)), X0 = sub(J(2), J(6)), side = unit(sub(X0, T.map(v => v * dot(X0, T)))), front = cross(side, T), wide = len(X0), k = wide / .19; // 1 for a standing figure
  const S = [[pel, neck, .055 * k], [neck, at(0, .35, -.05), len(HX) * .62], [J(2), J(3), .022 * k], [J(3), J(4), .017 * k], [J(4), J(5), .018 * k], [J(6), J(7), .022 * k], [J(7), J(8), .017 * k], [J(8), J(9), .018 * k]];
  if (legs) for (const i of [10, 14]) S.push([J(i), J(i + 1), .034 * k], [J(i + 1), J(i + 2), .024 * k], [J(i + 2), J(i + 3), .02 * k]);
  const bones = S.map(([a, b, rad]) => { const v = sub(b, a), l = len(v); return { a, v, l, u: unit(v), r: rad }; }), tau = .008 * k, cut = r.cut || .22 * k;
  // The three nearest parts of the body for every corner, and how much each one counts.
  const who = new Uint8Array(n * 3), much = new Float32Array(n * 3), base = new Float32Array(n * 3); for (let i = 0; i < n * 3; i++) base[i] = d.p[i] * 1e-4;
  for (let i = 0; i < n; i++) {
    const x = base[i * 3], y = base[i * 3 + 1], z = base[i * 3 + 2], best = [[9, 0], [9, 0], [9, 0]];
    for (let b = 0; b < bones.length; b++) { const B = bones[b], px = x - B.a[0], py = y - B.a[1], pz = z - B.a[2], t = clamp((px * B.v[0] + py * B.v[1] + pz * B.v[2]) / (B.l * B.l), 0, 1), g = Math.hypot(px - t * B.v[0], py - t * B.v[1], pz - t * B.v[2]) - B.r; if (g < best[2][0]) { best[2] = [g, b]; best.sort((p, q) => p[0] - q[0]); } }
    const e = best.map(([g]) => Math.exp((best[0][0] - g) / tau)), s = (e[0] + e[1] + e[2]) / (1 - ss(cut * .6, cut, best[0][0]) || 1e-9); for (let j = 0; j < 3; j++) { who[i * 3 + j] = best[j][1]; much[i * 3 + j] = e[j] / s; }
  }
  const to = weld(d.p, n), m0 = d.m0;
  return { base, bones, who, much, k, side, front, T, pel, legs, O, HX, HY, HZ, at, X2: dot(HX, HX), Y2: dot(HY, HY), Z2: dot(HZ, HZ), to, dir: directions(base, d.idx, m0, to, n), floor: base.reduce((a, v, i) => i % 3 === 1 && v < a ? v : a, 9) };
}

// The face, in the head's own frame: x to the side, y up, z towards the face.
// On y: beard end -.83, mouth -.37, nose -.15, eyes .22, brows .33, hairline .77, crown 1.1.
function facePoint(x, y, z, v, metal) {
  const X = Math.abs(x), sg = x < 0 ? -1 : 1, face = ss(.2, .4, z); let nx = x, ny = y, nz = z, f;
  if (!metal) {
    f = bump(Math.hypot((X - .265) / .30, (y - .216) / .24)) * face;
    if (f) { const ex = nx - sg * .265, ey = ny - .216; nx += ex * f * .40 * v.eyeSize + sg * f * .06 * v.eyeGap; ny += ey * f * (.40 * v.eyeSize + .55 * v.eyeOpen); }
    ny += bump(Math.hypot((X - .28) / .36, (y - .35) / .20)) * face * .09 * v.brow;
  }
  f = bump(Math.hypot(x / .34, (y + .10) / .26)) * face; nx += x * f * .45 * v.noseWidth; nz += f * .13 * v.noseOut;
  f = bump(Math.hypot(x / .42, (y + .385) / .20)) * face; nx += x * f * .40 * v.mouthWidth; ny += (y + .385) * f * .60 * v.lips; nz += f * .035 * v.lips;
  f = bump(Math.hypot((X - .42) / .30, (y + .20) / .36, (z - .45) / .55)); nx += sg * f * .10 * v.cheeks; nz += f * .06 * v.cheeks;
  nx += x * ss(.0, -.45, y) * ss(-.35, .1, z) * .22 * v.jaw;
  if (y < -.45) ny += Math.max(y + .45, -.42) * ss(-.15, .25, z) * .60 * v.chin;
  if (y > .326) ny += Math.min(y - .326, .441) * .40 * v.forehead;
  if (y > .767) ny += (y - .767) * .60 * v.headTop;
  if (z < .1) nz += (z - .1) * .28 * v.headBack;
  nx *= 1 + .20 * v.headWidth;
  const k = 1 + .28 * v.headSize; nx *= k; ny = -.6 + (ny + .6) * k; nz = -.1 + (nz + .1) * k;
  const a = .24 * v.headTilt, c = Math.cos(a), s = Math.sin(a), py = ny + .5, pz = nz + .1; ny = -.5 + py * c + pz * s; nz = -.1 + pz * c - py * s;
  return [nx - x, ny - y + .16 * v.neck, nz - z];
}

/** Moves every corner. Returns places as fractions of the figure's own unit; marks work on the figure as it came, so their order never matters. */
export function bend(d, spec, R = d.rig ||= measure(d)) {
  const n = d.n, out = new Float32Array(n * 3); for (let i = 0; i < n * 3; i++) out[i] = d.p[i] * 1e-4; if (!R) return out;
  const v = {}; for (const k of KEYS) v[k] = (spec.set[k] || 0) / 100; const has = l => l.some(k => v[k]), head = has(GROUPS.face.slice(0, 3).flatMap(g => g[1].map(s => s[0]))), body = has(GROUPS.body.flatMap(g => g[1].map(s => s[0])).filter(k => k !== 'size'));
  const { base, bones, who, much, k, side, front, T, pel } = R, add = (a, b, q) => [a[0] + b[0] * q, a[1] + b[1] * q, a[2] + b[2] * q];
  if (body) {
    // How far each part is carried by the parts it hangs from, and what each one does itself.
    const L = bones[0].l, sh = bones.map(() => [0, 0, 0]), grow = bones.map(() => 0), long = bones.map(() => 0), g = .16 * v.build; long[0] = .20 * v.torso; sh[1] = T.map(q => q * L * long[0]);
    for (const [a, sg] of [[2, 1], [5, -1]]) { const t = clamp(dot(sub(bones[a].a, pel), T) / L, 0, 1); sh[a] = add(T.map(q => q * L * long[0] * t), side, sg * k * (.030 * v.shoulders + .014 * v.build)); grow[a] = .45 * v.arms + g; grow[a + 1] = .45 * v.forearms + g; grow[a + 2] = .40 * v.hands; long[a] = long[a + 1] = .22 * v.armLength; }
    if (R.legs) for (const [a, sg] of [[8, 1], [11, -1]]) { sh[a] = side.map(q => q * sg * k * .016 * (v.hips + v.build * .6)); grow[a] = .38 * v.thighs + g; grow[a + 1] = .40 * v.calves + g; grow[a + 2] = .40 * v.feet; long[a] = long[a + 1] = .22 * v.legLength; }
    for (const a of R.legs ? [2, 5, 8, 11] : [2, 5]) for (let j = 1; j < 3; j++) sh[a + j] = add(sh[a + j - 1], bones[a + j - 1].v, long[a + j - 1]);
    for (let i = 0; i < n; i++) {
      const p = [base[i * 3], base[i * 3 + 1], base[i * 3 + 2]]; let x = 0, y = 0, z = 0;
      for (let j = 0; j < 3; j++) {
        const w = much[i * 3 + j]; if (w < .002) continue; const b = who[i * 3 + j], B = bones[b], q = sub(p, B.a), t = dot(q, B.u) / B.l, tc = clamp(t, 0, 1); let D = add(sh[b], B.v, tc * long[b]);
        if (b === 0) {
          const s = dot(q, side), f = dot(q, front), at = (c, r) => bump((t - c) / r), sx = .30 * v.waist * at(.35, .34) + .22 * v.hips * at(0, .32) + .26 * v.shoulders * at(.95, .32) + .13 * v.chest * at(.72, .32) + .20 * v.build, fz = .24 * v.waist * at(.35, .34) + .30 * v.chest * at(.72, .32) + .20 * v.build;
          D = add(D, side, s * sx); D = add(D, front, f * fz + k * (.045 * v.belly * at(.30, .34) * ss(-.01 * k, .04 * k, f) * (1 - ss(.03 * k, .10 * k, Math.abs(s))) - .040 * v.seat * at(-.02, .28) * ss(0, -.04 * k, f)));
        } else if (b > 1 && grow[b]) {
          const end = (b - 2) % 3 === 2; // Hands and feet grow whole, from the wrist or ankle; the rest only gets thicker.
          if (end) D = add(D, q, grow[b] * ss(-.35, .25, t)); else D = add(D, sub(q, B.u.map(e => e * t * B.l)), grow[b] * ((b - 2) % 3 === 0 ? ss(-.05, .3, t) : 1));
        }
        x += D[0] * w; y += D[1] * w; z += D[2] * w;
      }
      out[i * 3] += x; out[i * 3 + 1] += y; out[i * 3 + 2] += z;
    }
  }
  if (head) {
    const { O, HX, HY, HZ, X2, Y2, Z2 } = R, sk = v.neckThick;
    for (let i = 0; i < n; i++) {
      const p = [base[i * 3] - O[0], base[i * 3 + 1] - O[1], base[i * 3 + 2] - O[2]], x = dot(p, HX) / X2, y = dot(p, HY) / Y2, z = dot(p, HZ) / Z2; if (x * x + y * y * .5 + z * z > 6) continue; let a = 0, b = 0, c = 0;
      const w = ss(-.95, -.60, y + .9 * Math.max(z, -.3)) * (1 - ss(1.5, 2.2, Math.hypot(x, y * .75, z))) * (1 - ss(1.2, 1.6, z));
      if (w > 0) { const m = d.nor[i * 4 + 3], e = facePoint(x, y, z, v, m > 118 || m === -113 || (m > 75 && m < 110)); a = e[0] * w; b = e[1] * w; c = e[2] * w; }
      if (sk) { const r = Math.hypot(x, z + .15), f = bump((y + 1.0 + .35 * z) / .55) * (1 - ss(.75, 1.05, r)) * .32 * sk; a += x * f; c += (z + .15) * f; }
      for (let j = 0; j < 3; j++) out[i * 3 + j] += a * HX[j] + b * HY[j] + c * HZ[j];
    }
  }
  if (spec.sum) for (let i = 0; i < out.length; i++) out[i] += spec.sum[i]; else for (const m of spec.marks) mark(R, m, out);
  // Longer or shorter legs keep the figure standing on the disc.
  if (body) { let low = 9; for (let i = 1; i < out.length; i += 3) if (out[i] < low) low = out[i]; const up = R.floor - low; if (up) for (let i = 1; i < out.length; i += 3) out[i] += up; }
  if (v.size) { const s = 1 + .35 * v.size; for (let i = 0; i < out.length; i++) out[i] *= s; }
  return out;
}
export function mark(R, m, out, times = 1) {
  const b = R.base, pull = m[0] === 'pull', c = [m[1] / 100, m[2] / 100, m[3] / 100], r = m[m.length - 1] / 100, r2 = r * r, D = pull ? [m[4] / 100 * times, m[5] / 100 * times, m[6] / 100 * times] : null, q = m[4] / 100 * times;
  for (let i = 0; i < b.length; i += 3) { const x = b[i] - c[0], y = b[i + 1] - c[1], z = b[i + 2] - c[2], s = x * x + y * y + z * z; if (s >= r2) continue; const f = (1 - s / r2) ** 2; if (pull) { out[i] += D[0] * f; out[i + 1] += D[1] * f; out[i + 2] += D[2] * f; } else { out[i] += R.dir[i] * q * f; out[i + 1] += R.dir[i + 1] * q * f; out[i + 2] += R.dir[i + 2] * q * f; } }
}
/** The same mark on the other side: of the face when it is on the head, of the body otherwise. */
export function mirror(R, m) {
  const p = m.slice(1, 4).map(v => v / 100), q = sub(p, R.O), hx = unit(R.HX), y = dot(q, R.HY) / R.Y2, on = y > -.95 && len(q) < len(R.HX) * 1.7, X = on ? hx : R.side, o = on ? R.O : R.pel, flip = (a, c) => { const s = 2 * dot(sub(a, c), X); return a.map((v, i) => +((v - X[i] * s) * 100).toFixed(2)); };
  return m[0] === 'pull' ? ['pull', ...flip(p, o), ...flip(m.slice(4, 7).map(v => v / 100), [0, 0, 0]), m[7]] : ['puff', ...flip(p, o), m[4], m[5]];
}

// ---------- objects ----------
const turnBy = ([a, b, c]) => { const [x, y, z] = [a, b, c].map(v => v * Math.PI / 180), cx = Math.cos(x), sx = Math.sin(x), cy = Math.cos(y), sy = Math.sin(y), cz = Math.cos(z), sz = Math.sin(z); return p => { let [q, r, s] = p;[r, s] = [r * cx - s * sx, r * sx + s * cx];[q, s] = [q * cy + s * sy, s * cy - q * sy];[q, r] = [q * cz - r * sz, q * sz + r * cz]; return [q, r, s]; }; };
function grid(rows, around, at) { const V = [], F = []; for (let i = 0; i < rows; i++) for (let j = 0; j <= around; j++) V.push(at(i, j / around * 2 * Math.PI)); for (let i = 0; i < rows - 1; i++) for (let j = 0; j < around; j++) { const a = i * (around + 1) + j, b = a + around + 1; F.push(a, b, a + 1, a + 1, b, b + 1); } return [V, F]; }
/** Shape -> { V: places, N: directions, F: corners of triangles }, one hundredth of a unit per step, before turning. */
function solid(o) {
  const [w, h = w, z = w] = o.size, spun = (P, seg = 40) => { // width and height pairs, from the bottom to the top
    const V = [], N = [], F = []; for (let i = 0; i < P.length - 1; i++) { const [a, y] = P[i], [b, q] = P[i + 1], l = Math.hypot(b - a, q - y); if (l < 1e-6) continue; const nr = (q - y) / l, ny = (a - b) / l, s = V.length; for (const [r, yy] of [[a, y], [b, q]]) for (let j = 0; j <= seg; j++) { const t = j / seg * 2 * Math.PI, c = Math.cos(t), e = Math.sin(t); V.push([c * r, yy, e * r]); N.push([c * nr, ny, e * nr]); } for (let j = 0; j < seg; j++) { const p = s + j, r = p + seg + 1; F.push(p, r, p + 1, p + 1, r, r + 1); } } return { V, N, F };
  };
  if (o.shape === 'ball') { const [V, F] = grid(21, 32, (i, t) => { const a = i / 20 * Math.PI; return [Math.sin(a) * Math.cos(t), Math.cos(a), Math.sin(a) * Math.sin(t)]; }); return { V: V.map(p => [p[0] * w / 2, p[1] * h / 2, p[2] * z / 2]), N: V.map(p => unit([p[0] / w, p[1] / h, p[2] / z])), F }; }
  if (o.shape === 'box') { const V = [], N = [], F = [], e = [w / 2, h / 2, z / 2]; for (let a = 0; a < 3; a++) for (const s of [-1, 1]) { const b = V.length, u = (a + 1) % 3, q = (a + 2) % 3; for (const [i, j] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const p = [0, 0, 0], n = [0, 0, 0]; p[a] = s * e[a]; p[u] = i * e[u]; p[q] = j * e[q]; n[a] = s; V.push(p); N.push(n); } F.push(b, b + 1, b + 2, b, b + 2, b + 3); } return { V, N, F }; }
  if (o.shape === 'tube' || o.shape === 'cone') { const y = (o.size[1] ?? w * 2) / 2; return spun(o.shape === 'cone' ? [[0, -y], [w / 2, -y], [0, y]] : [[0, -y], [w / 2, -y], [w / 2, y], [0, y]]); }
  if (o.shape === 'spin') { const P = []; for (let i = 0; i < o.points.length; i += 2) P.push([Math.abs(o.points[i]) / 2, o.points[i + 1]]); return spun(P); }
  const along = (P, r, ring) => { // a round bar that follows points
    let q = null; const n = P.length, seg = 12, dir = i => unit(sub(P[ring ? (i + 1) % (n - 1) : Math.min(i + 1, n - 1)], P[ring ? (i - 1 + n - 1) % (n - 1) : Math.max(i - 1, 0)])), V = [], N = [], F = [];
    for (let i = 0; i < n; i++) { const D = dir(i); q ||= unit(cross(D, Math.abs(D[1]) > .8 ? [0, 0, 1] : [0, 1, 0])); const c = dot(q, D); q = unit([q[0] - D[0] * c, q[1] - D[1] * c, q[2] - D[2] * c]); const e = cross(D, q); for (let j = 0; j <= seg; j++) { const t = j / seg * 2 * Math.PI, a = Math.cos(t), b = Math.sin(t), m = [q[0] * a + e[0] * b, q[1] * a + e[1] * b, q[2] * a + e[2] * b]; N.push(m); V.push([P[i][0] + m[0] * r, P[i][1] + m[1] * r, P[i][2] + m[2] * r]); } if (i) for (let j = 0; j < seg; j++) { const b = i * (seg + 1) + j, a = b - seg - 1; F.push(a, b, a + 1, a + 1, b, b + 1); } }
    if (!ring) for (const [i, s] of [[0, -1], [n - 1, 1]]) { const c = V.length, D = dir(i).map(a => a * s); V.push(P[i]); N.push(D); for (let j = 0; j <= seg; j++) { V.push(V[i * (seg + 1) + j]); N.push(D); } for (let j = 0; j < seg; j++) F.push(c, c + 1 + j, c + 2 + j); } return { V, N, F };
  };
  if (o.shape === 'ring') { const r = o.thick ?? w * .08, P = []; for (let i = 0; i <= 48; i++) { const t = i / 48 * 2 * Math.PI; P.push([Math.cos(t) * (w - r) / 2, 0, Math.sin(t) * ((o.size[1] ?? w) - r) / 2]); } return along(P, r / 2, true); }
  // A rope goes smoothly through its points.
  const Q = [], P = []; for (let i = 0; i < o.points.length; i += 3) Q.push(o.points.slice(i, i + 3)); const at = i => Q[clamp(i, 0, Q.length - 1)];
  for (let i = 0; i < Q.length - 1; i++) for (let j = 0; j < 8; j++) { const t = j / 8, [a, b, c, e] = [at(i - 1), at(i), at(i + 1), at(i + 2)]; P.push([0, 1, 2].map(k => .5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + e[k]) * t * t * t))); } P.push(at(Q.length - 1));
  return along(P, (o.thick ?? 1) / 2);
}

/** Turns the stored directions along with the moved surface. */
export function face(d, moved, R, nor) {
  const n = d.n, now = directions(moved, d.idx, d.m0, R.to, n);
  for (let i = 0; i < n; i++) {
    const a = i * 3, b = i * 4; nor[b] = d.nor[b]; nor[b + 1] = d.nor[b + 1]; nor[b + 2] = d.nor[b + 2]; if (d.nor[b + 3] < -115) continue; // strands of hair
    const dx = now[a] - R.dir[a], dy = now[a + 1] - R.dir[a + 1], dz = now[a + 2] - R.dir[a + 2]; if (Math.abs(dx) + Math.abs(dy) + Math.abs(dz) < .02) continue;
    const s = d.nor[b] * R.dir[a] + d.nor[b + 1] * R.dir[a + 1] + d.nor[b + 2] * R.dir[a + 2] < 0 ? -1 : 1, x = d.nor[b] / 127 + dx * s, y = d.nor[b + 1] / 127 + dy * s, z = d.nor[b + 2] / 127 + dz * s, l = Math.hypot(x, y, z); if (l < .2) continue; nor[b] = x / l * 127; nor[b + 1] = y / l * 127; nor[b + 2] = z / l * 127;
  }
}

const CELL = 32, TILE = 512, MOST = 120000;
/** A figure plus the lines about it -> a new figure, ready to draw. Give it figures whose picture is open (d.sheet). */
export async function customize(d, spec, { getFile } = {}) {
  const moved = bend(d, spec), R = d.rig, n = d.n, W = d.sheet?.width || d.width || 2048, parts = [], images = []; let corners = 0; spec.trouble = []; d.width = W;
  for (const o of spec.add) {
    try {
      const pieces = o.shape === 'file' ? await readModel(await getFile(o.file)) : [{ ...solid(o), color: o.color, finish: o.finish }], spin = turnBy(o.turn);
      if (o.shape === 'file') { // The model's longest side becomes "size".
        const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (const q of pieces) for (const p of q.V) for (let j = 0; j < 3; j++) { lo[j] = Math.min(lo[j], p[j]); hi[j] = Math.max(hi[j], p[j]); } const s = o.size[0] / (Math.max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]) || 1); for (const q of pieces) q.V = q.V.map(p => p.map((c, j) => (c - (lo[j] + hi[j]) / 2) * s));
      }
      const count = pieces.reduce((a, q) => a + q.V.length, 0) * (o.both ? 2 : 1); if (corners + count > MOST) throw new Error('This is too heavy for a phone. Use a simpler model'); corners += count;
      for (const q of pieces) for (const sg of o.both ? [1, -1] : [1]) { let tex = -1; if (q.image) { tex = images.indexOf(q.image); if (tex < 0) { if (images.length >= 8) throw new Error('The added models use more than 8 pictures'); tex = images.push(q.image) - 1; } } parts.push({ ...q, tex, w: FINISH[q.finish] ?? 10, clear: q.finish === 'glass', V: q.V.map(p => { const r = spin(p); return [(r[0] + o.at[0]) * sg / 100, (r[1] + o.at[1]) / 100, (r[2] + o.at[2]) / 100]; }), N: q.N.map(p => { const r = spin(p); return [r[0] * sg, r[1], r[2]]; }) }); }
    } catch (e) { spec.trouble.push({ line: o.line, why: e.message }); }
  }
  const total = n + corners, p = new Int16Array(total * 3), nor = new Int8Array(total * 4), uv = new Uint16Array(total * 2), ao = new Uint8Array(total).fill(255), r16 = v => clamp(Math.round(v * 1e4), -32767, 32767); nor.set(d.nor); uv.set(d.uv); ao.set(d.ao);
  let top = 0; for (let i = 0; i < n * 3; i++) p[i] = r16(moved[i]);
  if (R && (spec.marks.length || Object.keys(spec.set).some(k => spec.set[k]))) face(d, moved, R, nor);
  const e = { ...d, custom: true, tint: [(spec.set.skinLight || 0) / 100, (spec.set.skinWarm || 0) / 100], n: total, p, nor, uv, ao, rig: R };
  if (parts.length) {
    // The added objects' colours and pictures go in a strip below the figure's own picture.
    const per = W / CELL | 0, rows = Math.ceil(parts.length / per), wide = W / TILE | 0, H = W + rows * CELL + Math.ceil(images.length / wide) * TILE, sq = v => clamp(Math.round(v * 65535), 0, 65535); for (let i = 1; i < n * 2; i += 2) uv[i] = d.uv[i] * W / H;
    const add = []; let at = n;
    parts.forEach((q, c) => {
      const tx = q.tex % wide * TILE, ty = W + rows * CELL + (q.tex / wide | 0) * TILE; if (q.tex >= 0 && q.uv) q.tile = true;
      q.V.forEach((v, i) => { const k = at + i; for (let j = 0; j < 3; j++) { p[k * 3 + j] = r16(v[j]); nor[k * 4 + j] = clamp(Math.round(q.N[i][j] * 127), -127, 127); } nor[k * 4 + 3] = q.w; if (q.clear) ao[k] = 118; if (q.tile) { uv[k * 2] = sq((tx + 2 + q.uv[i][0] * (TILE - 4)) / W); uv[k * 2 + 1] = sq((ty + 2 + q.uv[i][1] * (TILE - 4)) / H); } else { uv[k * 2] = sq((c % per + .5) * CELL / W); uv[k * 2 + 1] = sq((W + ((c / per | 0) + .5) * CELL) / H); } }); for (const f of q.F) add.push(at + f); at += q.V.length;
    });
    // Lenses of glasses stay last, because they are drawn after everything else.
    const big = total > 65535 ? 1 : 0, idx = new (big ? Uint32Array : Uint16Array)(d.m + add.length); idx.set(d.idx.subarray(0, d.m0)); idx.set(add, d.m0); idx.set(d.idx.subarray(d.m0), d.m0 + add.length); Object.assign(e, { idx, big, m: idx.length, m0: d.m0 + add.length, own: n });
    const colors = parts.map(q => q.color); e.paint = c => { const o = document.createElement('canvas'); o.width = W; o.height = H; const x = o.getContext('2d'); x.drawImage(c, 0, 0, W, W); colors.forEach((q, i) => { x.fillStyle = q || '#ccc'; x.fillRect(i % per * CELL, W + (i / per | 0) * CELL, CELL, CELL); }); images.forEach((im, i) => x.drawImage(im, i % wide * TILE, W + rows * CELL + (i / wide | 0) * TILE, TILE, TILE)); c.width = c.height = 0; return o; };
  } else e.own = n;
  for (let i = 1; i < p.length; i += 3) if (p[i] > top) top = p[i]; e.tall = Math.min(top * 1.04e-4, 1.7); return e;
}
