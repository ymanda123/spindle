// The song's record or DVD, tipped flat and turning, with the artist's figure sitting on it.
// An artist without a figure gets the song's cover standing on the disc instead.
import { FIGURES, figureFor, loadFigure } from './figure.js';
const SIZE = 1.6; // how large the figure is on the disc
const lerp = (a, b, k) => a + (b - a) * k, clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), bell = (v, w) => Math.exp(-(v / w) * (v / w));
const ease = k => (k = clamp(k), k * k * (3 - 2 * k)), back = k => (k = clamp(k) - 1, 1 + 2.4 * k * k * k + 1.4 * k * k);
const LIGHT = (v => v.map(a => a / Math.hypot(...v)))([.52, .80, .72]);
const MOON = [1, .55, .8];
const THEMES = {
  drive: ['star', 'gem'], disco: ['confetti'], ember: ['ember'], smoke: ['gem', 'star'], rain: ['drop'], aurora: ['star', 'flake'], coast: ['bubble'], meadow: ['petal'], warp: ['star'], plasma: ['ember', 'gem'], frost: ['flake'],
};

export function statueKit({ model, paint, noise, rng, norm, sub, cross }) {
  const add = (a, b, k = 1) => a.map((v, i) => v + b[i] * k);
  const TEX = {
    cloth: () => paint(128, 128, x => { const im = x.createImageData(128, 128); for (let i = 0; i < 16384; i++) { const v = 218 + 30 * (noise((i % 128) / 14, (i >> 7) / 14) - .5) + 26 * (Math.random() - .5); im.data.set([v, v, v, 255], i * 4); } x.putImageData(im, 0, 0); }),
    // White marble with grey veins, for a figure whose picture has a marble label.
    marble: () => paint(512, 512, x => {
      const r = rng(77), g = x.createImageData(512, 512); for (let i = 0; i < 512; i++) for (let j = 0; j < 512; j++) { const v = 236 - 26 * noise(j * .012 + 3, i * .012) * noise(j * .03, i * .03 + 9) - 5 * noise(j * .3, i * .3), k = (i * 512 + j) * 4; g.data[k] = v; g.data[k + 1] = v - 1; g.data[k + 2] = v - 3; g.data[k + 3] = 255; } x.putImageData(g, 0, 0);
      const vein = (px, py, a, w, n, ink) => { for (let i = 0; i < n; i++) { a += (r() - .5) * .75; const qx = px + Math.cos(a) * 11, qy = py + Math.sin(a) * 11, l = w * (1 - i / n) * (.5 + r()); x.strokeStyle = `rgba(96,94,100,${ink})`; x.lineWidth = l; x.beginPath(); x.moveTo(px, py); x.lineTo(qx, qy); x.stroke(); x.strokeStyle = `rgba(120,118,126,${ink * .13})`; x.lineWidth = l * 6; x.stroke(); px = qx; py = qy; if (w > 1.2 && r() < .13) vein(px, py, a + (r() < .5 ? -.8 : .8), w * .55, 14, ink * .8); } };
      x.lineCap = 'round'; for (let i = 0; i < 7; i++) vein(r() * 512, r() * 512, r() * 6.3, 1.8 + r() * 2.6, 30, .8);
      x.fillStyle = '#17161a'; x.beginPath(); x.arc(256, 256, 11, 0, 7); x.fill();
    }),
    groove: () => paint(4, 512, x => { for (let i = 0; i < 512; i++) { const gap = [70, 168, 251, 372].some(g => Math.abs(i - g) < 3), v = gap ? 22 : 120 + 110 * noise(i * .9, 1) * (i % 2 ? 1 : .55); x.fillStyle = `rgb(${v},${v},${v})`; x.fillRect(0, i, 4, 1); } }),
    bill: () => paint(256, 128, x => { x.fillStyle = '#cfe0c0'; x.fillRect(0, 0, 256, 128); for (let i = 0; i < 900; i++) { x.fillStyle = `rgba(50,110,70,${Math.random() * .16})`; x.fillRect(Math.random() * 256, Math.random() * 128, 18, 1); } x.strokeStyle = '#3d7a52'; x.lineWidth = 9; x.strokeRect(9, 9, 238, 110); x.lineWidth = 2; x.strokeRect(20, 20, 216, 88); x.fillStyle = '#7fae86'; x.beginPath(); x.ellipse(128, 64, 34, 40, 0, 0, 7); x.fill(); x.strokeStyle = '#2f6a45'; x.lineWidth = 3; x.stroke(); x.fillStyle = '#24563a'; x.font = '700 52px sans-serif'; x.textAlign = 'center'; x.fillText('♪', 128, 82); x.font = '700 26px sans-serif'; for (const [a, b] of [[44, 44], [212, 44], [44, 104], [212, 104]]) x.fillText('100', a, b); }),
    mirror: () => paint(256, 128, x => { x.fillStyle = '#23262e'; x.fillRect(0, 0, 256, 128); const r = rng(8); for (let j = 0; j < 16; j++) for (let i = 0; i < 32; i++) { const v = 90 + r() * 165 | 0; x.fillStyle = `rgb(${v},${v},${Math.min(255, v + 14)})`; x.fillRect(i * 8 + .8, j * 8 + .8, 6.4, 6.4); } }),
  };

  // ---------- discs, lights and falling things ----------
  const flat = (m, r0, r1, seg, col, tex) => { for (let j = 0; j < seg; j++) { const a = j / seg * 6.28318, b = (j + 1) / seg * 6.28318, p = (r, t) => [Math.cos(t) * r, 0, Math.sin(t) * r], uv = q => tex ? [.5 + q[0] / r1 / 2, .5 - q[2] / r1 / 2] : [0, 0], [A, B, C, D] = [p(r0, a), p(r1, a), p(r1, b), p(r0, b)]; m.tri(A, B, C, col(a, 0), [0, -9, 0], [uv(A), uv(B), uv(C)]).tri(A, C, D, col(b, 1), [0, -9, 0], [uv(A), uv(C), uv(D)]); } return m; };
  const wedge = f => { const m = model(), S = 288; for (let j = 0; j < S; j++) { const a = j / S * 6.28318, b = (j + 1) / S * 6.28318, p = (r, t) => [Math.cos(t) * r, 0, Math.sin(t) * r]; m.tri(p(.68, a), p(1.86, a), p(1.86, b), f((a + b) / 2), [0, -9, 0]).tri(p(.68, a), p(1.86, b), p(.68, b), f((a + b) / 2), [0, -9, 0]); } return m; };
  const hue = h => [0, 4, 2].map(k => clamp(Math.abs(((h * 6 + k) % 6 + 6) % 6 - 3) - 1));
  const BUILD = {
    disc() {
      const edge = (c, m) => m.lathe([[1.86, 0], [1.9, -.012], [1.9, -.035], [1.86, -.05], [.2, -.05]], 200, c), rows = Array.from({ length: 16 }, (_, i) => [lerp(.6, 1.86, i / 15), 0]);
      const near = (a, c) => { let d = (a - c) % 3.14159; if (d > 1.5708) d -= 3.14159; if (d < -1.5708) d += 3.14159; return d; };
      const Q = .82, plate = model().quad([-Q, .03, .026], [Q, .03, .026], [Q, .03 + 2 * Q, .026], [-Q, .03 + 2 * Q, .026], [1, 1, 1, 1], [0, 1, -9]);
      return {
        front: plate, sleeve: model().box(0, .01, 0, 2 * Q + .05, 2 * Q + .05, .045, [.09, .09, .1]),
        vinyl: edge([.05, .05, .06], model().lathe(rows, 200, [.15, .15, .17], 0, 0, 0, 1, 1)), label: flat(model(), .02, .63, 120, () => [1, 1, 1, .15], true),
        // Deep black vinyl around a softly lit marble label.
        black: edge([.03, .03, .036], model().lathe(rows, 200, [.05, .05, .058], 0, 0, 0, 1, 1)), stone: flat(model(), .02, .63, 120, () => [.95, .945, .89, .04], true), pin: model().lathe([[.03, 0], [.03, .05], [.012, .07]], 10, [.8, .8, .85]),
        dvd: edge([.7, .74, .8], model().lathe(rows.map(([r]) => [lerp(.42, 1.86, (r - .6) / 1.26), 0]), 200, [.5, .52, .58])), hub: flat(model(), .16, .42, 96, () => [.62, .68, .78, .1]),
        shineV: wedge(a => { const v = .5 * bell(near(a, 1.1), .16) + .22 * bell(near(a, 2.3), .1); return [v, v, v * 1.08, 1]; }), shineD: wedge(a => { let o = [0, 0, 0]; for (const [c, w, k] of [[1.15, .5, .62], [2.45, .34, .4]]) { const d = near(a, c); if (Math.abs(d) < w) { const z = hue(.78 * (d / w * .5 + .5)), q = k * Math.cos(d / w * 1.57); o = o.map((v, i) => v + z[i] * q); } } return [...o, 1]; }),
      };
    },
    bits() {
      const star = model(), p = (i, z) => { const a = i / 10 * 6.28318 + 1.5708, r = i % 2 ? .42 : 1; return [Math.cos(a) * r, Math.sin(a) * r, z]; }; for (let i = 0; i < 10; i++) star.tri([0, 0, .3], p(i, 0), p(i + 1, 0), [1, 1, 1, .45, 1], [0, 0, 0]).tri([0, 0, -.3], p(i, 0), p(i + 1, 0), [1, 1, 1, .45, 1], [0, 0, 0]);
      const gem = model(), g = (i, r, y) => [Math.cos(i / 8 * 6.28318) * r, y, Math.sin(i / 8 * 6.28318) * r]; for (let i = 0; i < 8; i++) { const c = [.75, .9, 1, .25 + (i % 3) * .15]; gem.quad(g(i, .55, .5), g(i + 1, .55, .5), g(i + 1, 1, .15), g(i, 1, .15), c, [0, 0, 0]).tri(g(i, 1, .15), g(i + 1, 1, .15), [0, -.95, 0], c, [0, 0, 0]).tri(g(i, .55, .5), g(i + 1, .55, .5), [0, .5, 0], [1, 1, 1, .5], [0, 0, 0]); }
      const bend = (w, h, c, k) => model().grid([-2, -1, 0, 1, 2].map(i => [-1, 1].map(j => [i / 2 * w, k * (i * i / 4 - .5), j * h])), c, q => [q[0], -5, q[2]], 1, 1);
      const bill = model(); [-2, -1, 0, 1].forEach(i => { const q = (a, j) => [a / 2, .16 * Math.sin(a * 1.4), j * .46], u = a => (a + 2) / 4; bill.tri(q(i, -1), q(i + 1, -1), q(i + 1, 1), [1, 1, 1, .2], [0, -9, 0], [[u(i), 0], [u(i + 1), 0], [u(i + 1), 1]]).tri(q(i, -1), q(i + 1, 1), q(i, 1), [1, 1, 1, .2], [0, -9, 0], [[u(i), 0], [u(i + 1), 1], [u(i), 1]]); });
      const beam = model(); for (let k = 0; k < 6; k++) { const a = k / 6 * 3.14159, c = Math.cos(a), s = Math.sin(a); for (let i = 0; i < 6; i++) for (const e of [-1, 1]) { const y = i * 2.4, w = .1 + y * .15, y2 = y + 2.4, w2 = .1 + y2 * .15, v = .22 * (1 - i / 6) ** 1.5, v2 = .22 * (1 - (i + 1) / 6) ** 1.5; const P = (x, yy, b) => [[x * c, -yy, x * s], b]; const t = [[P(0, y, v), P(e * w, y, 0), P(e * w2, y2, 0)], [P(0, y, v), P(e * w2, y2, 0), P(0, y2, v2)]]; for (const tr of t) for (const [q, b] of tr) beam.v.push(...q, 0, 1, 0, b, b, b, 1, 0, 0, 1); } }
      return { star, gem, bill, beam, petal: bend(1, .55, [1, .75, .82, .3, 2], .35), confetti: bend(.8, .5, [1, 1, 1, .35, 1], .1), confetti2: bend(.8, .5, [1, 1, 1, .35, 2], .1), bubble: model().ball(1, 10, [.75, .9, 1, .25]), ball: model().ball(1, 18, [.9, .9, .95, .15], 0, 0, 0, 2, 2), moon: model().ball(1, 40, [1, 1, 1, .7, 1], 0, 0, 0, 2, 1), drop: model().box(0, 0, 0, .025, 1, .025, [.6, .75, 1, 1]) };
    },
  };
  // A soft patch of shade where the figure sits.
  const shadow = () => { const m = model(); for (let j = 0; j < 24; j++) { const a = j / 24 * 6.28318, b = (j + 1) / 24 * 6.28318, p = t => [Math.cos(t) * .42, 0, .16 + Math.sin(t) * .5]; m.tri([0, 0, .16], p(a), p(b), [.02, .015, .03, 1], [0, -9, .16]); } return m; };
  return { TEX, BUILD, shadow };
}

// Aim and zoom so the whole disc and the whole figure sit between the buttons at the top and the
// controls at the bottom (head and foot, as shares of the height). For screens wider than a phone held upright.
function fit(eye, tip, tall, asp, head, foot) {
  const mid = lerp(.55, 0, tip), a = (1 - tip) * 1.5, r = 1.93 * lerp(.86, 1, tip), up = (y, z) => Math.atan2(y - eye[1], eye[2] - z);
  const low = up(mid - r * Math.sin(a) - .08, r * Math.cos(a)), top = Math.max(up(mid + r * Math.sin(a), -r * Math.cos(a)), up((tall + .1) * tip, 0));
  const over = 1 - 2 * clamp(head, 0, .3), under = 1 - 2 * clamp(foot, 0, .42);
  let lo = low - .6, hi = top + .6; const off = p => Math.tan(top - p) * under - Math.tan(p - low) * over;
  // off() falls as the view tips up, so halving finds the one tilt that puts both edges where they belong.
  if (over + under > .1) for (let i = 0; i < 24; i++) { const p = (lo + hi) / 2; off(p) > 0 ? lo = p : hi = p; }
  const p = (lo + hi) / 2, ty = Math.max(.15, (Math.tan(top - p) + Math.tan(p - low)) / (over + under), 1.05 * r / (eye[2] - .6) / asp);
  return { y: eye[1] + Math.tan(p) * eye[2], tan: ty * Math.min(1, asp) };
}

// The scene itself, drawn with the engine in ps2.js.
export function createStatue(kit, { put, glow, begin, sky, person, at, chain, RX, RY, RZ, hash, mixc, sc }) {
  const made = {}, G = n => made[n] ||= kit.BUILD[n]();
  let seen = 0, solid = 0, shown = 0, leaving = null, was = null, wall = 0, told = 0, left = null, key, born = 0, spin = 0, speed = 0, last = 0, faced = null, high = 1.4;
  return function (t, cx, info = {}) {
    // A new song: whoever is on the disc dissolves before the next one arrives.
    const now = performance.now(), gap = now - wall; wall = now;
    if (was && info.age == null && info.key !== was.key && leaving == null && shown > .05 && (gap < 400 || info.thaw)) leaving = t;
    if (leaving != null && t - leaving < .9) info = { ...was, playing: false, left: 0 }; else { if (leaving != null) { leaving = null; solid = shown = 0; } was = info; }
    const f = info.figure ? FIGURES.find(q => q.id === info.figure) : info.figure === '' ? null : figureFor(info.artist, info.title, info.album), body = f && loadFigure(f), A = cx.A, B = cx.B, disc = G('disc'), bits = G('bits'), dvd = info.medium === 'dvd';
    const dt = clamp(t - last, 0, .1); last = t;
    if (key !== info.key) { key = info.key; born = t; spin = 0; faced = null; } if (info.age != null) { born = t - info.age; if (faced == null) faced = 0; }
    const age = t - born, tip = ease((age - .35) / 1.5), ready = f && !body.failed ? !!body.data : !!info.cover, going = info.playing !== false;
    speed += ((going ? age < 1.9 ? 3.4 : .85 : 0) - speed) * (1 - Math.exp(-dt * (going ? 2.4 : 3.2))); spin += speed * dt; if (faced == null && age > 1.55) faced = spin + speed * .5 + .15; if (info.spin != null) { spin = info.spin; faced = 0; }
    if (!ready) seen = t; else if (info.age != null || !seen) seen = t - 9;
    // It arrives as a hologram, turns solid from the feet up, and turns back when the song is about to end.
    if (info.left !== left) { left = info.left; told = t; } const rest = left == null ? 99 : left - (going ? t - told : 0), since = Math.min(age - 1.55, t - seen), ending = leaving != null || rest < 3.6;
    if (info.age != null) { solid = info.solid ?? 1; shown = info.shown ?? (since > 0 ? 1 : 0); }
    else { const to = !ending && since > 1 ? 1 : 0, quick = leaving != null ? .6 : 2.4; solid = clamp(solid + clamp(to - solid, -dt / quick, dt / quick)); shown = clamp(shown + (since > 0 && (!ending || solid > .02) ? dt / .7 : -dt / (leaving != null ? .25 : .8))); }
    const up = back(shown), H = ease(solid);
    const beams = f?.beams || [sc(A, .8), sc(B, .8), sc(mixc(A, B, .5), .8)], haze = f ? sc(mixc(beams[0], beams[1], .4), .15) : sc(mixc(A, B, .25), .16);
    sky(haze, sc(haze, .16), sc(haze, .22), .5, t * .001);
    // A longer lens than the game worlds, so the figure keeps its proportions on a tall phone.
    // The whole disc stays in view, with the figure small on it like a statue.
    const eye = [.3 * Math.sin(t * .13), lerp(1.6, 4.3, tip), lerp(9.6, 8.9, tip)];
    // How tall whatever stands on the disc is, followed gently so the view never jumps.
    const tall = f && !body.failed ? body.data ? SIZE * (f.size || 1) * body.data.tall : high : 1.72; high = info.age != null ? tall : high + (tall - high) * (1 - Math.exp(-dt * 2.2));
    const view = cx.asp > .65 ? fit(eye, tip, high, cx.asp, info.head || 0, info.foot || 0) : { y: lerp(.75, .45, tip), tan: lerp(.2, .215, tip) }, broad = cx.asp > .65 ? clamp(view.tan * Math.max(1, cx.asp) / .37, 1, 2.4) : 1;
    begin({ eye, to: [0, view.y, 0], roll: 0, clip: [4, 40], tan: view.tan, fog: sc(haze, .7), near: 12, far: 40, light: [.35, .75, .85], lc: [.92, .88, .84], amb: mixc([.44, .44, .5], sc(beams[0], .5), .22) });
    // Room: soft party lights, turning beams, and a moon or mirrorball where it fits.
    const back_ = []; for (let i = 0; i < 16; i++) { const c = beams[i % 3]; back_.push([(hash(i) - .5) * 15 * broad + Math.sin(t * .17 + i) * .8, hash(i + 40) * 9 - 2.6 + Math.cos(t * .13 + i * 2) * .5, -7 - hash(i + 80) * 5, 1 + hash(i + 20) * 1.7, c, .13 + .08 * Math.sin(t * .6 + i * 1.7)]); }
    if (f?.moon) { put(bits.moon, chain(at(-2.7, 4.3, -9, 2.2), RY(t * .04)), { tex: 'cloth', tint: MOON }); back_.push([-2.7, 4.3, -8.8, 4.6, MOON, .3]); } glow(back_);
    for (let i = 0; i < 6; i++) put(bits.beam, chain(at((i - 2.5) * 1.5 * broad, 6.4, -4.6 - (i % 2)), RZ(.42 * Math.sin(t * .32 + i * 1.3) + (i - 2.5) * -.07), RX(.12 * Math.sin(t * .27 + i))), { alpha: .85, add: 1, tint: beams[i % 3] });
    if (f?.ball || info.mood === 'disco') { put(bits.ball, chain(at(1.55, 4.05, -3.4, .62), RY(t * .35)), { tex: 'mirror', shine: .7 }); put(bits.drop, at(1.55, 4.6, -3.4, 1, 5, 1), {}); const g = []; for (let i = 0; i < 9; i++) { const a = t * .35 + i * 2.4, e = Math.cos(a); if (e > 0) g.push([1.55 + Math.sin(a) * .6, 4.05 + (hash(i) - .5) * .9, -2.85, .24, [1, 1, 1], e * .55, .5]); } glow(g); }

    // Money, stars, petals and so on, drifting down slowly around the disc.
    const kinds = f?.rain || THEMES[info.mood] || THEMES.aurora, sprites = [], size = { bill: .2, gem: .09, star: .1, petal: .1, confetti: .085, bubble: .13 }, tex = { bill: 'bill' };
    for (let i = 0; i < 46 * Math.min(broad, 1.7); i++) { const k = kinds[i % kinds.length], v = (k === 'drop' ? 3 : k === 'bubble' ? -.3 : .36) * (.7 + hash(i + 7) * .6), y = 5.6 - (((t * v + hash(i + 3) * 8.4) % 8.4) + 8.4) % 8.4; let x = (hash(i + 11) - .5) * 8.4 * broad + .25 * Math.sin(t * .5 + i), z = 1.7 - hash(i + 23) * 6; const r = Math.hypot(x, z); if (r < 1.15) { x *= 1.15 / r; z *= 1.15 / r; } if (Math.hypot(x, z) < 2 && y < .1) continue;
      if (k === 'flake' || k === 'ember') { sprites.push([x, k === 'ember' ? -y + 3 : y, z, k === 'ember' ? .09 : .08, k === 'ember' ? [1, .5, .18] : [.9, .95, 1], .8 * (.6 + .4 * Math.sin(t * 1.3 + i))]); continue; }
      if (k === 'drop') { put(bits.drop, at(x, y, z, 1, .28, 1), { alpha: .45, add: 1 }); continue; }
      const M = chain(at(x, y, z, size[k] * (.8 + hash(i + 31) * .5)), RY(i + t * (.25 + hash(i) * .3)), RX(.5 * Math.sin(t * .5 + i) + (k === 'bill' ? .5 : i)), RZ(.4 * Math.sin(t * .4 + i * 2)));
      put(bits[k === 'confetti' && i % 4 > 1 ? 'confetti2' : k], M, { tex: tex[k], shine: k === 'gem' ? .8 : k === 'bubble' ? .6 : k === 'star' ? .25 : 0, alpha: k === 'bubble' ? .35 : 1, ...(f ? { tint: beams[i % 3] } : {}) }); }

    // The disc starts face-on, then tips flat; the figure rises out of the middle and turns with it.
    const float = .03 * Math.sin(t * .8), D = chain(at(0, lerp(.55, 0, tip) + float, 0, lerp(.86, 1, tip)), RX((1 - tip) * 1.5), RZ(.012 * Math.sin(t * .5))), S = chain(D, RY(-spin));
    glow([[0, -.35, 0, 3.1, beams[0], .16]]);
    if (dvd) { put(disc.dvd, S, { tex: 'white', shine: .4 }); put(disc.hub, chain(S, at(0, .001, 0)), { alpha: .5, shine: .4 }); } else { put(f?.marble ? disc.black : disc.vinyl, S, { tex: 'groove', shine: f?.marble ? .07 : .13 }); put(f?.marble ? disc.stone : disc.label, chain(S, at(0, lerp(.03, .006, tip), 0)), { tex: f?.marble ? 'marble' : info.label || 'white' }); put(disc.pin, S, { shine: .6 }); }
    put(dvd ? disc.shineD : disc.shineV, chain(D, at(0, lerp(.045, .009, tip), 0)), { alpha: dvd ? .8 : f?.marble ? .5 : .7, add: 1 });
    // A fainter gleam that is part of the disc itself, so you can see it turn under the figure.
    put(dvd ? disc.shineD : disc.shineV, chain(S, at(0, lerp(.047, .011, tip), 0)), { alpha: dvd ? .45 : f?.marble ? .26 : .4, add: 1 });
    const under = () => put(dvd ? disc.dvd : disc.vinyl, S);
    if (shown > .01) {
      const y = lerp(.55, 0, tip) + float + .004;
      if (f && body.data) {
        const F = chain(at(0, y, 0), RY(faced - spin), at(0, 0, 0, SIZE * (f.size || 1))), holo = mixc([.22, .80, 1], beams[0], .22);
        if (H < 1) glow([[0, y + .1, 0, 1.4, holo, .5 * (1 - H) * shown], [0, y + .65, 0, 1.7, holo, .16 * (1 - H) * shown]]);
        person(body.data, F, { eye, light: LIGHT, a: beams[0], b: beams[1], floor: beams[2], y, holo, solid: H, fade: shown, tall: SIZE * (f.size || 1) * body.data.tall, mirror: f.marble && !dvd ? .52 : .30, matte: f.marble && !dvd ? .63 * lerp(.86, 1, tip) : 0, t, step: info.step, lite: info.lite, under });
        if (H < 1) put(bits.beam, chain(at(0, y, 0, .9, .13, .9), RX(Math.PI)), { alpha: .6 * (1 - H) * shown, add: 1, tint: holo });
      } else {
        const C = chain(S, RY(faced || 0), at(0, .012, 0, up));
        put(disc.sleeve, C, { shine: .12 }); if (info.cover) put(disc.front, C, { tex: info.cover, flat: true }); if (info.cover) put(disc.front, chain(C, RY(Math.PI)), { tex: info.cover, flat: true });
      }
    }
    glow(sprites);
    return leaving != null || (f && !body.failed ? !body.data : !info.cover) || t - seen < 4 || age < 4; // Still arriving or leaving, so keep drawing.
  };
}
