// Draws the records, discs and turntable pixel by pixel, lit from fixed lamps so the
// shine stays still while the record turns underneath it, as it does on a real deck.
const rnd = n => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };
const line = (x, s) => { const i = Math.floor(x), f = x - i; return rnd(i + s) * (1 - f) + rnd(i + 1 + s) * f; };
const step = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
function pixels(w, h, f) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const x = c.getContext('2d'), im = x.createImageData(w, h), d = im.data;
  for (let j = 0, k = 0; j < h; j++) for (let i = 0; i < w; i++, k += 4) {
    const p = f(i, j); if (!p) continue;
    d[k] = p[0]; d[k + 1] = p[1]; d[k + 2] = p[2]; d[k + 3] = p[3];
  }
  x.putImageData(im, 0, 0); return c;
}
const LAMPS = [[-.62, -.95, .95, 1, .93, .84, 1, 70], [.95, .55, 1.1, .74, .84, 1, .5, 50], [-1.3, .35, .8, 1, .8, .62, .22, 26]];
// Light on a surface scored with fine circles: bright only where the scores run square to the lamp.
function grooveLight(x, y, tight) {
  const r = Math.hypot(x, y) || 1e-6, tx = -y / r, ty = x / r; let R = 0, G = 0, B = 0;
  for (const [lx, ly, lz, cr, cg, cb, k, n] of LAMPS) {
    let a = lx - x, b = ly - y, c = lz; const L = Math.hypot(a, b, c); a /= L; b /= L; c /= L;
    let hx = a - x * .28, hy = b - y * .28, hz = c + .96; const H = Math.hypot(hx, hy, hz);
    const th = (tx * hx + ty * hy) / H, s = Math.pow(Math.max(0, 1 - th * th), n * tight) * k * (.35 + .65 * Math.min(1, r * 1.25));
    R += s * cr; G += s * cg; B += s * cb;
  }
  return [R, G, B];
}
const LABEL = .335, GAPS = [.405, .53, .655, .77, .865, .955];
export function vinylBase(n) {
  const px = 2 / n;
  return pixels(n, n, (i, j) => {
    const x = (i + .5) * px - 1, y = (j + .5) * px - 1, r = Math.hypot(x, y); if (r > 1 || r < LABEL - px) return null;
    const edge = Math.min(1, (1 - r) / px, (r - LABEL + px) / px);
    const a = Math.atan2(y, x), g = line(r * 210, 3) * .6 + line(r * 90, 9) * .4;
    let v = 11 + g * 9 + Math.sin(a * 3 + r * 26) * .8 + rnd(i * 1.7 + j * 311.3) * 3;
    if (GAPS.some(q => Math.abs(r - q) < .0045)) v = 7;
    if (rnd(i * 3.1 + j * 71.7) > .9996) v += 60; // dust
    return [v * 1.03, v * .98, v, 255 * edge];
  });
}
export function vinylLight(n) {
  const px = 2 / n;
  return pixels(n, n, (i, j) => {
    const x = (i + .5) * px - 1, y = (j + .5) * px - 1, r = Math.hypot(x, y); if (r > 1) return null;
    if (r < LABEL) { const s = 22 * step(.5, -.4, x * .7 + y); return r < .022 ? null : [255, 245, 230, s]; }
    const smooth = r < .4 || r > .967 || GAPS.some(q => Math.abs(r - q) < .0045);
    const g = smooth ? .3 : .5 + .75 * line(r * 260, 21) * (.55 + .45 * line(r * 34, 5));
    let [R, G, B] = grooveLight(x, y, smooth ? .5 : .75 + .7 * line(r * 48, 40));
    // The faint colour fringe that tight grooves give off beside the main glare.
    const hue = r * 17 + Math.atan2(y, x) * 2, f = .1 * Math.min(1, R * 1.4);
    R = R * g + f * (.5 + .5 * Math.sin(hue)) * g; G = G * g + f * (.5 + .5 * Math.sin(hue + 2.1)) * g; B = B * g + f * (.5 + .5 * Math.sin(hue + 4.2)) * g;
    // Raised outer bead.
    const bead = Math.exp(-(((r - .984) / .007) ** 2)) * (.16 + .5 * Math.max(0, (-x * .55 - y * .83)) ** 3); R += bead; G += bead * .96; B += bead * .9;
    const m = Math.max(R, G, B, .001), al = Math.min(1, m) * .8 * Math.min(1, (1 - r) / px);
    return [255 * R / m, 255 * G / m, 255 * B / m, 255 * al];
  });
}
export function dvd(n) {
  const px = 2 / n;
  return pixels(n, n, (i, j) => {
    const x = (i + .5) * px - 1, y = (j + .5) * px - 1, r = Math.hypot(x, y); if (r > 1 || r < .125 - px) return null;
    const al = 255 * Math.min(1, (1 - r) / px, (r - .125 + px) / px);
    const [R, G, B] = grooveLight(x, y, .5);
    if (r < .385) { // clear hub, stacking ring, mirror band
      const ring = Math.exp(-(((r - .29) / .012) ** 2)) * .5 + Math.exp(-(((r - .2) / .006) ** 2)) * .25;
      const v = (r < .33 ? 128 : 172) + 60 * (-x - y) * r * 2 + 90 * ring + R * 60;
      return [v, v + 3, v + 8, r < .33 ? al * .8 : al];
    }
    if (r > .975) { const v = 150 + 90 * (-x * .5 - y * .8); return [v, v, v + 6, al]; }
    // Fine tracks split each lamp into spectra that fan out from the glare.
    let o = [0, 0, 0];
    for (const [lx, ly, , , , , k] of LAMPS) {
      const L = Math.hypot(lx, ly), c = (x * lx + y * ly) / (r * L), side = Math.abs(x * ly - y * lx) / (r * L);
      const w = (side * 1.9 + (1 - r) * .55 + (c < 0 ? .18 : 0)) % 1.35, band = Math.exp(-(side * side) * 2.6) * k;
      o[0] += band * Math.exp(-(((w - .74) / .15) ** 2)); o[1] += band * Math.exp(-(((w - .52) / .13) ** 2)); o[2] += band * Math.exp(-(((w - .3) / .13) ** 2));
    }
    const b = 104 + 34 * (-x * .5 - y * .7) + rnd(j * 9 + i) * 3;
    return [b + o[0] * 125 + R * 150, b + 3 + o[1] * 118 + G * 150, b + 9 + o[2] * 130 + B * 150, al];
  });
}
// The printed paper label, in the cover's own colours.
export function label(n, track, pal) {
  const c = document.createElement('canvas'); c.width = c.height = n; const x = c.getContext('2d'), m = n / 2;
  const css = v => `rgb(${v})`, lum = v => v[0] * .299 + v[1] * .587 + v[2] * .114;
  const [a, b] = pal, ink = lum(a) > 135 ? '#1a1012' : '#fff6ea';
  x.beginPath(); x.arc(m, m, m, 0, 7); x.clip(); x.fillStyle = css(a); x.fillRect(0, 0, n, n);
  x.fillStyle = css(Math.abs(lum(a) - lum(b)) < 30 ? b.map(v => v * .6 | 0) : b); x.fillRect(0, 0, n, n * .3);
  x.strokeStyle = ink; x.globalAlpha = .55; x.lineWidth = n * .004; for (const r of [.955, .93]) { x.beginPath(); x.arc(m, m, m * r, 0, 7); x.stroke(); }
  x.globalAlpha = 1; x.fillStyle = ink; x.textAlign = 'center';
  const fit = (t, size, w, y, wt = 500) => { do x.font = `${wt} ${size}px Outfit, sans-serif`; while (x.measureText(t).width > w && (size -= 1) > n * .035); while (x.measureText(t).width > w && t.length > 4) t = t.slice(0, -2).trimEnd() + '…'; x.fillText(t, m, y); };
  fit('33⅓ RPM', n * .04, n * .2, n * .47); x.textAlign = 'left'; x.font = `500 ${n * .042}px Outfit, sans-serif`; x.fillText('Side A', n * .11, n * .52); x.textAlign = 'right'; x.fillText('Stereo', n * .89, n * .52); x.textAlign = 'center';
  fit(track.title, n * .082, n * .72, n * .69, 600); fit(track.artist, n * .058, n * .62, n * .775); if (track.album) fit(track.album, n * .042, n * .5, n * .85);
  // Paper grain, the pressed ring, and the spindle hole.
  const g = x.getImageData(0, 0, n, n); for (let i = 0; i < g.data.length; i += 4) { const v = (Math.random() - .5) * 13; g.data[i] += v; g.data[i + 1] += v; g.data[i + 2] += v; } x.putImageData(g, 0, 0);
  x.lineWidth = n * .006; x.strokeStyle = '#0000002e'; x.beginPath(); x.arc(m, m, m * .5, 0, 7); x.stroke(); x.strokeStyle = '#ffffff2e'; x.beginPath(); x.arc(m, m + n * .005, m * .5, 0, 7); x.stroke();
  x.fillStyle = '#0a0808'; x.beginPath(); x.arc(m, m, m * .043, 0, 7); x.fill();
  return c;
}
// Walnut plinth with a polished platter and rubber mat; the record sits on top.
export function deck(w) {
  const h = w * .8 | 0, cx = w * .4, cy = h * .5, R = w * .352, px = 1;
  const c = pixels(w, h, (i, j) => {
    const u = i / w, v = j / w, warp = line(u * 5, 70) * .05 + line(u * 17, 80) * .012, q = (v + warp) * 46;
    const grain = .5 + .5 * Math.sin(q + 3 * line(q * .35, 90)), fine = line(v * w * .9 + line(u * 22, 11) * 5, 13) * .6 + line(u * 60 + Math.floor(v * w / 2) * 7.7, 17) * .4;
    let t = .5 + .34 * grain + .28 * (fine - .5), l = (1.12 - .42 * (u * .6 + v)) * (1 - .28 * step(.9, 1.4, Math.hypot(u - .3, v - .2)));
    let p = [(66 + 92 * t) * l, (35 + 56 * t) * l, (19 + 31 * t) * l, 255];
    const e = Math.min(i, j, w - i, h - j) / w; if (e < .006) { const k = j < i * .8 ? 1.35 : .6; p = [p[0] * k, p[1] * k, p[2] * k, 255]; }
    const dx = i - cx, dy = j - cy, r = Math.hypot(dx, dy) / R, sh = Math.hypot(dx - w * .014, dy - w * .02) / R;
    if (r > 1) { const k = 1 - .62 * step(1.09, .98, sh); return [p[0] * k, p[1] * k, p[2] * k, 255]; }
    const x = dx / R, y = dy / R, [gr, gg, gb] = grooveLight(x, y, .18);
    if (r > .952) { // machined rim with strobe dots
      const a = Math.atan2(y, x), dot = Math.abs(((a / 6.2832 * 150) % 1 + 1) % 1 - .5) < .24 && Math.abs(r - .976) < .009, k = dot ? .35 : 1, n = 74 + 26 * line(r * 900, 7);
      return [(n + gr * 145) * k, (n + gg * 145) * k, (n + 3 + gb * 145) * k, 255];
    }
    const m = 19 + 7 * (Math.sin(r * 160) > .55 ? 1 : 0) + gr * 9; return [m, m, m, 255];
  });
  return c;
}
const url = c => new Promise(r => c.toBlob(b => r(`url(${URL.createObjectURL(b)})`)));
// Small versions for the shelf first, then the large ones for the deck.
export async function paintDiscs() {
  const set = async (k, c) => document.documentElement.style.setProperty(k, await url(c)), rest = () => new Promise(r => setTimeout(r, 30));
  await set('--vs', vinylBase(420)); await set('--ls', vinylLight(420)); await rest(); await set('--ds', dvd(420));
  await rest(); const n = Math.min(1100, Math.round(Math.min(innerWidth * .62, 460) * Math.min(devicePixelRatio || 1, 2.5) / 100) * 100 + 100);
  await set('--vb', vinylBase(n)); await rest(); await set('--lb', vinylLight(n)); await rest(); await set('--db', dvd(n)); await rest(); await set('--deck', deck(Math.min(1300, Math.round(n * 1.5))));
}
export const ARM = `<svg viewBox="0 0 1000 800" aria-hidden="true"><defs>
<linearGradient id="tube" x1="0" x2="1"><stop offset="0" stop-color="#6d6a68"/><stop offset=".25" stop-color="#fdfcfa"/><stop offset=".45" stop-color="#c9c5c1"/><stop offset=".8" stop-color="#5d5957"/><stop offset="1" stop-color="#8f8b88"/></linearGradient>
<linearGradient id="wt" x1="0" x2="1"><stop offset="0" stop-color="#1b1919"/><stop offset=".28" stop-color="#77716e"/><stop offset=".5" stop-color="#3a3635"/><stop offset="1" stop-color="#0d0c0c"/></linearGradient>
<radialGradient id="cap" cx=".36" cy=".3"><stop offset="0" stop-color="#fff"/><stop offset=".4" stop-color="#b9b4b0"/><stop offset="1" stop-color="#4b4745"/></radialGradient></defs>
<rect x="852" y="62" width="16" height="70" fill="url(#tube)"/><rect x="834" y="52" width="52" height="56" rx="6" fill="url(#wt)"/><path d="M834 64h52M834 70h52M834 96h52" stroke="#000" stroke-opacity=".5" stroke-width="2"/>
<rect x="854" y="150" width="12" height="452" fill="url(#tube)"/><rect x="849" y="596" width="22" height="24" rx="3" fill="url(#wt)"/>
<path d="M845 618h30l3 66q0 10-9 10h-18q-9 0-9-10z" fill="url(#wt)"/><path d="M878 640q24 4 26 26" fill="none" stroke="#c9c5c1" stroke-width="5" stroke-linecap="round"/><rect x="849" y="652" width="22" height="34" rx="2" fill="#b3261e"/><path d="M851 654v30" stroke="#ff8d80" stroke-opacity=".7" stroke-width="2"/><circle cx="855" cy="634" r="3" fill="#bbb"/><circle cx="866" cy="634" r="3" fill="#bbb"/>
<rect x="828" y="134" width="64" height="32" rx="8" fill="url(#wt)"/><circle cx="860" cy="150" r="22" fill="url(#cap)"/><circle cx="860" cy="150" r="8" fill="#55504e"/></svg>`;
export const ARM_SHADOW = `<svg viewBox="0 0 1000 800" aria-hidden="true"><g fill="none" stroke="#000" stroke-linecap="round"><path stroke-opacity=".16" stroke-width="24" d="M860 90V640"/><path stroke-opacity=".28" stroke-width="12" d="M860 90V640"/><path stroke-opacity=".18" stroke-width="44" d="M860 640v28"/><path stroke-opacity=".28" stroke-width="30" d="M860 640v32M860 72v18"/></g></svg>`;
export const BASE = `<svg viewBox="0 0 1000 800" aria-hidden="true"><defs><radialGradient id="b1" cx=".38" cy=".3"><stop offset="0" stop-color="#8d8886"/><stop offset=".55" stop-color="#3a3635"/><stop offset="1" stop-color="#141212"/></radialGradient><radialGradient id="kn" cx=".35" cy=".28"><stop offset="0" stop-color="#fff"/><stop offset=".5" stop-color="#aaa5a1"/><stop offset="1" stop-color="#55504d"/></radialGradient></defs>
<g fill="#000" fill-opacity=".34"><circle cx="871" cy="164" r="78"/><circle cx="937" cy="724" r="29"/><circle cx="849" cy="727" r="20"/></g><circle cx="860" cy="150" r="74" fill="url(#b1)"/><circle cx="860" cy="150" r="73" fill="none" stroke="#fff" stroke-opacity=".25" stroke-width="2"/><circle cx="860" cy="150" r="50" fill="#1b1918" stroke="#000" stroke-width="2"/>
<circle cx="930" cy="715" r="27" fill="url(#kn)"/><circle cx="930" cy="715" r="19" fill="none" stroke="#000" stroke-opacity=".22" stroke-width="2"/><path d="M930 692v13" stroke="#333" stroke-width="4" stroke-linecap="round"/><circle cx="845" cy="722" r="16" fill="#191716"/><circle class="led" cx="845" cy="722" r="6" fill="#5a1712"/></svg>`;
