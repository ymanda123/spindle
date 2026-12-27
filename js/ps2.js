import { statueKit, createStatue } from './statue.js';
import { figureRenderer } from './figure.js';
// The 3D engine and its worlds: models built in code, light, fog, reflections and bloom.
const VS = `attribute vec3 p;attribute vec3 n;attribute vec4 c;attribute vec2 w;attribute float s;
uniform mat4 M,V;uniform vec3 A,B,E,L,LC,AM;uniform vec2 K,UO;uniform vec2 FG;varying vec3 vC;varying vec2 vU;varying vec3 vR;varying vec2 vF;
void main(){vec4 q=M*vec4(p,1.);vec3 m=normalize(mat3(M[0].xyz,M[1].xyz,M[2].xyz)*n);float d=max(0.,q.z);q.xy+=K*d*d;vec3 e=q.xyz-E;
float l=max(0.,dot(m,L));vec3 t=s<.5?vec3(1.):s<1.5?A:B;vC=c.rgb*t*mix(AM*(.75+.25*m.y)+LC*l,vec3(1.),c.a);vU=w+UO;vec3 r=reflect(normalize(e),m);vR=vec3(r.x*.35+q.z*.02,r.y*.5+.5,pow(1.-abs(dot(normalize(e),m)),2.));
vF=vec2(clamp((length(e)-FG.x)/(FG.y-FG.x),0.,1.),c.a);gl_Position=V*q;}`;
const FS = `precision mediump float;uniform sampler2D X,Y;uniform vec3 FC;uniform vec3 G;varying vec3 vC;varying vec2 vU;varying vec3 vR;varying vec2 vF;
void main(){vec4 x=texture2D(X,vU);vec3 c=vC*x.rgb;c+=texture2D(Y,vR.xy).rgb*G.x*(.35+.9*vR.z);c=mix(c,FC,vF.x*vF.x*(1.-.35*vF.y));gl_FragColor=vec4(c,x.a*G.y*(1.-G.z));}`;
const GV = `attribute vec2 p;uniform mat4 V;uniform vec4 Q;uniform vec2 K,Z;varying vec2 u;void main(){vec3 q=Q.xyz;float d=max(0.,q.z);q.xy+=K*d*d;vec4 o=V*vec4(q,1.);o.xy+=p*Q.w*Z;u=p;gl_Position=o;}`;
const GF = `precision mediump float;uniform vec3 C;uniform float H;varying vec2 u;void main(){float r=length(u);float g=max(0.,1.-r);float f=max(0.,1.-abs(u.y)*14.)*max(0.,1.-abs(u.x));gl_FragColor=vec4(C*(g*g*g*1.2+smoothstep(.16,.05,r)+f*H),1.);}`;
const QV = 'attribute vec2 p;varying vec2 u;void main(){u=p*.5+.5;gl_Position=vec4(p,0.,1.);}';
const SKY = `precision mediump float;uniform sampler2D X;uniform vec3 a,b,d;uniform vec4 O;varying vec2 u;void main(){float y=u.y-O.y;vec3 c=y>0.?mix(a,b,pow(min(1.,y/(1.-O.y)),.6)):mix(a,d,min(1.,-y*4.));vec4 s=texture2D(X,vec2(u.x*O.z+O.x,u.y*O.w));c+=s.rgb*smoothstep(0.,.35,y);gl_FragColor=vec4(c,1.);}`;
// The picture's alpha says how much bloom and colour boost a pixel takes: none for an album cover, a little for a figure.
const BLUR = `precision mediump float;uniform sampler2D X;uniform vec2 D;uniform float H;varying vec2 u;void main(){vec3 c=vec3(0.);for(int i=-4;i<5;i++){float k=float(i);vec4 x=texture2D(X,u+D*k);c+=max(vec3(0.),x.rgb-H)*x.a*(.2-.036*abs(k));}gl_FragColor=vec4(c*1.12,1.);}`;
const POST = `precision mediump float;uniform sampler2D X,Y;uniform float S;varying vec2 u;void main(){vec4 x=texture2D(X,u);vec3 c=x.rgb+texture2D(Y,u).rgb*S*x.a;c=c/(1.+max(0.,max(c.r,max(c.g,c.b))-1.)*.6);c=mix(vec3(dot(c,vec3(.3,.6,.1))),c,1.+.12*x.a);
c+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.99,78.23)))*43758.5)-.5)/255.*x.a;vec2 v=u-.5;c*=1.-.55*dot(v,v);gl_FragColor=vec4(c,1.);}`;

// ---------- small maths ----------
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const norm = a => { const l = Math.hypot(...a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
const mul = (a, b) => { const o = new Float32Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) for (let k = 0; k < 4; k++) o[c * 4 + r] += a[k * 4 + r] * b[c * 4 + k]; return o; };
const at = (x = 0, y = 0, z = 0, sx = 1, sy = sx, sz = sx) => new Float32Array([sx, 0, 0, 0, 0, sy, 0, 0, 0, 0, sz, 0, x, y, z, 1]);
const rot = (ax, a) => { const c = Math.cos(a), s = Math.sin(a), m = at(), i = (ax + 1) % 3, j = (ax + 2) % 3; m[i * 4 + i] = c; m[j * 4 + j] = c; m[i * 4 + j] = s; m[j * 4 + i] = -s; return m; };
const RX = a => rot(0, a), RY = a => rot(1, a), RZ = a => rot(2, a), chain = (...m) => m.reduce(mul);
function camera(eye, to, roll, tan, asp, [n, z] = [.2, 600]) {
  const f = norm(sub(to, eye)), r = norm(cross(f, [Math.sin(roll), Math.cos(roll), 0])), u = cross(r, f);
  const v = new Float32Array([r[0], u[0], -f[0], 0, r[1], u[1], -f[1], 0, r[2], u[2], -f[2], 0, -dot(r, eye), -dot(u, eye), dot(f, eye), 1]);
  const ty = asp < 1 ? tan / asp : tan, tx = ty * asp;
  return mul(new Float32Array([1 / tx, 0, 0, 0, 0, 1 / ty, 0, 0, 0, 0, (z + n) / (n - z), -1, 0, 0, 2 * z * n / (n - z), 0]), v);
}
const rng = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
const noise = (x, y) => { const h = (a, b) => { const v = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return v - Math.floor(v); }, i = Math.floor(x), j = Math.floor(y); let u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); return (h(i, j) * (1 - u) + h(i + 1, j) * u) * (1 - v) + (h(i, j + 1) * (1 - u) + h(i + 1, j + 1) * u) * v; };

// ---------- model building ----------
// Colour is [r, g, b, glow, slot]; slot 1 or 2 takes the first or second colour of the cover.
function model() {
  const v = [];
  const vert = (p, n, c, w) => v.push(...p, ...n, c[0], c[1], c[2], c[3] || 0, w[0], w[1], c[4] || 0);
  const me = {
    v,
    tri(a, b, c, col, out, uv = [[0, 0], [1, 0], [0, 1]]) { let n = norm(cross(sub(b, a), sub(c, a))); if (out && dot(n, sub(a, out)) < 0) n = n.map(x => -x); vert(a, n, col, uv[0]); vert(b, n, col, uv[1]); vert(c, n, col, uv[2]); return me; },
    quad(a, b, c, d, col, out, u = 1, w = 1) { me.tri(a, b, c, col, out, [[0, 0], [u, 0], [u, w]]); return me.tri(a, c, d, col, out, [[0, 0], [u, w], [0, w]]); },
    box(x, y, z, w, h, d, col, u = 1, k = 1) {
      const o = [x, y + h / 2, z], a = x - w / 2, b = x + w / 2, e = z - d / 2, f = z + d / 2, t = y + h;
      me.quad([a, y, e], [b, y, e], [b, t, e], [a, t, e], col, o, w * u, h * k).quad([a, y, f], [b, y, f], [b, t, f], [a, t, f], col, o, w * u, h * k);
      me.quad([a, y, e], [a, y, f], [a, t, f], [a, t, e], col, o, d * u, h * k).quad([b, y, e], [b, y, f], [b, t, f], [b, t, e], col, o, d * u, h * k);
      return me.quad([a, t, e], [b, t, e], [b, t, f], [a, t, f], col, o, .01, .01).quad([a, y, e], [b, y, e], [b, y, f], [a, y, f], col, o, .01, .01);
    },
    // A smooth surface through rows of points. `out(p, i)` gives a point on the inside.
    grid(g, col, out, u = 1, w = 1, wrap) {
      const R = g.length, C = g[0].length, N = g.map((row, i) => row.map((p, j) => {
        const a = g[Math.max(0, i - 1)][j], b = g[Math.min(R - 1, i + 1)][j], c = row[j ? j - 1 : wrap ? C - 2 : 0], d = row[j < C - 1 ? j + 1 : wrap ? 1 : C - 1];
        let n = norm(cross(sub(b, a), sub(d, c))); if (out && dot(n, sub(p, out(p, i))) < 0) n = n.map(x => -x); return n;
      }));
      // Without an inside point, the whole surface is turned to face away from its axis.
      if (!out) { const cx = (g[0][0][0] + g[0][(C - 1) / 2 | 0][0]) / 2, cz = (g[0][0][2] + g[0][(C - 1) / 2 | 0][2]) / 2; let t = 0; N.forEach((r, i) => r.forEach((n, j) => t += n[0] * (g[i][j][0] - cx) + n[2] * (g[i][j][2] - cz))); if (t < 0) for (const r of N) r.forEach((n, j) => r[j] = n.map(x => -x)); }
      const put = (i, j) => vert(g[i][j], N[i][j], typeof col === 'function' ? col(g[i][j], N[i][j], i, j) : col, [j / (C - 1) * u, i / (R - 1) * w]);
      for (let i = 0; i < R - 1; i++) for (let j = 0; j < C - 1; j++) { put(i, j); put(i, j + 1); put(i + 1, j + 1); put(i, j); put(i + 1, j + 1); put(i + 1, j); }
      return me;
    },
    // Spin [radius, height] pairs round the y axis.
    lathe(pr, seg, col, x = 0, y = 0, z = 0, u = 1, w = 1) { return me.grid(pr.map(([r, h]) => [Math.max(r, .02), h]).map(([r, h]) => Array.from({ length: seg + 1 }, (_, j) => [x + r * Math.cos(j / seg * 6.28318), y + h, z + r * Math.sin(j / seg * 6.28318)])), col, null, u, w, true); },
    ball(r, seg, col, x = 0, y = 0, z = 0, u = 1, w = 1) { return me.grid(Array.from({ length: seg + 1 }, (_, i) => Array.from({ length: seg * 2 + 1 }, (_, j) => { const a = i / seg * 3.14159, b = j / seg * 3.14159; return [x + r * Math.sin(a) * Math.cos(b), y + r * Math.cos(a), z + r * Math.sin(a) * Math.sin(b)]; })), (p) => typeof col === 'function' ? col(p) : col, () => [x, y, z], u, w, true); },
    limb(a, b, r, s, col) { const d = norm(sub(b, a)), q = norm(cross(d, Math.abs(d[1]) > .9 ? [1, 0, 0] : [0, 1, 0])), k = cross(d, q), mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2];
      const ring = (t, rr) => Array.from({ length: 8 }, (_, j) => { const c = Math.cos(j / 7 * 6.28318) * rr, e = Math.sin(j / 7 * 6.28318) * rr; return [0, 1, 2].map(i => a[i] + (b[i] - a[i]) * t + q[i] * c + k[i] * e); });
      return me.grid([ring(-.04, r * .4), ring(.03, r), ring(.5, (r + s) / 1.9), ring(.97, s), ring(1.04, s * .4)], col, () => mid, 1, 1, true); },
    // Skin a list of [z, outline] sections and close both ends.
    loft(sec, col, cy = .6) {
      const g = sec.map(([z, o]) => [...o, o[0]].map(([x, y]) => [x, y, z])); me.grid(g, col, p => [0, cy, p[2]], 1, 1, true);
      for (const e of [0, g.length - 1]) { const r = g[e], c = [0, 1, 2].map(i => r.slice(1).reduce((s, p) => s + p[i], 0) / (r.length - 1)); for (let j = 0; j < r.length - 1; j++) me.tri(c, r[j], r[j + 1], typeof col === 'function' ? col(c, [0, 0, 1], e, 0) : col, [0, cy, 0]); }
      return me;
    },
  };
  return me;
}

// ---------- small painted textures ----------
function paint(w, h, fn) { const c = document.createElement('canvas'); c.width = w; c.height = h; fn(c.getContext('2d'), w, h); return c; }
const grain = (x, w, h, base, amp, sc = 9) => { const im = x.createImageData(w, h); for (let i = 0; i < w * h; i++) { const a = i % w, b = i / w | 0, f = a / w, k = (noise(a / sc, b / sc) * (1 - f) + noise((a - w) / sc, b / sc) * f - .5) * amp + (noise(a / 1.7, b / 1.7) - .5) * amp * .7; for (let j = 0; j < 3; j++) im.data[i * 4 + j] = base[j] + k; im.data[i * 4 + 3] = 255; } x.putImageData(im, 0, 0); };
const TEX = {
  white: () => paint(2, 2, (x) => { x.fillStyle = '#fff'; x.fillRect(0, 0, 2, 2); }),
  tower: () => paint(256, 256, (x) => { const r = rng(77); grain(x, 256, 256, [22, 24, 34], 12); for (let j = 0; j < 16; j++) { const lit = r() < .8; for (let i = 0; i < 16; i++) { const on = lit && r() < .42, v = .55 + r() * .45; x.fillStyle = on ? (r() < .7 ? `rgb(${255 * v},${214 * v},${150 * v})` : `rgb(${150 * v},${205 * v},${255 * v})`) : '#0b0e18'; x.fillRect(i * 16 + 3, j * 16 + 4, 10, 8); if (on) { x.fillStyle = 'rgba(0,0,0,.35)'; x.fillRect(i * 16 + 3 + r() * 6, j * 16 + 8, 4, 4); } } } }),
  road: () => paint(256, 256, (x) => { grain(x, 256, 256, [44, 46, 56], 26, 5); x.fillStyle = 'rgba(0,0,0,.22)'; for (const a of [52, 84, 172, 204]) x.fillRect(a - 9, 0, 18, 256); x.fillStyle = '#e8e6da'; x.fillRect(12, 0, 5, 256); x.fillRect(239, 0, 5, 256); x.fillStyle = '#a9a8a4'; for (const a of [90, 162]) { x.fillRect(a, 0, 2, 60); x.fillRect(a, 128, 2, 60); } }),
  stone: () => paint(128, 128, (x) => { grain(x, 128, 128, [168, 164, 160], 60, 12); x.strokeStyle = 'rgba(30,28,40,.55)'; x.lineWidth = 2; for (let j = 0; j < 4; j++) { x.strokeRect(-2, j * 32, 140, 32); for (let i = 0; i < 3; i++) { x.beginPath(); x.moveTo(i * 64 + (j % 2) * 32, j * 32); x.lineTo(i * 64 + (j % 2) * 32, j * 32 + 32); x.stroke(); } } }),
  hull: () => paint(128, 128, (x) => { const r = rng(5); grain(x, 128, 128, [198, 202, 212], 22, 14); x.strokeStyle = 'rgba(20,26,40,.6)'; for (let i = 0; i < 14; i++) x.strokeRect((r() * 8 | 0) * 16 + .5, (r() * 8 | 0) * 16 + .5, 16 + (r() * 3 | 0) * 16, 16 + (r() * 2 | 0) * 16); }),
  rock: () => paint(128, 128, (x) => grain(x, 128, 128, [150, 140, 136], 130, 16)),
  snow: () => paint(128, 128, (x) => { grain(x, 128, 128, [222, 230, 246], 30, 22); x.strokeStyle = 'rgba(120,146,200,.16)'; for (let i = 0; i < 9; i++) { x.beginPath(); x.moveTo(i * 15, 0); x.lineTo(i * 15 + 4, 128); x.stroke(); } }),
  planet: () => paint(512, 256, (x) => { const im = x.createImageData(512, 256); for (let j = 0; j < 256; j++) for (let i = 0; i < 512; i++) { const f = i / 512, q = (a, s) => noise(a / s, j / s) * (1 - f) + noise((a - 512) / s, j / s) * f; const v = q(i, 60) * .42 + q(i, 24) * .28 + q(i, 9) * .18 + q(i, 3.5) * .12, cl = q(i + 900, 44) * .5 + q(i + 900, 14) * .3 + q(i + 900, 5) * .2, k = (j * 512 + i) * 4; const w = cl > .5 ? (cl - .5) * 4 : 0; const s = Math.max(0, Math.min(1, (v - .5) * 14)), sea = [18 + v * 40, 46 + v * 80, 96 + v * 90], gr = [96 + (v - .5) * 260, 104 + (v - .5) * 160, 78 + (v - .5) * 160], c = sea.map((q, m) => q + (gr[m] - q) * s); for (let m = 0; m < 3; m++) im.data[k + m] = c[m] * (1 - Math.min(1, w)) + 245 * Math.min(1, w); im.data[k + 3] = 255; } x.putImageData(im, 0, 0); }),
  stars: () => paint(512, 512, (x) => { const r = rng(9); x.fillStyle = '#000'; x.fillRect(0, 0, 512, 512); for (let i = 0; i < 420; i++) { const v = r() ** 3, s = v > .5 ? 2 : 1; x.fillStyle = `rgb(${120 + v * 135},${130 + v * 120},${170 + v * 85})`; x.fillRect(r() * 512 | 0, r() * 512 | 0, s, s); } }),
  chrome: () => paint(256, 128, (x) => { const g = x.createLinearGradient(0, 0, 0, 128); [[0, '#06070c'], [.44, '#1a1c28'], [.5, '#ffe9cf'], [.54, '#8fa6d8'], [.75, '#2b3f7a'], [1, '#0a1230']].forEach(([a, c]) => g.addColorStop(a, c)); x.fillStyle = g; x.fillRect(0, 0, 256, 128); const r = rng(3); for (let i = 0; i < 9; i++) { x.fillStyle = `rgba(255,255,255,${.25 + r() * .5})`; x.fillRect(r() * 250, 70 + r() * 26, 5 + r() * 16, 5 + r() * 12); } }),
  water: () => paint(128, 128, (x) => grain(x, 128, 128, [70, 104, 140], 90, 7)),
};

// ---------- worlds ----------
const ring = (w, b, m, h) => [[-w * .82, b], [-w, b + .13], [-w, m], [-w * .84, h], [-w * .4, h + .035], [w * .4, h + .035], [w * .84, h], [w, m], [w, b + .13], [w * .82, b]];
const cabin = (w, y, t) => [[-w, y], [-w * .78, t - .06], [-w * .6, t], [w * .6, t], [w * .78, t - .06], [w, y]];
const BUILD = {
  car() {
    return { body: model().loft([[-2.12, ring(.78, .44, .62, .84)], [-1.98, ring(.93, .3, .64, .95)], [-1.35, ring(1, .24, .63, .94)], [-.5, ring(.93, .22, .58, .87)], [.55, ring(.94, .22, .57, .84)], [1.3, ring(.98, .24, .57, .78)], [1.9, ring(.9, .25, .47, .62)], [2.25, ring(.66, .3, .4, .47)]], [.95, .95, .95, 0, 1]).box(0, 1.18, -1.92, 1.72, .045, .34, [.9, .9, .9, 0, 1]).box(-.68, .92, -1.9, .06, .27, .16, [.1, .1, .12]).box(.68, .92, -1.9, .06, .27, .16, [.1, .1, .12]),
      glass: model().loft([[-1.72, cabin(.7, .9, .95)], [-.95, cabin(.74, .88, 1.3)], [-.1, cabin(.74, .85, 1.34)], [1.02, cabin(.72, .78, .84)]], [.05, .06, .09], .9),
      wheel: model().grid([[.2, -.13], [.33, -.13], [.35, -.08], [.35, .08], [.33, .13], [.2, .13]].map(([r, x]) => Array.from({ length: 15 }, (_, j) => [x, r * Math.cos(j / 14 * 6.28318), r * Math.sin(j / 14 * 6.28318)])), [.05, .05, .06], p => [p[0] * .5, 0, 0], 1, 1, true).box(-.1, -.03, 0, .1, .06, .42, [.8, .82, .9]).box(-.1, -.21, 0, .1, .42, .06, [.8, .82, .9]).box(.1, -.03, 0, .1, .06, .42, [.8, .82, .9]).box(.1, -.21, 0, .1, .42, .06, [.8, .82, .9]),
      lights: model().box(-.6, .66, -2.1, .42, .12, .08, [1, .1, .08, 1]).box(.6, .66, -2.1, .42, .12, .08, [1, .1, .08, 1]).box(0, .68, -2.12, .6, .03, .06, [1, .16, .1, 1]).box(-.36, .36, -2.1, .16, .1, .12, [.4, .4, .45]).box(.36, .36, -2.1, .16, .1, .12, [.4, .4, .45]) };
  },
  city() {
    const blocks = [], posts = [];
    for (let k = 0; k < 4; k++) {
      const r = rng(41 + k * 97), b = model(), m = model();
      for (const s of [-1, 1]) {
        for (let z = 0; z < 48; z += 12) { const w = 9 + r() * 7, h = 12 + r() ** 1.6 * 46, d = 9.4; b.box(s * (11.5 + w / 2 + r() * 2), 0, z + 6, w, h, d, [1, 1, 1, .72], 1 / 14, 1 / 14); if (r() < .5) b.box(s * (12.5 + w / 2), h, z + 6, w * .55, 4 + r() * 8, d * .55, [1, 1, 1, .72], 1 / 14, 1 / 14); }
        for (let z = 0; z < 48; z += 24) b.box(s * (30 + r() * 14), 0, z + 10, 16, 40 + r() * 50, 16, [.75, .8, 1, .6], 1 / 20, 1 / 20);
        m.box(s * 7.6, 0, 24, .5, .75, 48, [.42, .44, .52]).box(s * 7.32, .5, 24, .06, .1, 48, [1, 1, 1, 1, s > 0 ? 1 : 2]).box(s * 9.6, -.02, 24, 3.6, .2, 48, [.3, .3, .36]);
        for (const z of [8, 32]) { m.box(s * 8.2, 0, z, .16, 7.4, .16, [.35, .37, .45]).box(s * 6.9, 7.3, z, 2.8, .12, .16, [.35, .37, .45]).box(s * 5.8, 7.16, z, .9, .1, .3, [1, .86, .62, 1]); }
        const z = 14 + r() * 20, y = 5 + r() * 5; m.box(s * 10.9, y, z, .3, 3 + r() * 4, 1.6 + r() * 1.6, [1, 1, 1, 1, r() < .5 ? 1 : 2]).box(s * 10.75, y + .3, z, .3, .3, 1.2, [1, 1, 1, 1]);
      }
      if (k === 1) m.box(-7.6, 0, 40, .4, 8.4, .4, [.4, .42, .5]).box(7.6, 0, 40, .4, 8.4, .4, [.4, .42, .5]).box(0, 8, 40, 15.6, .4, .5, [.4, .42, .5]).box(-3, 6.2, 39.7, 5, 1.8, .1, [.06, .3, .2, .7]).box(-3.6, 6.9, 39.62, 2.6, .28, .05, [.9, 1, .95, 1]).box(-4, 6.45, 39.62, 1.8, .2, .05, [.9, 1, .95, 1]).box(3.4, 6.4, 39.7, 4, 1.4, .1, [1, 1, 1, .9, 2]);
      blocks.push(b); posts.push(m);
    }
    return { blocks, posts, road: model().grid([0, 1, 2, 3, 4, 5, 6, 7, 8].map(i => [-7.4, 7.4].map(x => [x, 0, i * 6])), [1, 1, 1], p => [p[0], -9, p[2]], 1, 4) };
  },
  space() {
    const w = (s) => [[s * .55, .02, -1.5], [s * 3.1, -.42, -2.1], [s * 3.2, -.42, -1.5], [s * .5, .05, 1]];
    const hull = model().loft([[-2, [[-.5, -.1], [-.55, .2], [0, .42], [.55, .2], [.5, -.1], [0, -.2]]], [-.9, [[-.72, -.12], [-.66, .24], [0, .56], [.66, .24], [.72, -.12], [0, -.26]]], [.8, [[-.46, -.1], [-.4, .16], [0, .34], [.4, .16], [.46, -.1], [0, -.2]]], [2.3, [[-.2, -.06], [-.17, .06], [0, .13], [.17, .06], [.2, -.06], [0, -.1]]], [3.2, [[-.04, -.03], [-.04, .02], [0, .04], [.04, .02], [.04, -.03], [0, -.04]]]], [.92, .94, 1], 0);
    for (const s of [-1, 1]) { const q = w(s); hull.quad(...q, [1, 1, 1, 0, 1], [0, -5, 0], 2, 2).quad(...q.map(p => [p[0], p[1] - .09, p[2]]), [.5, .52, .6], [0, 5, 0], 2, 2).quad([s * .5, .2, -1.9], [s * .9, 1.35, -2.4], [s * .92, 1.35, -1.95], [s * .52, .26, -.7], [1, 1, 1, 0, 1], [0, .5, 0]).box(s * 3.15, -.56, -1.5, .16, .2, 1.9, [.8, .84, .95]).box(s * .42, -.1, -2.05, .42, .34, .3, [.2, .22, .3]).box(s * 3.15, -.5, -2.5, .1, .1, .1, [1, .3, .2, 1]); }
    const rocks = [0, 1, 2].map(k => { const m = model(), P = (a, b) => { const x = Math.sin(a) * Math.cos(b), y = Math.cos(a), z = Math.sin(a) * Math.sin(b), r = .72 + .6 * noise(x * 1.7 + 9 + k * 5, y * 1.7 + z * 1.3 + 4); return [x * r, y * r * .8, z * r]; }; for (let i = 0; i < 7; i++) for (let j = 0; j < 9; j++) { const a = i / 7 * 3.14159, a2 = (i + 1) / 7 * 3.14159, b = j / 9 * 6.28318, b2 = (j + 1) / 9 * 6.28318; m.quad(P(a, b), P(a, b2), P(a2, b2), P(a2, b), [.8, .76, .78], [0, 0, 0], .5, .5); } return m; });
    const gate = model(); for (let i = 0; i < 8; i++) { const a = i / 8 * 6.28318 + .39, b = a + .785, p = (r, t, z) => [Math.cos(t) * r, Math.sin(t) * r, z]; gate.quad(p(6.2, a, -.5), p(6.2, b, -.5), p(7.2, b, -.5), p(7.2, a, -.5), [.75, .8, .9], [0, 0, 9], 2, 1).quad(p(6.2, a, -.5), p(6.2, b, -.5), p(6.2, b, .5), p(6.2, a, .5), [1, 1, 1, 1, i % 2 ? 1 : 2], [Math.cos(a) * 9, Math.sin(a) * 9, 0]).quad(p(7.2, a, -.5), p(7.2, b, -.5), p(7.2, b, .5), p(7.2, a, .5), [.5, .55, .7], [0, 0, 0], 2, 1); }
    const st = model().grid([0, 1, 2, 3, 4, 5, 6, 7, 8].map(i => Array.from({ length: 33 }, (_, j) => { const a = i / 8 * 6.28318, b = j / 32 * 6.28318, r = 10 + Math.cos(a) * 1.3; return [r * Math.cos(b), Math.sin(a) * 1.1, r * Math.sin(b)]; })), (p, n, i, j) => (i === 2 || i === 6) && j % 4 ? [1, .9, .7, 1] : [.85, .88, .98], p => { const l = Math.hypot(p[0], p[2]) || 1; return [p[0] / l * 10, 0, p[2] / l * 10]; }, 16, 2, true).box(0, -.4, 0, 20, .8, .7, [.7, .74, .85], .5, 1).box(0, -.4, 0, .7, .8, 20, [.7, .74, .85], .5, 1).lathe([[0, -5], [1.4, -3.6], [1.8, 0], [1.4, 3], [.3, 4], [.08, 8]], 12, [.9, .92, 1], 0, 0, 0, 4, 4);
    return { hull, canopy: model().loft([[-.75, cabin(.3, .4, .52)], [-.2, cabin(.33, .34, .72)], [.5, cabin(.28, .28, .6)], [1.25, cabin(.12, .2, .26)]], [.08, .12, .2], .3), rocks, gate, station: st, planet: model().ball(1, 24, [1, 1, 1], 0, 0, 0, 2, 1) };
  },
  temple() {
    const m = model(), S = [1, .98, 1], g = model();
    m.lathe([[0, .7], [7.4, .7], [7.4, .35], [8.4, .35], [8.4, 0], [9.4, 0], [9.4, -1.5]], 24, S, 0, 0, 0, 20, 5);
    for (let i = 0; i < 10; i++) { const a = i / 10 * 6.28318 + .314, x = Math.cos(a) * 6.5, z = Math.sin(a) * 6.5, h = i === 3 ? 2.6 : i === 7 ? 4 : 6.6; m.box(x, .7, z, 1.15, .35, 1.15, S, .5, .5).lathe([[.46, 1.05], [.42, 1.2], [.36, h * .6], [.38, h]], 10, S, x, 0, z, 3, 3); if (h > 6) m.box(x, h, z, 1.2, .4, 1.2, S, .5, .5); g.box(x, .72, z, 1.3, .06, 1.3, [1, 1, 1, 1, i % 2 ? 1 : 2]); }
    const arc = (a, b, r1, r2, y, h) => { const p = (r, t, yy) => [Math.cos(t) * r, yy, Math.sin(t) * r], o = [0, y + h / 2, 0], mid = [Math.cos((a + b) / 2) * 6.5, y + h / 2, Math.sin((a + b) / 2) * 6.5]; m.quad(p(r1, a, y), p(r1, b, y), p(r1, b, y + h), p(r1, a, y + h), S, mid, 4, 1).quad(p(r2, a, y), p(r2, b, y), p(r2, b, y + h), p(r2, a, y + h), S, mid, 4, 1).quad(p(r1, a, y + h), p(r1, b, y + h), p(r2, b, y + h), p(r2, a, y + h), S, mid, 4, 1).quad(p(r1, a, y), p(r1, b, y), p(r2, b, y), p(r2, a, y), S, mid, 4, 1); return o; };
    for (const i of [0, 1, 4, 5, 8, 9]) if (![2, 3, 6, 7].includes(i)) arc(i / 10 * 6.28318 + .314, (i + 1) / 10 * 6.28318 + .314, 5.9, 7.1, 7, .7);
    m.lathe([[2.2, .7], [2, 1.1], [1.3, 1.25], [1.1, 1.9], [1.5, 2.1], [0, 2.1]], 8, S, 0, 0, 0, 6, 2); g.lathe([[2.05, 1.12], [1.98, 1.18]], 24, [1, 1, 1, 1, 1]);
    for (let i = 0; i < 9; i++) m.box(0, -.4 - i * .02, 9.8 + i * 1.7, 2.4, .5, 1.3, S, .5, .5);
    const r = rng(12), isl = model(); for (let i = 0; i < 16; i++) { const a = i / 16 * 6.28318 + r() * .3, d = 46 + r() * 34, x = Math.cos(a) * d, z = Math.sin(a) * d, h = 9 + r() * 22, w = 6 + r() * 8; const row = Array.from({ length: 6 }, (_, k) => Array.from({ length: 9 }, (_, j) => { const t = k / 5, q = w * Math.max(.012, 1 - t) ** 1.3 * (.75 + .5 * noise(j % 8 + i * 9, k)); return [x + q * Math.cos(j / 8 * 6.28318), -1 + h * t, z + q * Math.sin(j / 8 * 6.28318)]; })); isl.grid(row, (p, n, k) => k > 3 ? [.95, .98, 1.15] : [.55, .58, .75], p => [x, p[1] - 2, z], 3, 3, true); }
    const cr = model(), T = [0, 1.7, 0], D = [0, -1.7, 0]; for (let i = 0; i < 6; i++) { const p = (k, y) => [Math.cos(k / 6 * 6.28318) * .72, y, Math.sin(k / 6 * 6.28318) * .72], c = [.9, .95, 1, .55, i % 2 ? 1 : 0]; cr.quad(p(i, -.5), p(i + 1, -.5), p(i + 1, .5), p(i, .5), c, [0, 0, 0]).tri(p(i, .5), p(i + 1, .5), T, c, [0, 0, 0]).tri(p(i, -.5), p(i + 1, -.5), D, c, [0, 0, 0]); }
    return { m, g, isl, cr, moon: model().ball(1, 14, [1, .96, .88, .8], 0, 0, 0, 2, 1), sea: model().grid(Array.from({ length: 13 }, (_, i) => Array.from({ length: 13 }, (_, j) => [(j - 6) * 22, 0, (i - 6) * 22])), [.35, .5, .75, .3], p => [p[0], -9, p[2]], 30, 30) };
  },
  cubes() {
    const r = rng(21), solid = [];
    for (let k = 0; k < 3; k++) { const m = model(); for (let i = 0; i < 26; i++) { const s = r() < .5 ? -1 : 1, x = s * (3.4 + r() * 13), h = 1.2 + r() ** 2 * 13, w = .9 + r() * 1.3; m.box(x, -4, r() * 32, w, h, w, [.55, .68, 1, .16, r() < .3 ? 2 : 1], .5, .5); } solid.push(m); }
    const lines = solid.map(m => { const o = model(); for (let i = 0; i < m.v.length; i += 13 * 36) { const X = [], Y = [], Z = []; for (let j = 0; j < 36; j++) { X.push(m.v[i + j * 13]); Y.push(m.v[i + j * 13 + 1]); Z.push(m.v[i + j * 13 + 2]); } const [a, b, y, t, e, f] = [Math.min(...X), Math.max(...X), Math.min(...Y), Math.max(...Y), Math.min(...Z), Math.max(...Z)], q = .035, c = [.8, .9, 1, 1, m.v[i + 12]]; for (const x of [a, b]) for (const z of [e, f]) o.box(x, y, z, q, t - y, q, c); for (const z of [e, f]) o.box((a + b) / 2, t, z, b - a, q, q, c); for (const x of [a, b]) o.box(x, t, (e + f) / 2, q, q, f - e, c); } return o; });
    return { solid, lines, core: model().box(0, -.6, 0, 1.2, 1.2, 1.2, [.5, .62, .9, .25, 1], .5, .5) };
  },
  ride() {
    const ground = [0, 1, 2].map(k => model().grid(Array.from({ length: 21 }, (_, i) => Array.from({ length: 25 }, (_, j) => { const x = (j - 12) * 2.6, z = i * 2, q = Math.min(1, Math.min(i, 20 - i) / 5), e = q * q * (3 - 2 * q); return [x, .3 * noise(x * .3 + k * 9, z * .3) * e * Math.min(1, Math.abs(x) / 3) + Math.max(0, Math.abs(x) - 7) ** 1.35 * .32, z]; })), [1, 1, 1], p => [p[0], p[1] - 5, p[2]], 14, 10));
    const trees = [0, 1, 2].map(k => { const r = rng(61 + k * 13), m = model(); for (let i = 0; i < 26; i++) { const s = i % 2 ? 1 : -1, x = s * (5.4 + r() ** 1.4 * 20), z = r() * 40, y = Math.max(0, Math.abs(x) - 7) ** 1.35 * .32, h = 3 + r() * 4.2; m.lathe([[.16, -.4], [.12, h * .3]], 5, [.3, .22, .2], x, y, z); for (let q = 0; q < 4; q++) { const w = h * (.27 - q * .055), b = h * (.18 + q * .2); m.lathe([[w * 1.02, b - .08], [w, b], [w * .5, b + h * .17], [.03, b + h * .31]], 7, (p, n, ii) => ii === 0 ? [.07, .16, .17] : ii === 1 ? [.2, .36, .36] : [.86, .93, 1], x, y, z); } } return m; });
    const J = [1, 1, 1, 0, 1], P = [.13, .14, .2], m = model();
    m.limb([-.2, .16, -.42], [-.02, .62, -.26], .12, .13, P).limb([-.02, .62, -.26], [.02, .98, -.06], .14, .17, P).limb([-.2, .16, .42], [-.06, .6, .36], .12, .13, P).limb([-.06, .6, .36], [.02, .98, .06], .14, .17, P);
    m.limb([.02, .9, 0], [.14, 1.5, .04], .23, .27, J).limb([.12, 1.42, .26], [.02, 1.2, .72], .1, .085, J).limb([.02, 1.2, .72], [-.2, 1.24, 1.06], .085, .07, J).limb([.12, 1.42, -.22], [.12, 1.16, -.66], .1, .085, J).limb([.12, 1.16, -.66], [-.12, 1.3, -.98], .085, .07, J);
    m.ball(.085, 5, [.1, .1, .14], -.24, 1.25, 1.12).ball(.085, 5, [.1, .1, .14], -.16, 1.32, -1.04).ball(.17, 8, [1, 1, 1, 0, 2], .13, 1.67, .06).limb([.11, 1.42, .04], [.13, 1.6, .06], .09, .08, [.13, .14, .2]).box(.12, 1.62, .2, .22, .1, .07, [1, .62, .2, .7]).box(-.2, .06, -.42, .3, .14, .2, [.08, .08, .1]).box(-.2, .06, .42, .3, .14, .2, [.08, .08, .1]);
    const bd = model().grid([[-1.06, .16, .07], [-.92, .05, .13], [-.6, 0, .15], [.6, 0, .15], [.92, .05, .13], [1.06, .16, .07]].map(([z, y, w]) => [[-.2 - w, y, z], [-.2 + w, y, z]]), [1, 1, 1, .25, 2], p => [p[0], p[1] - 3, p[2]]);
    return { ground, trees, m, bd, peak: model().grid(Array.from({ length: 9 }, (_, i) => Array.from({ length: 41 }, (_, j) => { const a = (j / 40 - .5) * 3.4, t = i / 8, h = (.35 + .65 * noise(j * .55, 3)) * (.6 + .4 * noise(j * 1.7, 8)); return [Math.sin(a) * (170 - t * 30 + 14 * noise(j, i)), -30 + t * 92 * h, Math.cos(a) * (170 - t * -26 * noise(j * .8, i + 4))]; })), (p, n, i) => i > 4 ? [.95, .97, 1] : [.42, .46, .62], p => [p[0] * 1.2, p[1] - 30, p[2] * 1.2], 12, 5) };
  },
};

const KIT = statueKit({ model, paint, noise, rng, norm, sub, cross }); Object.assign(TEX, KIT.TEX);
export const PS2 = ['statue', 'racer', 'fighter', 'temple', 'cubes', 'ride'];
const NEEDS = { statue: [], racer: ['car', 'city'], fighter: ['space'], temple: ['temple'], cubes: ['cubes'], ride: ['ride'] };
export function createPS2(gl) {
  const made = {}, tex = {}, buf = new Map(), pr = {}; let fb = null, V, K = [0, 0], cx = {};
  const compile = (vs, fs) => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS) && !gl.isContextLost()) console.error('ps2', gl.getShaderInfoLog(h)); gl.attachShader(p, h); }
    ['p', 'n', 'c', 'w', 's'].forEach((a, i) => gl.bindAttribLocation(p, i, a)); gl.linkProgram(p); const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name; u[n] = gl.getUniformLocation(p, n); } return { p, u }; };
  const quad = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, quad); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
  const drawn = new Map();
  const T = n => { const own = typeof n !== 'string'; if (own ? drawn.has(n) : tex[n]) return own ? drawn.get(n) : tex[n]; const c = own ? n : TEX[n](), t = gl.createTexture(); if (own) { if (drawn.size > 3) { const [k, o] = drawn.entries().next().value; gl.deleteTexture(o); drawn.delete(k); } drawn.set(n, t); } else tex[n] = t; gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, c); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, n === 'stars' ? gl.LINEAR : gl.LINEAR_MIPMAP_LINEAR); return t; };
  const G = n => made[n] ||= BUILD[n]();
  const bind = (unit, t) => { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t); };
  const attr = n => { for (let i = 0; i < 5; i++) i < n ? gl.enableVertexAttribArray(i) : gl.disableVertexAttribArray(i); };
  const full = () => { attr(1); gl.bindBuffer(gl.ARRAY_BUFFER, quad); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); };
  function target(w, h, depth, most = 4) { const t = gl.createTexture(), f = gl.createFramebuffer(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); let d; if (depth && gl.blitFramebuffer) { const n = Math.min(most, gl.getParameter(gl.MAX_SAMPLES)), m = gl.createFramebuffer(), c = gl.createRenderbuffer(); d = gl.createRenderbuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, m); gl.bindRenderbuffer(gl.RENDERBUFFER, c); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, n, gl.RGBA8, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.RENDERBUFFER, c); gl.bindRenderbuffer(gl.RENDERBUFFER, d); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, n, gl.DEPTH_COMPONENT24, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, d); return { t, f, d, c, m, w, h, most }; } if (depth) { d = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, d); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT16, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, d); } return { t, f, d, w, h }; }
  function use(o) { gl.useProgram(o.p); return o.u; }
  // o: tex, shine, alpha, uv offset
  function put(m, M = at(), o = {}) {
    let b = buf.get(m); if (!b) { b = { n: m.v.length / 13, b: gl.createBuffer() }; gl.bindBuffer(gl.ARRAY_BUFFER, b.b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(m.v), gl.STATIC_DRAW); buf.set(m, b); }
    const u = use(pr.main); attr(5); gl.bindBuffer(gl.ARRAY_BUFFER, b.b); let q = 0; [3, 3, 4, 2, 1].forEach((n, i) => { gl.vertexAttribPointer(i, n, gl.FLOAT, false, 52, q); q += n * 4; });
    gl.uniformMatrix4fv(u.M, false, M); gl.uniform3f(u.G, o.shine || 0, o.alpha ?? 1, o.flat ? 1 : 0); gl.uniform2f(u.UO, ...(o.uo || [0, 0])); gl.uniform3f(u.A, ...(o.tint || cx.A)); bind(0, T(o.tex || 'white'));
    const tr = o.alpha < 1; if (tr) { gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.SRC_ALPHA, o.add ? gl.ONE : gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE); gl.depthMask(false); } gl.drawArrays(gl.TRIANGLES, 0, b.n); if (tr) { gl.disable(gl.BLEND); gl.depthMask(true); }
  }
  function begin({ eye, to, roll = 0, tan = .5, bend = [0, 0], clip, fog, near, far, light, lc, amb }) {
    V = camera(eye, to, roll, tan, cx.asp, clip); K = bend; const u = use(pr.main); gl.uniformMatrix4fv(u.V, false, V); gl.uniform2f(u.K, ...K); gl.uniform3f(u.A, ...cx.A); gl.uniform3f(u.B, ...cx.B); gl.uniform3f(u.E, ...eye); gl.uniform3f(u.L, ...norm(light)); gl.uniform3f(u.LC, ...lc); gl.uniform3f(u.AM, ...amb); gl.uniform3f(u.FC, ...fog); gl.uniform2f(u.FG, near, far); gl.uniform1i(u.X, 0); gl.uniform1i(u.Y, 1); bind(1, T('chrome')); gl.enable(gl.DEPTH_TEST);
  }
  function sky(a, b, d, hz, off = 0) { const u = use(pr.sky); gl.disable(gl.DEPTH_TEST); gl.uniform3f(u.a, ...a); gl.uniform3f(u.b, ...b); gl.uniform3f(u.d, ...d); gl.uniform4f(u.O, off, hz, cx.w / 512, cx.h / 512); gl.uniform1i(u.X, 0); bind(0, T('stars')); full(); }
  function glow(list) { const u = use(pr.glow); attr(1); gl.bindBuffer(gl.ARRAY_BUFFER, quad); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.uniformMatrix4fv(u.V, false, V); gl.uniform2f(u.K, ...K); gl.uniform2f(u.Z, cx.asp < 1 ? 1 : 1 / cx.asp, cx.asp < 1 ? cx.asp : 1); gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.ONE, gl.ONE, gl.ZERO, gl.ONE); gl.depthMask(false); for (const [x, y, z, s, c, k = 1, h = 0] of list) { gl.uniform4f(u.Q, x, y, z, s * 1.6); gl.uniform3f(u.C, c[0] * k, c[1] * k, c[2] * k); gl.uniform1f(u.H, h); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); } gl.disable(gl.BLEND); gl.depthMask(true); }
  const mixc = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k), sc = (a, k) => a.map(v => v * k), hash = n => { const v = Math.sin(n * 91.7) * 4375.3; return v - Math.floor(v); };
  function drawCar(c, M, t, spin, shine = .55, eo = 0) { put(c.body, M, { shine }); put(c.glass, M, { shine: shine * 1.4 }); put(c.lights, M); for (const [x, z] of [[-.9, -1.32], [.9, -1.32], [-.9, 1.36], [.9, 1.36]]) put(c.wheel, chain(M, at(x, .35, z), RX(spin)), { shine: .1 }); }

  const W = {
    racer(t) {
      const c = G('car'), g = G('city'), L = 48, d = t * 27, off = d % L, seg = Math.floor(d / L), A = cx.A, B = cx.B, haze = mixc([.1, .09, .22], sc(A, .5), .3);
      const bend = [.0011 * Math.sin(t * .17) + .0006 * Math.sin(t * .31), .00016 * Math.sin(t * .13)], x = 1.9 * Math.sin(t * .23), lean = Math.cos(t * .23) * .05;
      sky(haze, [.015, .015, .06], [.02, .02, .05], .52, -bend[0] * 60);
      const v = { eye: [x * .72 + .25 * Math.sin(t * .4), 1.75 + .05 * Math.sin(t * 9) * .2, -5.4], to: [x * .9, 1.15, 5], roll: lean * .6, tan: .5, bend, fog: haze, near: 25, far: 215, light: [.3, .8, -.5], lc: [.5, .52, .7], amb: [.42, .42, .56] };
      begin(v);
      const M = chain(at(x, 0, 0), RY(lean * 1.7), RZ(-lean * .5)), cars = [0, 1, 2, 3].map(i => { const z = 170 - ((t * (9 + i * 1.3) + i * 47) % 190); return [[-4.6, 4.6, 0, -4.6][i], z]; });
      const pass = (mir) => { for (let i = 5; i >= 0; i--) { const k = (seg + i) % 4, m = chain(mir, at(0, 0, i * L - off - 12)); put(g.blocks[k], m, { tex: 'tower' }); put(g.posts[k], m); } cars.forEach(([a, z], i) => put(c.body, chain(mir, at(a, 0, z)), { shine: .3, tint: [[.85, .87, .92], B, [.12, .13, .17], [.75, .1, .12]][i] })); cars.forEach(([a, z]) => { put(c.glass, chain(mir, at(a, 0, z)), { shine: .4 }); put(c.lights, chain(mir, at(a, 0, z))); }); };
      pass(at(0, 0, 0, 1, -1, 1)); drawCar(c, chain(at(0, 0, 0, 1, -1, 1), M), t, d / .35, .4);
      for (let i = 5; i >= 0; i--) put(g.road, at(0, .001, i * L - off - 12), { tex: 'road', alpha: .72, shine: .1 });
      pass(at()); drawCar(c, M, t, d / .35);
      const gl_ = []; for (let i = 5; i >= 0; i--) for (const z of [8, 32]) for (const s of [-1, 1]) { const q = i * L - off - 12 + z; if (q > -4) gl_.push([s * 5.8, 7.1, q, 1.5, [1, .78, .45], .55, .25], [s * 5.8, -7.1, q, 1.9, [1, .7, .4], .14]); }
      cars.forEach(([a, z]) => gl_.push([a - .6, .72, z - 2.2, .5, [1, .12, .08], .6], [a + .6, .72, z - 2.2, .5, [1, .12, .08], .6]));
      for (const s of [-1, 1]) gl_.push([x + s * .6, .72, -2.3, .55, [1, .12, .06], .6, .3], [x + s * .6, -.6, -2.2, .7, [1, .12, .06], .22]);
      gl_.push([x, .12, -1.6, 1.7, A, .16], [x, .12, .8, 1.7, A, .12]); glow(gl_);
    },
    fighter(t) {
      const g = G('space'), A = cx.A, B = cx.B, d = t * 34, x = 1.7 * Math.sin(t * .37), y = 1 * Math.sin(t * .29 + 1), roll = -Math.cos(t * .37) * .5;
      sky(mixc([.05, .06, .16], sc(A, .4), .35), [.004, .006, .02], [.01, .01, .035], .28, t * .002);
      const v = { eye: [x * .55, 1.7 + y * .5, -7.2], to: [x * .7, y * .8 + .3, 8], roll: roll * .16, tan: .5, fog: [.02, .025, .07], near: 60, far: 420, light: [-.5, .75, -.45], lc: [1.1, 1.04, .96], amb: [.3, .33, .46] };
      begin({ ...v, far: 5000, near: 900 }); put(g.planet, chain(at(-70, -118, 330, 150), RZ(.35), RY(t * .008)), { tex: 'planet' }); glow([[-70, -118, 326, 210, mixc([.25, .5, 1], A, .35), .33]]);
      put(g.station, chain(at(52, 34, 180, 2.1), RX(-.5), RZ(.3), RY(t * .1)), { tex: 'hull', shine: .1 }); glow([[52, 34, 170, 14, [1, .85, .6], .16], [120, 120, 420, 34, [1, .93, .8], .8, .9]]);
      begin(v); const N = 26, gl_ = [];
      for (let i = 0; i < N; i++) { const s = i * 17.3, z = 330 - ((d * .9 + s * 19) % 345), a = hash(i) * 6.28, r = 9 + hash(i + 50) * 46, k = .9 + hash(i + 9) * 3.6; put(g.rocks[i % 3], chain(at(Math.cos(a) * r, Math.sin(a) * r * .8, z, k), RX(t * (.2 + hash(i) * .5) + i), RY(i)), { tex: 'rock' }); }
      for (let i = 2; i >= 0; i--) { const z = i * 105 + 100 - (d % 105); if (z > -8) { put(g.gate, chain(at(Math.sin((Math.floor(d / 105) + i) * 2.1) * 2.6, 0, z), RZ(t * .25)), { tex: 'hull', shine: .15 }); } }
      const M = chain(at(x, y, 0), RZ(roll), RX(Math.cos(t * .29 + 1) * -.09)); put(g.hull, M, { tex: 'hull', shine: .28 }); put(g.canopy, M, { shine: .9 });
      const p = (a, b, c) => [0, 1, 2].map(i => M[i] * a + M[4 + i] * b + M[8 + i] * c + M[12 + i]), f = .9 + .1 * Math.sin(t * 31);
      for (const s of [-1, 1]) { for (let i = 0; i < 6; i++) gl_.push([...p(s * .42, .07, -2.3 - i * .36), .62 - i * .075, mixc([.45, .75, 1], A, .3), .6 * f * (1 - i * .13)]); gl_.push([...p(s * 3.15, -.46, -2.5), .3, [1, .25, .15], .5 + .4 * Math.sin(t * 2)]); }
      for (let i = 0; i < 34; i++) { const a = hash(i + 200) * 6.28, r = 3 + hash(i + 300) * 24, z = 150 - ((t * 95 + hash(i + 400) * 170) % 160); gl_.push([Math.cos(a) * r, Math.sin(a) * r, z, .1, [.7, .85, 1], .9]); } glow(gl_);
    },
    temple(t) {
      const g = G('temple'), A = cx.A, B = cx.B, haze = mixc([.2, .26, .46], sc(A, .7), .3), a = t * .07 + .6, r = 17.5 + 2.5 * Math.sin(t * .09), h = 4.1 + 1.6 * Math.sin(t * .11);
      sky(haze, [.03, .04, .14], sc(haze, .5), .46, a / 6.28318 * 2);
      const eye = [Math.cos(a) * r, h, Math.sin(a) * r], v = { eye, to: [0, 3.6, 0], tan: .47, fog: haze, near: 26, far: 118, light: [-.6, .6, .5], lc: [.72, .74, .86], amb: [.36, .4, .58] }; begin({ ...v, near: 900, far: 5000 });
      const mo = [-150, 92, 125]; put(g.moon, at(...mo, 17), { tex: 'rock' }); glow([[...mo, 46, [.8, .85, 1], .4]]); put(g.moon, at(mo[0], -mo[1], mo[2], 17), { tex: 'rock' }); begin(v);
      const by = 4 + .22 * Math.sin(t * .8), C = m => chain(m, at(0, by, 0), RY(t * .5)), all = m => { put(g.isl, m, { tex: 'rock' }); put(g.m, m, { tex: 'stone' }); put(g.g, m); put(g.cr, C(m), { shine: .7 }); for (let i = 0; i < 5; i++) { const q = t * .4 + i * 1.2566; put(g.cr, chain(m, at(Math.cos(q) * 2.7, by + .5 * Math.sin(t + i), Math.sin(q) * 2.7, .22), RY(t)), { shine: .5 }); } };
      gl.disable(gl.DEPTH_TEST); gl.enable(gl.DEPTH_TEST); all(at(0, -1, 0, 1, -1, 1)); put(g.sea, at(0, -.5, 0), { tex: 'water', alpha: .55, shine: .12, uo: [t * .012, t * .02] }); all(at());
      const gl_ = [[0, by, 0, 3.6, mixc([.5, .8, 1], A, .5), .42, .35], [0, -1.2 - by, 0, 3, A, .14]]; for (let i = 0; i < 26; i++) { const q = hash(i) * 6.28 + t * .05 * (hash(i + 5) - .3), rr = 3 + hash(i + 20) * 10; gl_.push([Math.cos(q) * rr, .8 + ((hash(i + 40) * 6 + t * .22) % 6.5), Math.sin(q) * rr, .16, i % 2 ? [1, .88, .55] : B, .55 + .4 * Math.sin(t * 1.4 + i)]); } glow(gl_);
    },
    cubes(t) {
      const g = G('cubes'), A = cx.A, B = cx.B, L = 32, d = t * 3.2, off = d % L, seg = Math.floor(d / L), haze = mixc([.05, .1, .28], sc(A, .5), .3);
      sky(haze, [.005, .01, .04], [.01, .02, .08], .5); begin({ eye: [1.2 * Math.sin(t * .19), .8 + .7 * Math.sin(t * .13), -3], to: [1.4 * Math.sin(t * .15 + 1), .2, 14], roll: .06 * Math.sin(t * .17), tan: .52, fog: haze, near: 8, far: 78, light: [.2, 1, -.4], lc: [.6, .7, .95], amb: [.25, .3, .5] });
      const y = .7 + .2 * Math.sin(t * .7), M = chain(at(0, y, 7), RY(t * .5), RX(t * .37)), gl_ = [];
      for (let i = 3; i >= 0; i--) { const k = (seg + i) % 3, m = at(0, 0, i * L - off - 6); const r = chain(at(0, -8, 0, 1, -1, 1), m); put(g.solid[k], r, { alpha: .1, shine: .3, add: 1 }); put(g.lines[k], r, { alpha: .22, add: 1 }); put(g.solid[k], m, { alpha: .3, shine: .5, add: 1 }); put(g.lines[k], m, { alpha: .75, add: 1 }); }
      put(g.core, chain(at(0, -8, 0, 1, -1, 1), M), { alpha: .25, shine: .5 }); put(g.core, M, { alpha: .62, shine: .8 });
      for (let i = 0; i < 7; i++) { const c = i % 2 ? mixc(A, [.6, .85, 1], .5) : B; for (let j = 0; j < 9; j++) { const q = t * (.8 + i * .07) - j * .055 + i * .9, r = 1.7 + .5 * Math.sin(t * .3 + i); gl_.push([Math.cos(q) * r, y + Math.sin(q * 1.3 + i) * 1.1, 7 + Math.sin(q) * r, .3 * (1 - j * .09), c, .6 * (1 - j * .1), j ? 0 : .5]); } }
      for (let i = 0; i < 24; i++) gl_.push([(hash(i) - .5) * 16, (hash(i + 30) - .4) * 9, 50 - ((d * 1.3 + hash(i + 60) * 54) % 54), .09, [.7, .85, 1], .6]); gl_.push([0, y, 7, 2.4, A, .3]); glow(gl_);
    },
    ride(t) {
      const g = G('ride'), A = cx.A, B = cx.B, L = 40, d = t * 15, off = d % L, seg = Math.floor(d / L), haze = mixc([.62, .5, .66], A, .16), x = 2.5 * Math.sin(t * .55), lean = Math.cos(t * .55), hop = Math.max(0, Math.sin(t * .42)) ** 12 * 2.2;
      sky(haze, [.13, .2, .5], haze, .55); const bend = [.0016 * Math.sin(t * .21), -.0011 + .0004 * Math.sin(t * .3)];
      const v = { eye: [x * .6 + .6, 2.5 + hop * .4, -5.2], to: [x * .8, 1.1 + hop * .5, 5], roll: lean * .05, tan: .5, bend, fog: haze, near: 22, far: 128, light: [.65, .5, .3], lc: [.8, .56, .44], amb: [.34, .4, .66] };
      begin({ ...v, bend: [0, 0], near: 100, far: 420 }); put(g.peak, at(-bend[0] * 9000, -4, 40), { tex: 'snow' }); glow([[70, 46, 190, 26, [1, .8, .55], .75, .5]]); begin(v);
      for (let i = 3; i >= 0; i--) { const k = (seg + i) % 3, m = at(0, 0, i * L - off - 10); put(g.ground[k], m, { tex: 'snow' }); put(g.trees[k], m); }
      const M = chain(at(x, .06 + hop, 0), RY(lean * .5 + hop * .5), RZ(-lean * .34), at(.2, 0, 0)); put(g.bd, M, { shine: .3 }); put(g.m, M, { shine: .05 });
      const gl_ = []; if (hop < .15) for (let i = 0; i < 16; i++) { const k = (t * 2.2 + hash(i)) % 1; gl_.push([x - .1 + (hash(i + 7) - .5) * .7 * (1 + k * 2) + lean * k * .8, .1 + k * (1 - k) * 2.2 * (.5 + hash(i + 3)), -.6 - k * 2.4, .28 + k * .3, [.75, .82, 1], .2 * (1 - k)]); }
      for (let i = 0; i < 40; i++) { const z = 34 - ((t * 17 + hash(i + 90) * 40) % 38), y = 8 - ((t * 1.5 + hash(i) * 9) % 9); gl_.push([(hash(i + 31) - .5) * 22 + Math.sin(t + i), y, z, .075, [1, 1, 1], .75]); } glow(gl_);
    },
  };
  const scene = () => { gl.bindFramebuffer(gl.FRAMEBUFFER, fb[0].m || fb[0].f); gl.viewport(0, 0, fb[0].w, fb[0].h); }, person = figureRenderer(gl, scene), statue = createStatue(KIT, { put, glow, begin, sky, person: (d, M, o) => person(d, M, V, o), at, chain, RX, RY, RZ, hash, mixc, sc }); W.statue = (t, info) => statue(t, cx, info);
  const clear = () => { fb?.forEach(f => { gl.deleteTexture(f.t); gl.deleteFramebuffer(f.f); f.d && gl.deleteRenderbuffer(f.d); f.c && gl.deleteRenderbuffer(f.c); f.m && gl.deleteFramebuffer(f.m); }); fb = null; };
  return {
    warm(name) { NEEDS[name].forEach(G); },
    draw(name, t, cols, w, h, info) {
      pr.main ||= compile(VS, FS); pr.glow ||= compile(GV, GF); pr.sky ||= compile(QV, SKY); pr.blur ||= compile(QV, BLUR); pr.post ||= compile(QV, POST);
      const k = Math.min(1, (name === 'statue' ? 1300 : 900) / Math.min(w, h)), iw = Math.max(2, w * k | 0), ih = Math.max(2, h * k | 0);
      const most = info?.step > 1 ? 2 : 4;
      if (!fb || fb[0].w !== iw || fb[0].h !== ih || (fb[0].most || most) !== most) { clear(); fb = [target(iw, ih, 1, most), target(iw >> 2 || 1, ih >> 2 || 1), target(iw >> 2 || 1, ih >> 2 || 1)]; }
      const br = c => { const m = Math.max(...c, .15); return c.map(v => .12 + .88 * v / m); }; cx = { asp: w / h, A: br(cols[0]), B: br(cols[1]), w: iw, h: ih };
      scene(); gl.depthMask(true); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); const busy = W[name](t, info); gl.disable(gl.DEPTH_TEST);
      if (fb[0].m) { gl.bindFramebuffer(gl.READ_FRAMEBUFFER, fb[0].m); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, fb[0].f); gl.blitFramebuffer(0, 0, iw, ih, 0, 0, iw, ih, gl.COLOR_BUFFER_BIT, gl.NEAREST); }
      let u = use(pr.blur); gl.uniform1i(u.X, 0); for (const [a, b, x, y, th] of [[0, 1, 1, 0, name === 'statue' ? .62 : .5], [1, 2, 0, 1, 0]]) { gl.bindFramebuffer(gl.FRAMEBUFFER, fb[b].f); gl.viewport(0, 0, fb[b].w, fb[b].h); bind(0, fb[a].t); gl.uniform2f(u.D, x * 1.4 / fb[1].w, y * 1.4 / fb[1].h); gl.uniform1f(u.H, th); full(); }
      gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, w, h); u = use(pr.post); bind(1, fb[2].t); bind(0, fb[0].t); gl.uniform1i(u.X, 0); gl.uniform1i(u.Y, 1); gl.uniform1f(u.S, name === 'statue' ? .7 : .95); full(); return busy;
    },
    // Give the big buffers back; the next draw makes them again.
    free() { clear(); person.free(); },
  };
}
