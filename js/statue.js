// A small figure sitting on the record or DVD, turning with it. Figures are stylised toys: a listed artist gets a
// signature look (hair, glasses, outfit), and everyone else a plain statue in the cover's colours.
const lerp = (a, b, k) => a + (b - a) * k, clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), bell = (v, w) => Math.exp(-(v / w) * (v / w));
const ease = k => (k = clamp(k), k * k * (3 - 2 * k)), back = k => (k = clamp(k) - 1, 1 + 2.4 * k * k * k + 1.4 * k * k);
export const FIGURES = [
  { id: 'future', match: /^future$/i, rain: ['bill', 'bill', 'gem'], beams: [[.62, .3, 1], [.2, .9, .55], [1, .3, .6]], haze: [.11, .05, .2] },
  { id: 'dua', match: /^dua lipa$/i, rain: ['star', 'confetti'], beams: [[1, .4, .75], [.45, .5, 1], [1, .75, .4]], haze: [.17, .04, .16], moon: [1, .55, .8], ball: true },
  { id: 'charli', match: /^charli\s*xcx$/i, rain: ['confetti', 'star'], beams: [[.62, 1, .12], [.75, .68, 1], [1, 1, 1]], haze: [.1, .13, .1] },
];
export const figureFor = artist => FIGURES.find(f => (artist || '').split(/,|&|\bfeat\.?\b|\bft\.?\b/i).some(a => f.match.test(a.trim())));
const THEMES = {
  drive: ['star', 'gem'], disco: ['confetti'], ember: ['ember'], smoke: ['gem', 'star'], rain: ['drop'], aurora: ['star', 'flake'], coast: ['bubble'], meadow: ['petal'], warp: ['star'], plasma: ['ember', 'gem'], frost: ['flake'],
};

export function statueKit({ model, paint, noise, rng, norm, sub, cross }) {
  const add = (a, b, k = 1) => a.map((v, i) => v + b[i] * k);
  // Sweep a round section along points, rounding the corners first.
  function sweep(m, pts, rs, col, seg = 10, sub_ = 4, flat = 1) {
    const P = [], R = [], n = pts.length - 1;
    for (let i = 0; i < n; i++) for (let k = 0; k < sub_; k++) { const t = k / sub_, a = pts[Math.max(0, i - 1)], b = pts[i], c = pts[i + 1], d = pts[Math.min(n, i + 2)]; P.push(b.map((_, q) => .5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t * t * t))); R.push(lerp(rs[i], rs[i + 1], t)); }
    P.push(pts[n]); R.push(rs[n]); const N = P.length - 1, d0 = norm(sub(P[1], P[0])), d1 = norm(sub(P[N], P[N - 1]));
    P.unshift(add(P[0], d0, -R[0] * .55)); R.unshift(R[0] * .3); P.push(add(P[N + 1], d1, R[N + 1] * .55)); R.push(R[N + 1] * .3);
    let pq = norm(cross(d0, Math.abs(d0[1]) > .8 ? [0, 0, 1] : [0, 1, 0])); const g = P.map((p, i) => { const d = norm(sub(P[Math.min(P.length - 1, i + 1)], P[Math.max(0, i - 1)])), h = pq[0] * d[0] + pq[1] * d[1] + pq[2] * d[2], q = pq = norm(add(pq, d, -h)), k = cross(d, q); return Array.from({ length: seg + 1 }, (_, j) => { const a = j / seg * 6.28318, c = Math.cos(a) * R[i], s = Math.sin(a) * R[i] * flat; return p.map((v, x) => v + q[x] * c + k[x] * s); }); });
    return m.grid(g, typeof col === 'function' ? (p, nn, i) => col(clamp((i - 1) / (P.length - 3)), p) : col, (p, i) => P[i], 2, pts.length, true);
  }
  function tube(m, rings, col, seg = 20) { return m.grid(rings.map(([x, y, z, a, b]) => Array.from({ length: seg + 1 }, (_, j) => { const t = j / seg * 6.28318; return [x + a * Math.cos(t), y, z + b * Math.sin(t)]; })), col, (p, i) => [rings[i][0], rings[i][1], rings[i][2]], 3, 3, true); }
  function hand(m, w, dir, nor, col, curl = .5, r = 1) {
    dir = norm(dir); const side = norm(cross(dir, nor)); nor = cross(side, dir); const at = (d, s, n) => add(add(add(w, dir, d * r), side, s * r), nor, n * r);
    sweep(m, [at(-.01, 0, 0), at(.03, 0, 0), at(.058, 0, 0)], [.026 * r, .034 * r, .031 * r], col, 8, 2, .62);
    for (let i = 0; i < 4; i++) { const s = (i - 1.5) * .0165, l = [.9, 1.06, 1, .8][i]; sweep(m, [at(.06, s, 0), at(.06 + .03 * l * (1 - curl * .3), s, .022 * curl), at(.06 + .05 * l * (1 - curl), s, .05 * curl)], [.0098 * r, .0092 * r, .0078 * r], col, 6, 2); }
    sweep(m, [at(.012, .026, .004), at(.036, .044, .014), at(.056, .04, .03)], [.0115 * r, .0105 * r, .009 * r], col, 6, 2);
  }
  // ---------- heads ----------
  const curve = (ks, y) => { for (let i = 1; i < ks.length; i++) if (y <= ks[i][0]) { const t = clamp((y - ks[i - 1][0]) / (ks[i][0] - ks[i - 1][0])); return ks[i - 1].map((v, q) => lerp(v, ks[i][q], (t * t * (3 - 2 * t) + t) / 2)); } return ks[ks.length - 1]; };
  // height, half width, front depth, back depth
  const SKULL = [[-.138, .012, .07, -.03], [-.13, .034, .09, -.01], [-.108, .06, .1, .03], [-.08, .076, .1, .055], [-.04, .089, .099, .088], [0, .096, .096, .108], [.04, .099, .1, .118], [.08, .091, .089, .108], [.112, .066, .058, .076], [.13, .036, .026, .04], [.138, .008, .002, .008]];
  const shell = (a, y, k = 0, jaw = 1) => { const [, w, f, b] = curve(SKULL, y), c = Math.cos(a), s = Math.sin(a), n = y < -.02 ? lerp(1, jaw, clamp((-.02 - y) / .06)) : 1; return [(w * n + k) * Math.sign(c) * Math.abs(c) ** .94, y, (s > 0 ? f + k : b + k) * Math.sign(s) * Math.abs(s) ** .9]; };
  function head(m, o, col = [1, 1, 1]) {
    const R = 40, C = 44, A = Array.from({ length: C + 1 }, (_, j) => { const s = j / C * 2 - 1; return 1.5708 + 3.14159 * (s * .42 + s * s * s * .58); });
    const g = Array.from({ length: R + 1 }, (_, i) => { const y = -.138 * Math.cos(i / R * 3.14159); return A.map(a => { const p = shell(a, y, 0, o.jaw || 1), x = p[0], q = Math.abs(x); if (Math.sin(a) > 0) { const k = o.soft || 1, nr = y > -.047 ? ease((.02 - y) / .067) : ease((y + .062) / .015); p[2] += k * ((o.nose || .027) * bell(x, .0125 + .004 * nr) * nr + (o.wing || .007) * bell(q - .0135, .008) * bell(y + .05, .009) - .011 * bell(q - .036, .018) * bell(y - .001, .013) + .006 * bell(q - .034, .024) * bell(y - .025, .009) + .0095 * bell(x, .023) * (bell(y + .0735, .0058) + 1.12 * bell(y + .0865, .0068)) - .003 * bell(x, .03) * bell(y + .1, .006) + .0055 * bell(q - .053, .018) * bell(y + .03, .018) + .008 * bell(x, .021) * bell(y + .121, .012)); } return p; }); });
    const v0 = m.v.length; m.grid(g, col, p => [0, p[1] * .7, 0], 1, 1, true);
    for (let i = v0; i < m.v.length; i += 13) { let a = Math.atan2(m.v[i + 2], m.v[i]) - 1.5708; if (a < -3.14159) a += 6.28318; m.v[i + 10] = .5 + a / 6.28318; m.v[i + 11] = (m.v[i + 1] + .14) / .28; }
    for (const s of [-1, 1]) sweep(m, [[s * .092, .018, -.008], [s * .106, .012, -.014], [s * .103, -.012, -.01], [s * .092, -.028, -.002]], [.007, .012, .01, .006], o.ear || col, 6, 3);
    for (let i = m.v.length - 13; i >= v0; i -= 13) if (Math.abs(m.v[i]) > .0905 && m.v[i + 1] < .03 && m.v[i + 1] > -.045 && o.ear) { m.v[i + 10] = .5; m.v[i + 11] = .8; }
  }
  function cap(m, col, o) {
    const C = 40, R = 12; m.grid(Array.from({ length: R + 1 }, (_, i) => Array.from({ length: C + 1 }, (_, j) => { const a = j / C * 6.28318, s = Math.sin(a), y0 = s > 0 ? lerp(o.side, o.front, s ** (o.sharp || 2.2)) : lerp(o.side, o.back, (-s) ** .45), y = lerp(y0, .1375, 1 - (1 - i / R) ** 1.25), k = (o.thick || .012) * Math.min(1, i / 1.5 + .25) * (1 + (o.rough || .25) * (noise(j * 1.3, i * .35) - .5) * 2); const p = shell(a, y, k); if (y > .1) p[1] += k * (y - .1) / .038; return p; })), col, () => [0, .02, 0], 10, 1, true);
  }
  function face(o) {
    return () => paint(1024, 512, x => {
      const X = v => 512 + Math.asin(clamp(v / .1, -1, 1)) * 163, Y = v => (.14 - v) / .28 * 512, rgb = (c, k = 1, a = 1) => `rgba(${c.map(v => Math.min(255, v * 255 * k) | 0)},${a})`, S = o.skin;
      x.fillStyle = rgb(S); x.fillRect(0, 0, 1024, 512);
      const blob = (cx, cy, rx, ry, c) => { x.save(); x.translate(X(cx), Y(cy)); x.scale(rx * 1700, ry * 1829); const g = x.createRadialGradient(0, 0, 0, 0, 0, 1); g.addColorStop(0, c); g.addColorStop(1, c.replace(/[\d.]+\)$/, '0)')); x.fillStyle = g; x.fillRect(-1, -1, 2, 2); x.restore(); };
      blob(0, .06, .07, .035, rgb(S, 1.16, .5)); blob(0, -.03, .012, .04, rgb(S, 1.22, .55)); blob(0, -.12, .05, .018, rgb(S, .72, .5)); for (const s of [-1, 1]) { blob(s * .088, -.05, .03, .07, rgb(S, .62, .55)); blob(s * .037, .006, .024, .015, rgb(o.shadow || S, .7, o.shadow ? .6 : .45)); blob(s * .05, -.032, .026, .02, o.blush || rgb(S, 1.12, .4)); blob(s * .011, -.054, .009, .006, rgb(S, .38, .8)); blob(s * .017, -.03, .008, .03, rgb(S, .72, .4)); }
      if (o.beard) { for (let i = 0; i < 2600; i++) { const u = (Math.random() - .5) * .19, v = -.135 + Math.random() * .085, q = Math.abs(u), ch = v < -.102 + bell(q, .03) * -.004 + q * q * 7, mu = Math.abs(v + .0635 + q * .16) < .0048 && q < .031; if (ch || mu) { x.fillStyle = `rgba(24,14,10,${mu ? .75 : .42})`; x.fillRect(X(u), Y(v), 3, 3); } } }
      for (const s of [-1, 1]) {
        const e = (u, v) => [X(s * u), Y(v)], line = (...p) => { x.beginPath(); x.moveTo(...e(...p[0])); x.bezierCurveTo(...e(...p[1]), ...e(...p[2]), ...e(...p[3])); };
        const t = o.tilt || 0; x.fillStyle = '#f3ece6'; line([.0195, -.001], [.026, .0095], [.043, .0105], [.054, .002 + t]); x.bezierCurveTo(...e(.046, -.0065), ...e(.03, -.0085), ...e(.0195, -.001)); x.fill(); x.save(); x.clip();
        x.fillStyle = rgb(o.eye || [.25, .14, .08]); x.beginPath(); x.ellipse(...e(.0365, .0015), 13.5, 14.5, 0, 0, 7); x.fill(); x.fillStyle = '#070505'; x.beginPath(); x.ellipse(...e(.0365, .0015), 6.5, 7, 0, 0, 7); x.fill(); x.fillStyle = 'rgba(0,0,0,.28)'; x.fillRect(X(s * .037) - 40, Y(.012), 80, 9); x.restore(); x.fillStyle = '#fff'; x.beginPath(); x.arc(X(s * .0365) - 5, Y(.0052), 2.8, 0, 7); x.fill();
        x.strokeStyle = '#120b0a'; x.lineCap = 'round'; x.lineWidth = o.liner || 3; line([.019, -.0015], [.026, .0098], [.043, .0108], [.0555, .003 + t * 1.6]); x.stroke(); if (o.liner > 4) { x.lineWidth = 3; line([.05, .006 + t], [.054, .005 + t], [.058, .007 + t * 2], [.061, .01 + t * 2]); x.stroke(); } x.lineWidth = 1.4; line([.024, -.006], [.032, -.009], [.044, -.0075], [.053, .001 + t]); x.stroke();
        x.fillStyle = rgb(o.brow || [.08, .05, .04], 1, .92); const b = o.arch || 0; x.beginPath(); x.moveTo(...e(.0155, .0235)); x.bezierCurveTo(...e(.028, .029 + b), ...e(.042, .033 + b), ...e(.0615, .023 + b)); x.bezierCurveTo(...e(.044, .027 + b), ...e(.03, .0225 + b * .6), ...e(.0165, .018)); x.fill();
      }
      const L = o.lip, q = (u, v) => [X(u), Y(v)]; x.fillStyle = rgb(L, .82); x.beginPath(); x.moveTo(...q(-.0265, -.0775)); x.bezierCurveTo(...q(-.014, -.0705), ...q(-.006, -.0665), ...q(0, -.0695)); x.bezierCurveTo(...q(.006, -.0665), ...q(.014, -.0705), ...q(.0265, -.0775)); x.fill(); x.fillStyle = rgb(L); x.beginPath(); x.moveTo(...q(-.0265, -.0775)); x.bezierCurveTo(...q(-.012, -.097), ...q(.012, -.097), ...q(.0265, -.0775)); x.fill();
      blob(0, -.0865, .012, .0035, rgb(L, 1.5, .55)); x.strokeStyle = 'rgba(40,12,12,.85)'; x.lineWidth = 2.4; x.beginPath(); x.moveTo(...q(-.0275, -.077)); x.bezierCurveTo(...q(-.01, -.0795), ...q(.01, -.0795), ...q(.0275, -.077)); x.stroke();
    });
  }
  const FUT = [.5, .34, .235], DUA = [.88, .67, .55], CHA = [.85, .66, .54];
  const TEX = {
    faceFuture: face({ skin: FUT, lip: [.52, .3, .25], beard: true, eye: [.2, .11, .07], blush: 'rgba(170,110,70,.25)' }),
    faceDua: face({ skin: DUA, lip: [.72, .32, .33], eye: [.24, .16, .1], liner: 6.5, tilt: .0022, arch: .0035, brow: [.17, .1, .07], shadow: [.45, .26, .22], blush: 'rgba(214,120,110,.38)' }),
    faceCharli: face({ skin: CHA, lip: [.7, .34, .33], eye: [.22, .13, .08], liner: 5, tilt: .001, arch: .001, brow: [.09, .06, .05], shadow: [.5, .34, .28], blush: 'rgba(206,120,104,.34)' }),
    hair: () => paint(256, 64, x => { for (let i = 0; i < 256; i++) { const v = 120 + 135 * (noise(i * .6, 3) * .6 + noise(i * .17, 9) * .4); x.fillStyle = `rgb(${v},${v},${v})`; x.fillRect(i, 0, 1, 64); } }),
    cloth: () => paint(128, 128, x => { const im = x.createImageData(128, 128); for (let i = 0; i < 16384; i++) { const v = 218 + 30 * (noise((i % 128) / 14, (i >> 7) / 14) - .5) + 26 * (Math.random() - .5); im.data.set([v, v, v, 255], i * 4); } x.putImageData(im, 0, 0); }),
    groove: () => paint(4, 512, x => { for (let i = 0; i < 512; i++) { const gap = [70, 168, 251, 372].some(g => Math.abs(i - g) < 3), v = gap ? 22 : 120 + 110 * noise(i * .9, 1) * (i % 2 ? 1 : .55); x.fillStyle = `rgb(${v},${v},${v})`; x.fillRect(0, i, 4, 1); } }),
    bill: () => paint(256, 128, x => { x.fillStyle = '#cfe0c0'; x.fillRect(0, 0, 256, 128); for (let i = 0; i < 900; i++) { x.fillStyle = `rgba(50,110,70,${Math.random() * .16})`; x.fillRect(Math.random() * 256, Math.random() * 128, 18, 1); } x.strokeStyle = '#3d7a52'; x.lineWidth = 9; x.strokeRect(9, 9, 238, 110); x.lineWidth = 2; x.strokeRect(20, 20, 216, 88); x.fillStyle = '#7fae86'; x.beginPath(); x.ellipse(128, 64, 34, 40, 0, 0, 7); x.fill(); x.strokeStyle = '#2f6a45'; x.lineWidth = 3; x.stroke(); x.fillStyle = '#24563a'; x.font = '700 52px sans-serif'; x.textAlign = 'center'; x.fillText('♪', 128, 82); x.font = '700 26px sans-serif'; for (const [a, b] of [[44, 44], [212, 44], [44, 104], [212, 104]]) x.fillText('100', a, b); }),
    mirror: () => paint(256, 128, x => { x.fillStyle = '#23262e'; x.fillRect(0, 0, 256, 128); const r = rng(8); for (let j = 0; j < 16; j++) for (let i = 0; i < 32; i++) { const v = 90 + r() * 165 | 0; x.fillStyle = `rgb(${v},${v},${Math.min(255, v + 14)})`; x.fillRect(i * 8 + .8, j * 8 + .8, 6.4, 6.4); } }),
  };

  // ---------- figures: { body, head, hair, shiny } plus where the head sits ----------
  const NECK = [0, .845, .03], neck = (m, c) => sweep(m, [[0, .6, -.01], [0, .69, 0], [0, .765, .018]], [.056, .05, .048], c, 12, 2);
  const shoe = (m, a, b, c, sole) => { sweep(m, [a, add(a, sub(b, a), .5), b], [.042, .046, .034], c, 8, 3, .8); sweep(m, [add(a, [0, -.026, 0]), add(b, [0, -.02, 0])], [.044, .038], sole, 8, 2, .35); };
  const torso = (m, col, w = 1, waist = 1, chest = 0) => {
    const k = [[0, .0, 0, .1, .08], [0, .035, 0, .168 * w, .13], [0, .12, 0, .172 * w, .135], [0, .2, 0, .16 * w * waist, .122], [0, .3, .004, .142 * w * waist, .105], [0, .4, .01 + chest * .5, .158 * w, .115 + chest * .5], [0, .47, .012 + chest * .5, .178 * w, .12 + chest * .5], [0, .54, .004, .19 * w, .105], [0, .583, -.004, .16 * w, .088], [0, .62, -.006, .085, .066], [0, .637, -.004, .058, .054]], o = [];
    for (let i = 0; i < k.length - 1; i++) for (let j = 0; j < 5; j++) { const t = j / 5, A = k[Math.max(0, i - 1)], B = k[i], C = k[i + 1], D = k[Math.min(k.length - 1, i + 2)]; o.push(B.map((_, q) => .5 * (2 * B[q] + (C[q] - A[q]) * t + (2 * A[q] - 5 * B[q] + 4 * C[q] - D[q]) * t * t + (3 * B[q] - A[q] - 3 * C[q] + D[q]) * t * t * t))); }
    return tube(m, [...o, k[k.length - 1]], col, 32);
  };
  const legs = (m, col, shoeC, sole, r = 1) => {
    sweep(m, [[-.09, .1, .03], [-.15, .3, .2], [-.165, .43, .33], [-.155, .24, .4], [-.15, .06, .42]], [.092 * r, .084 * r, .07 * r, .056 * r, .05 * r], col, 12, 4); shoe(m, [-.15, .04, .4], [-.17, .032, .56], shoeC, sole);
    sweep(m, [[.09, .09, .03], [.24, .1, .2], [.31, .1, .32], [.17, .085, .42], [.02, .07, .45]], [.092 * r, .086 * r, .07 * r, .056 * r, .049 * r], col, 12, 4); shoe(m, [.0, .062, .455], [-.09, .045, .56], shoeC, sole);
  };
  const FIG = {
    future() {
      const J = [.15, .175, .175], W = [.92, .93, .9], P = [.5, .4, .92], b = model(), h = model(), hd = model(), s = model(), gl = model(), r = rng(31);
      torso(b, p => p[2] > .05 && Math.abs(p[0]) < .024 && p[1] > .06 ? W : p[1] < .1 ? P : p[1] > .6 ? [.1, .12, .12] : J, 1.12);
      const slv = t => t > .22 && t < .27 || t > .3 && t < .35 ? W : t > .955 ? P : t > .82 && t < .87 || t > .9 && t < .94 ? W : J;
      for (const q of [-1, 1]) { sweep(b, [[q * .155, .545, -.004], [q * .24, .515, 0], [q * .29, .42, .03], [q * .3, .33, .1], [q * .19, .42, .21], [q * .085, .5, .262]], [.066, .072, .067, .059, .05, .042], slv, 14, 8); hand(b, [q * .075, .508, .268], [-q * .55, .75, .1], [-q * .5, 0, -1], FUT, .8, 1.15); for (const y of [.18, .3, .42]) s.box(q * .045, y, .118 + (y > .35 ? .012 : 0) - (y < .35 && y > .25 ? .012 : 0), .026, .016, .02, [.85, .87, .9]); }
      legs(b, [.16, .18, .26], [.93, .93, .95], P, 1.05); neck(b, FUT); head(hd, { ear: FUT, jaw: 1.06, nose: .025, wing: .011 });
      s.ball(.012, 5, [.35, 1, .9, .2], -.035, .585, .315).ball(.011, 5, [.8, .9, 1, .2], .03, .57, .32);
      const f = model(); for (let i = 0; i < 11; i++) { const a = (i - 5) * .2, c = Math.cos(a), n = Math.sin(a), z = .275 + i * .0022, o = [0, .52], p = (u, v) => [o[0] + u * c + v * n, o[1] + v * c - u * n, z + v * .16]; f.tri(p(-.036, .03), p(-.036, .2), p(.036, .2), [1, 1, 1, .15], [0, .5, 0], [[0, 0], [1, 0], [1, 1]]).tri(p(-.036, .03), p(.036, .2), p(.036, .03), [1, 1, 1, .15], [0, .5, 0], [[0, 0], [1, 1], [0, 1]]); }
      cap(h, [.055, .045, .045], { front: .083, side: .02, back: -.09, thick: .014, rough: .5 });
      for (let i = 0; i < 92; i++) { const front = i > 74, a = front ? 1.5708 + (r() - .5) * 1.5 : 1.5708 + (.62 + r() * 5.04), y = front ? .1 + r() * .03 : .02 + r() * .11, p = shell(a, y, .012), o = [Math.cos(a), 0, Math.sin(a)], l = front ? .05 + r() * .03 : .13 + r() * .11, e = front ? [p[0] * 1.5 + (r() - .5) * .08, p[1] + .035, p[2] - .05] : add(add(p, o, .03 + r() * .022), [0, -l, 0]); const mid = add(add(p, o, front ? .01 : .034 + r() * .016), [0, front ? .035 : .022 - l * .3, front ? -.015 : 0]); if (!front && e[2] > .045) e[0] *= 1.12; const v = .5 + r() * .7; sweep(h, [p, mid, e], [.0095, .0092, .007], [.07 * v, .055 * v, .052 * v], 5, 3); }
      const g = model(); for (const q of [-1, 1]) { g.box(q * .037, -.0185, .114, .054, .037, .006, [.24, .18, .62, .12]); for (const [x, y, w, hh] of [[.037, .017, .064, .008], [.037, -.024, .06, .0065], [.0075, -.022, .0065, .043], [.0665, -.022, .0065, .043]]) gl.box(q * x, NECK[1] + y, NECK[2] + .115, w, hh, .009, [.02, .02, .025]); sweep(gl, [[q * .069, NECK[1] + .013, NECK[2] + .113], [q * .101, NECK[1] + .014, NECK[2] + .06], [q * .106, NECK[1] + .012, NECK[2] - .005]], [.0042, .0042, .0036], [.02, .02, .025], 5, 3); } gl.box(0, NECK[1] + .008, NECK[2] + .118, .016, .008, .008, [.02, .02, .025]);
      return { body: b, head: hd, tex: 'faceFuture', hair: h, shiny: s, worn: gl, lens: g, extra: f, extraTex: 'bill' };
    },
    dua() {
      const K = [.94, .5, .7], W = [.95, .94, .95], b = model(), h = model(), hd = model(), s = model(), r = rng(17), H = v => [.95 * v, .83 * v, .5 * v];
      torso(b, p => p[1] < .13 ? [.2, .27, .45] : p[1] > .575 ? [1, .82, .9] : p[1] < .165 ? [1, .8, .89] : K, .94, .88, .022);
      const slv = t => t > .52 ? W : t > .47 ? [1, .82, .9] : K;
      sweep(b, [[-.135, .548, 0], [-.2, .515, .006], [-.25, .42, .045], [-.25, .33, .14], [-.18, .45, .23], [-.14, .56, .255]], [.054, .057, .051, .045, .038, .033], slv, 12, 7); hand(b, [-.138, .565, .256], [.1, 1, .05], [.4, 0, -1], W, 1, 1.05);
      sweep(b, [[.135, .548, 0], [.205, .515, 0], [.275, .41, .02], [.33, .29, .1], [.32, .24, .22], [.29, .205, .3]], [.054, .057, .051, .045, .037, .033], slv, 12, 6); hand(b, [.288, .2, .305], [-.25, -.3, 1], [0, -1, -.3], W, .35, 1.05);
      legs(b, [.23, .32, .54], [.95, .93, .96], [.95, .5, .72], .93); neck(b, DUA); head(hd, { ear: DUA, jaw: .92, nose: .0235 });
      cap(h, H(.95), { front: .09, side: .004, back: -.075, thick: .0125, rough: .18, sharp: 1.5 });
      sweep(h, [[0, .13, -.045], [0, .165, -.055], [0, .19, -.06]], [.034, .026, .03], (t) => t > .3 && t < .7 ? [.98, .6, .78] : H(.9), 10, 3);
      for (let i = 0; i < 30; i++) { const a = r() * 6.283, q = .4 + r() * .6, v = .72 + r() * .45, l = .06 + r() * .12; sweep(h, [[Math.cos(a) * .012, .18, -.06 + Math.sin(a) * .012], [Math.cos(a) * .045 * q, .235 + r() * .02, -.065 + Math.sin(a) * .045 * q], [Math.cos(a) * .085 * q, .215 - l * .3, -.075 + Math.sin(a) * .075 * q - .015], [Math.cos(a) * .1 * q, .19 - l, -.085 + Math.sin(a) * .08 * q - .02]], [.012, .015, .012, .003], H(v), 6, 3, .6); }
      for (const q of [-1, 1]) for (let i = 0; i < 4; i++) sweep(h, [[q * (.008 + i * .006), .121 - i * .003, .068 + i * .002], [q * (.05 + i * .006), .087, .1 - i * .004], [q * (.088 + i * .004), .01, .082 - i * .006], [q * (.099 + i * .003), -.08, .07 - i * .006], [q * (.088 + i * .007), -.17 - i * .012, .078]], [.006, .0085, .008, .0065, .002], H(1.12 - i * .1), 5, 4, .7);
      return { body: b, head: hd, tex: 'faceDua', hair: h, shiny: s };
    },
    charli() {
      const W = [.94, .94, .95], G = [.52, .53, .58], b = model(), h = model(), hd = model(), s = model(), r = rng(53);
      torso(b, p => p[1] < .17 ? G : p[1] < .2 ? W : p[1] > .55 && Math.abs(p[0]) < .075 ? CHA : p[1] > .6 ? CHA : W, .92, .86, .02);
      sweep(b, [[.12, .54, 0], [.19, .56, 0], [.28, .62, -.01], [.34, .73, -.02], [.25, .85, -.06], [.15, .9, -.09]], [.05, .05, .043, .037, .032, .027], CHA, 12, 6); hand(b, [.15, .9, -.09], [-1, .1, .1], [0, 0, 1], CHA, .4, 1);
      sweep(b, [[-.12, .548, 0], [-.185, .515, .006], [-.232, .42, .05], [-.24, .36, .15], [-.17, .47, .25], [-.12, .55, .29]], [.048, .05, .044, .038, .032, .027], t => t > .93 ? [.05, .05, .06] : CHA, 12, 6); hand(b, [-.12, .555, .292], [.45, .8, .1], [.6, 0, -1], [.05, .05, .06], .8, 1);
      s.box(-.045, .59, .33, .135, .068, .016, [.045, .045, .055]).box(-.045, .601, .3385, .076, .046, .002, [1, .45, .12, .9]); s.box(.008, .624, .3385, .012, .012, .003, [.8, .8, .85]).box(-.098, .62, .3385, .016, .016, .003, [.7, .7, .75]);
      legs(b, G, [.95, .95, .97], [.55, .9, .1], .94); neck(b, CHA); head(hd, { ear: CHA, jaw: .95, nose: .026 });
      cap(h, [.07, .05, .045], { front: .084, side: .002, back: -.07, thick: .018, rough: .7, sharp: 1.6 });
      for (let i = 0; i < 120; i++) { const a = r() * 6.283, e = r() ** .6, v = .6 + r() * .9, p = [Math.cos(a) * .085 * e, .13 + r() * .05, -.02 + Math.sin(a) * .085 * e], o = [Math.cos(a), .5 + r() * .8, Math.sin(a)], l = .035 + r() * .035, w = r() * 6.28; sweep(h, [p, add(add(p, o, l * .5), [Math.cos(w) * .022, 0, Math.sin(w) * .022]), add(add(p, o, l), [Math.cos(w + 2) * .026, -.004, Math.sin(w + 2) * .026]), add(add(p, o, l * .95), [Math.cos(w + 4) * .034, -.022, Math.sin(w + 4) * .034])], [.012, .0125, .011, .004], [.085 * v, .058 * v, .05 * v], 5, 3); }
      for (const q of [-1, 1]) for (let i = 0; i < 5; i++) sweep(h, [[q * (.075 + i * .004), .07, .05 - i * .02], [q * (.104 + r() * .01), .02, .045 - i * .02], [q * (.094 + r() * .012), -.04, .05 - i * .02], [q * (.108 + r() * .015), -.09 - r() * .05, .045 - i * .02]], [.007, .008, .007, .003], [.08, .056, .05], 5, 4);
      return { body: b, head: hd, tex: 'faceCharli', hair: h, shiny: s };
    },
    plain() {
      const A = [.96, .96, 1, .04, 1], D = [.13, .13, .16], b = model(), hd = model(), s = model(); torso(b, A, 1); legs(b, A, [.95, .95, 1, .04, 2], D);
      sweep(b, [[-.14, .548, 0], [-.215, .515, .01], [-.27, .44, .07], [-.25, .42, .19], [-.19, .455, .31]], [.058, .062, .054, .044, .034], A, 12, 6); hand(b, [-.185, .458, .315], [.3, -.2, 1], [0, -1, -.2], A, .7);
      sweep(b, [[.14, .548, 0], [.22, .515, -.01], [.3, .41, -.045], [.34, .25, -.02], [.33, .12, .06]], [.058, .062, .054, .044, .034], A, 12, 6); hand(b, [.33, .1, .065], [.1, -.5, 1], [0, -1, -.4], A, .15);
      neck(b, A); head(hd, { soft: .8 }, A); const B = [.95, .95, 1, .1, 2], n = NECK; for (const q of [-1, 1]) { s.grid([[.0, .046], [.018, .046], [.028, .034], [.03, .004]].map(([x, rr]) => Array.from({ length: 19 }, (_, j) => [q * (.094 + x), n[1] + Math.cos(j / 18 * 6.28318) * rr, n[2] + Math.sin(j / 18 * 6.28318) * rr])), B, () => [q * .08, n[1], n[2]], 1, 1, true); }
      sweep(s, [-1, -.8, -.45, 0, .45, .8, 1].map(q => [q * .112, n[1] + .02 + .15 * Math.sqrt(1 - q * q * .98), n[2] - .005]), Array(7).fill(.0105), D, 8, 3, 1.5);
      return { body: b, head: hd, tex: 'white', shiny: s, statue: true };
    },
  };

  // ---------- discs, lights and falling things ----------
  const flat = (m, r0, r1, seg, col, tex) => { for (let j = 0; j < seg; j++) { const a = j / seg * 6.28318, b = (j + 1) / seg * 6.28318, p = (r, t) => [Math.cos(t) * r, 0, Math.sin(t) * r], uv = q => tex ? [.5 + q[0] / r1 / 2, .5 - q[2] / r1 / 2] : [0, 0], [A, B, C, D] = [p(r0, a), p(r1, a), p(r1, b), p(r0, b)]; m.tri(A, B, C, col(a, 0), [0, -9, 0], [uv(A), uv(B), uv(C)]).tri(A, C, D, col(b, 1), [0, -9, 0], [uv(A), uv(C), uv(D)]); } return m; };
  const wedge = f => { const m = model(), S = 288; for (let j = 0; j < S; j++) { const a = j / S * 6.28318, b = (j + 1) / S * 6.28318, p = (r, t) => [Math.cos(t) * r, 0, Math.sin(t) * r]; m.tri(p(.68, a), p(1.86, a), p(1.86, b), f((a + b) / 2), [0, -9, 0]).tri(p(.68, a), p(1.86, b), p(.68, b), f((a + b) / 2), [0, -9, 0]); } return m; };
  const hue = h => [0, 4, 2].map(k => clamp(Math.abs(((h * 6 + k) % 6 + 6) % 6 - 3) - 1));
  const BUILD = {
    disc() {
      const edge = (c, m) => m.lathe([[1.86, 0], [1.9, -.012], [1.9, -.035], [1.86, -.05], [.2, -.05]], 72, c), rows = Array.from({ length: 16 }, (_, i) => [lerp(.6, 1.86, i / 15), 0]);
      const near = (a, c) => { let d = (a - c) % 3.14159; if (d > 1.5708) d -= 3.14159; if (d < -1.5708) d += 3.14159; return d; };
      return {
        vinyl: edge([.05, .05, .06], model().lathe(rows, 72, [.15, .15, .17], 0, 0, 0, 1, 1)), label: flat(model(), .02, .63, 48, () => [1, 1, 1, .15], true), pin: model().lathe([[.03, 0], [.03, .05], [.012, .07]], 10, [.8, .8, .85]),
        dvd: edge([.7, .74, .8], model().lathe(rows.map(([r]) => [lerp(.42, 1.86, (r - .6) / 1.26), 0]), 72, [.5, .52, .58])), hub: flat(model(), .16, .42, 48, () => [.62, .68, .78, .1]),
        shineV: wedge(a => { const v = .5 * bell(near(a, 1.1), .16) + .22 * bell(near(a, 2.3), .1); return [v, v, v * 1.08, 1]; }), shineD: wedge(a => { let o = [0, 0, 0]; for (const [c, w, k] of [[1.15, .5, .62], [2.45, .34, .4]]) { const d = near(a, c); if (Math.abs(d) < w) { const z = hue(.78 * (d / w * .5 + .5)), q = k * Math.cos(d / w * 1.57); o = o.map((v, i) => v + z[i] * q); } } return [...o, 1]; }),
      };
    },
    bits() {
      const star = model(), p = (i, z) => { const a = i / 10 * 6.28318 + 1.5708, r = i % 2 ? .42 : 1; return [Math.cos(a) * r, Math.sin(a) * r, z]; }; for (let i = 0; i < 10; i++) star.tri([0, 0, .3], p(i, 0), p(i + 1, 0), [1, 1, 1, .45, 1], [0, 0, 0]).tri([0, 0, -.3], p(i, 0), p(i + 1, 0), [1, 1, 1, .45, 1], [0, 0, 0]);
      const gem = model(), g = (i, r, y) => [Math.cos(i / 8 * 6.28318) * r, y, Math.sin(i / 8 * 6.28318) * r]; for (let i = 0; i < 8; i++) { const c = [.75, .9, 1, .25 + (i % 3) * .15]; gem.quad(g(i, .55, .5), g(i + 1, .55, .5), g(i + 1, 1, .15), g(i, 1, .15), c, [0, 0, 0]).tri(g(i, 1, .15), g(i + 1, 1, .15), [0, -.95, 0], c, [0, 0, 0]).tri(g(i, .55, .5), g(i + 1, .55, .5), [0, .5, 0], [1, 1, 1, .5], [0, 0, 0]); }
      const bend = (w, h, c, k) => model().grid([-2, -1, 0, 1, 2].map(i => [-1, 1].map(j => [i / 2 * w, k * (i * i / 4 - .5), j * h])), c, q => [q[0], -5, q[2]], 1, 1);
      const bill = model(); [-2, -1, 0, 1].forEach(i => { const q = (a, j) => [a / 2, .16 * Math.sin(a * 1.4), j * .46], u = a => (a + 2) / 4; bill.tri(q(i, -1), q(i + 1, -1), q(i + 1, 1), [1, 1, 1, .2], [0, -9, 0], [[u(i), 0], [u(i + 1), 0], [u(i + 1), 1]]).tri(q(i, -1), q(i + 1, 1), q(i, 1), [1, 1, 1, .2], [0, -9, 0], [[u(i), 0], [u(i + 1), 1], [u(i), 1]]); });
      const beam = model(); for (let k = 0; k < 6; k++) { const a = k / 6 * 3.14159, c = Math.cos(a), s = Math.sin(a); for (let i = 0; i < 6; i++) for (const e of [-1, 1]) { const y = i * 2.4, w = .1 + y * .15, y2 = y + 2.4, w2 = .1 + y2 * .15, v = .22 * (1 - i / 6) ** 1.5, v2 = .22 * (1 - (i + 1) / 6) ** 1.5; const P = (x, yy, b) => [[x * c, -yy, x * s], b]; const t = [[P(0, y, v), P(e * w, y, 0), P(e * w2, y2, 0)], [P(0, y, v), P(e * w2, y2, 0), P(0, y2, v2)]]; for (const tr of t) for (const [q, b] of tr) beam.v.push(...q, 0, 1, 0, b, b, b, 1, 0, 0, 1); } }
      return { star, gem, bill, beam, petal: bend(1, .55, [1, .75, .82, .3, 2], .35), confetti: bend(.8, .5, [1, 1, 1, .35, 1], .1), confetti2: bend(.8, .5, [1, 1, 1, .35, 2], .1), bubble: model().ball(1, 10, [.75, .9, 1, .25]), ball: model().ball(1, 18, [.9, .9, .95, .15], 0, 0, 0, 2, 2), moon: model().ball(1, 18, [1, 1, 1, .7, 1], 0, 0, 0, 2, 1), drop: model().box(0, 0, 0, .025, 1, .025, [.6, .75, 1, 1]) };
    },
  };
  // A soft patch of shade where the figure sits.
  const shadow = () => { const m = model(); for (let j = 0; j < 24; j++) { const a = j / 24 * 6.28318, b = (j + 1) / 24 * 6.28318, p = t => [Math.cos(t) * .42, 0, .16 + Math.sin(t) * .5]; m.tri([0, 0, .16], p(a), p(b), [.02, .015, .03, 1], [0, -9, .16]); } return m; };
  return { TEX, FIG, BUILD, NECK, shadow };
}

// The scene itself, drawn with the engine in ps2.js.
export function createStatue(kit, { put, glow, begin, sky, at, chain, RX, RY, RZ, hash, mixc, sc }) {
  const made = {}, G = n => made[n] ||= (kit.BUILD[n] || kit.FIG[n])();
  let key, born = 0, spin = 0, speed = 0, last = 0, faced = null;
  return function (t, cx, info = {}) {
    const f = figureFor(info.artist), id = f?.id || 'plain', A = cx.A, B = cx.B, disc = G('disc'), bits = G('bits'), fig = G(id), dvd = info.medium === 'dvd';
    const dt = clamp(t - last, 0, .1); last = t;
    if (key !== info.key) { key = info.key; born = t; spin = 0; faced = null; } if (info.age != null) { born = t - info.age; if (faced == null) faced = 0; }
    const age = t - born, tip = ease((age - .35) / 1.5), up = back((age - 1.55) / .75), going = info.playing !== false;
    speed += ((going ? age < 1.9 ? 3.4 : .85 : 0) - speed) * (1 - Math.exp(-dt * (going ? 2.4 : 3.2))); spin += speed * dt; if (faced == null && age > 1.55) faced = spin + speed * .5 + .15; if (info.spin != null) { spin = info.spin; faced = 0; }
    const beams = f?.beams || [mixc(A, [1, 1, 1], .12), mixc(B, [1, 1, 1], .12), mixc(A, B, .5)], haze = f ? mixc(f.haze, sc(A, .25), .25) : sc(mixc(A, B, .25), .16);
    sky(haze, sc(haze, .16), sc(haze, .22), .5, t * .001);
    // A longer lens than the game worlds, so the figure keeps its proportions on a tall phone.
    const wide = cx.asp > 1, eye = info.zoom ? [0, 1.75, 4.2] : [.5 * Math.sin(t * .13), lerp(1.6, 4.1, tip), lerp(9.6, wide ? 8.9 : 8.3, tip)];
    begin({ eye, to: info.zoom ? [0, 1.05, 0] : [0, lerp(.75, wide ? .7 : .5, tip), 0], roll: 0, tan: info.zoom ? .2 : wide ? .225 : .2, fog: sc(haze, .7), near: 12, far: 40, light: [.35, .75, .85], lc: [.92, .88, .84], amb: mixc([.44, .44, .5], sc(beams[0], .5), .22) });
    // Room: soft party lights, turning beams, and a moon or mirrorball where it fits.
    const back_ = []; for (let i = 0; i < 16; i++) { const c = beams[i % 3]; back_.push([(hash(i) - .5) * 15 + Math.sin(t * .17 + i) * .8, hash(i + 40) * 9 - 2.6 + Math.cos(t * .13 + i * 2) * .5, -7 - hash(i + 80) * 5, 1 + hash(i + 20) * 1.7, c, .13 + .08 * Math.sin(t * .6 + i * 1.7)]); }
    if (f?.moon) { put(bits.moon, chain(at(-2.7, 4.3, -9, 2.2), RY(t * .04)), { tex: 'cloth', tint: f.moon }); back_.push([-2.7, 4.3, -8.8, 4.6, f.moon, .3]); } glow(back_);
    for (let i = 0; i < 6; i++) put(bits.beam, chain(at((i - 2.5) * 1.5, 6.4, -4.6 - (i % 2)), RZ(.42 * Math.sin(t * .32 + i * 1.3) + (i - 2.5) * -.07), RX(.12 * Math.sin(t * .27 + i))), { alpha: .85, add: 1, tint: beams[i % 3] });
    if (f?.ball || info.mood === 'disco') { put(bits.ball, chain(at(1.55, 4.05, -3.4, .62), RY(t * .35)), { tex: 'mirror', shine: .7 }); put(bits.drop, at(1.55, 4.6, -3.4, 1, 5, 1), {}); const g = []; for (let i = 0; i < 9; i++) { const a = t * .35 + i * 2.4, e = Math.cos(a); if (e > 0) g.push([1.55 + Math.sin(a) * .6, 4.05 + (hash(i) - .5) * .9, -2.85, .24, [1, 1, 1], e * .55, .5]); } glow(g); }

    // Money, stars, petals and so on, drifting down slowly around the disc.
    const kinds = f?.rain || THEMES[info.mood] || THEMES.aurora, sprites = [], size = { bill: .2, gem: .09, star: .1, petal: .1, confetti: .085, bubble: .13 }, tex = { bill: 'bill' };
    for (let i = 0; i < 46; i++) { const k = kinds[i % kinds.length], v = (k === 'drop' ? 3 : k === 'bubble' ? -.3 : .36) * (.7 + hash(i + 7) * .6), y = 5.6 - (((t * v + hash(i + 3) * 8.4) % 8.4) + 8.4) % 8.4; let x = (hash(i + 11) - .5) * 8.4 + .25 * Math.sin(t * .5 + i), z = 1.7 - hash(i + 23) * 6; const r = Math.hypot(x, z); if (r < 1.15) { x *= 1.15 / r; z *= 1.15 / r; } if (Math.hypot(x, z) < 2 && y < .1) continue;
      if (k === 'flake' || k === 'ember') { sprites.push([x, k === 'ember' ? -y + 3 : y, z, k === 'ember' ? .09 : .08, k === 'ember' ? [1, .5, .18] : [.9, .95, 1], .8 * (.6 + .4 * Math.sin(t * 1.3 + i))]); continue; }
      if (k === 'drop') { put(bits.drop, at(x, y, z, 1, .28, 1), { alpha: .45, add: 1 }); continue; }
      const M = chain(at(x, y, z, size[k] * (.8 + hash(i + 31) * .5)), RY(i + t * (.25 + hash(i) * .3)), RX(.5 * Math.sin(t * .5 + i) + (k === 'bill' ? .5 : i)), RZ(.4 * Math.sin(t * .4 + i * 2)));
      put(bits[k === 'confetti' && i % 4 > 1 ? 'confetti2' : k], M, { tex: tex[k], shine: k === 'gem' ? .8 : k === 'bubble' ? .6 : k === 'star' ? .25 : 0, alpha: k === 'bubble' ? .35 : 1, ...(f ? { tint: beams[i % 3] } : {}) }); }

    // The disc starts face-on, then tips flat; the figure rises out of the middle and turns with it.
    const float = .03 * Math.sin(t * .8), D = chain(at(0, lerp(.55, 0, tip) + float, 0, lerp(.86, 1, tip)), RX((1 - tip) * 1.5), RZ(.012 * Math.sin(t * .5))), S = chain(D, RY(-spin));
    glow([[0, -.35, 0, 3.1, beams[0], .16]]);
    if (dvd) { put(disc.dvd, S, { tex: 'white', shine: .4 }); put(disc.hub, chain(S, at(0, .001, 0)), { alpha: .5, shine: .4 }); } else { put(disc.vinyl, S, { tex: 'groove', shine: .13 }); put(disc.label, chain(S, at(0, lerp(.03, .006, tip), 0)), { tex: info.label || 'white' }); put(disc.pin, S, { shine: .6 }); }
    put(dvd ? disc.shineD : disc.shineV, chain(D, at(0, lerp(.045, .009, tip), 0)), { alpha: dvd ? .8 : .7, add: 1 });
    if (up > .01) {
      const s = 1.62 * up, F = chain(S, RY(faced || 0), at(0, .008, -.1, s)), H = chain(F, at(...kit.NECK), RY(.09 * Math.sin(t * .7)), RX(.045 * Math.sin(t * 1.1) + .02), at(0, 0, 0, 1.14)), un = chain(H, at(-kit.NECK[0], -kit.NECK[1], -kit.NECK[2]));
      const sh = fig.statue ? .16 : .035, tint = fig.statue ? sc(mixc(A, [1, 1, 1], .15), .85) : undefined; put(fig.body, F, { tex: fig.statue ? 'white' : 'cloth', shine: sh, ...(tint && { tint }) }); put(fig.head, H, { tex: fig.tex, shine: sh, ...(tint && { tint }) }); if (fig.hair) put(fig.hair, H, { tex: 'hair', shine: .06 });
      put(made.shadow ||= kit.shadow(), chain(S, RY(faced || 0), at(0, .01, 0, s)), { alpha: .5 });
      if (fig.lens) { put(fig.lens, H, { shine: .5 }); put(fig.worn, un, { shine: .05 }); } if (fig.shiny.v.length) put(fig.shiny, fig.statue ? un : F, { shine: .3 }); if (fig.extra) put(fig.extra, F, { tex: fig.extraTex });
    }
    glow(sprites);
  };
}
