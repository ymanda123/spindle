// The figure editor: sliders, molding by touch, a reference picture beside the figure, and added objects.
import { FIGURES, loadFigure, openSheet, figureRenderer, changesFor, saved, getFile, MINE } from './figure.js';
import { GROUPS, KEYS, COLORS, missing, read, split, bend, face, mark, mirror, customize } from './shape.js';
const $ = i => document.getElementById(i), cv = $('c'), store = { get: k => { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } }, set: (k, v) => { try { v == null ? localStorage.removeItem(k) : localStorage.setItem(k, JSON.stringify(v)); return true; } catch { return false; } } };
const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), DRAFT = 'spindle.draft.', PIC = 'spindle.picture.';
let fig, base, cur, R, set = {}, marks = [], sum = null, lines = '', past = [], yaw = 0, pitch = .08, zoom = 1, aim = 'face', lift = 0, tool = 'turn', placing = false, dirty = true, gone = null;
const TEST = new URLSearchParams(location.search).has('test'), files = {}, blank = () => Object.fromEntries(KEYS.map(k => [k, 0]));
const say = t => { $('said').textContent = t; };

// ---------- text ----------
const text = () => [KEYS.filter(k => set[k]).map(k => `${k}=${set[k]}`).join(' '), ...marks.map(m => m.join(' ')), lines.trim()].filter(Boolean).join('\n');
const block = () => `FIGURE ${fig.id}\n${text()}\n`;
const snap = () => { past.push(JSON.stringify([set, marks, lines])); if (past.length > 80) past.shift(); $('undo').disabled = false; };
let later; const draft = () => { clearTimeout(later); const id = fig.id; later = setTimeout(() => store.set(DRAFT + id, text()), 300); $('code').value = block(); };
const total = () => { sum = marks.length ? new Float32Array(base.n * 3) : null; for (const m of marks) mark(R, m, sum); };
function take(t) { const q = read(t); set = { ...blank(), ...q.set }; marks = q.marks; lines = t.split('\n').filter(l => /^\s*add\b/i.test(l)).map(l => l.trim()).join('\n'); return q.errors.filter(e => !/^add/i.test(e.text)); }

// ---------- the figure's shape ----------
let moved, busy = false, again = false;
function reshape(done) { // sliders and molding: only the corners move
  moved = bend(base, { set, marks, sum }, R); const p = cur.p; for (let i = 0; i < moved.length; i++) p[i] = clamp(moved[i] * 1e4, -32767, 32767);
  cur.tint = [set.skinLight / 100, set.skinWarm / 100]; if (done) face(base, moved, R, cur.nor); draw.moved(cur); dirty = true;
}
async function rebuild() { // objects changed: a new mesh
  if (busy) { again = true; return; } busy = true; const f = fig, own = read(lines), spec = { set: { ...set }, marks, sum, add: own.add };
  try {
    const e = await customize(base, spec, { getFile: async n => files[n] || getFile(n) }); if (f !== fig) return; e.sheet = null; await openSheet(e); if (f !== fig) return;
    cur = e; moved = bend(base, { set, marks, sum }, R); reshape(true); $('errs').replaceChildren(...[...own.errors, ...spec.trouble].map(q => Object.assign(document.createElement('li'), { textContent: `Line ${q.line + 1}: ${q.why}.` })));
  } catch (e) { console.error(e); } finally { busy = false; if (again) { again = false; await rebuild(); } }
}

// ---------- the panels ----------
const TABS = [['face', 'Face'], ['body', 'Body'], ['mold', 'Mold'], ['things', 'Objects'], ['save', 'Save']];
$('tabs').innerHTML = TABS.map(([k, n]) => `<button role="tab" id="t-${k}" aria-controls="${k}" data-k="${k}">${n}</button>`).join('');
function tab(k) { for (const [q] of TABS) { $(q).hidden = q !== k; $('t-' + q).setAttribute('aria-selected', String(q === k)); } if (k === 'face' || k === 'body') look(k); if (k !== 'mold') hand('turn'); else if (tool === 'turn') hand('pull'); if (k !== 'things') place(false); if (k === 'save') $('code').value = block(); }
$('tabs').onclick = e => { const b = e.target.closest('button'); if (b) tab(b.dataset.k); };
for (const p of ['face', 'body']) $(p).innerHTML = GROUPS[p].map(([h, l]) => `<section><h2>${h}</h2>${l.map(([k, n, a, b]) => `<div class="s" data-s="${k}"><label for="${k}">${n}</label><output id="${k}-o" for="${k}">0</output><input type="range" id="${k}" min="-100" max="100" value="0"><small>${a}</small><small>${b}</small></div>`).join('')}</section>`).join('');
function show() { for (const k of KEYS) { $(k).value = set[k]; $(k + '-o').textContent = (set[k] > 0 ? '+' : '') + set[k]; } if ($('lines').value !== lines) $('lines').value = lines; $('undo').disabled = !past.length; $('smooth').disabled = !marks.length; draft(); }
let held = null, due = false;
for (const k of KEYS) { const e = $(k); e.oninput = () => { if (held !== k) { snap(); held = k; } set[k] = +e.value; $(k + '-o').textContent = (set[k] > 0 ? '+' : '') + set[k]; if (!due) { due = true; requestAnimationFrame(() => { due = false; reshape(); }); } }; e.onchange = () => { held = null; draft(); requestAnimationFrame(() => reshape(true)); }; }
$('undo').onclick = () => { if (!past.length) return; const had = lines; [set, marks, lines] = JSON.parse(past.pop()); held = null; total(); show(); had === lines ? reshape(true) : rebuild(); };
$('smooth').onclick = () => { snap(); marks = []; total(); show(); reshape(true); };

// ---------- molding ----------
const HOW = { turn: 'Drag to turn the figure.', pull: 'Touch a spot and drag it where you want it, like soft clay. Drag again to go further.', puff: 'Touch and hold a spot. It swells until you let go.', press: 'Touch and hold a spot. It sinks in until you let go.' };
function hand(t) { tool = t; document.querySelectorAll('[data-t]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.t === t))); $('how').textContent = HOW[t]; cv.style.cursor = t === 'turn' ? 'grab' : 'crosshair'; }
$('tools').onclick = e => { const b = e.target.closest('button'); if (b) hand(b.dataset.t); };
const radius = () => +(.4 * 1.0202 ** +$('rad').value).toFixed(1); // .4 to 22 steps
const ring = () => { $('rad-o').textContent = radius(); }; $('rad').oninput = ring;

// ---------- objects ----------
const START = { Ball: 'ball at 0 {y} {z} size 6 color red shiny', Box: 'box at 0 {y} {z} size 8 6 4 color blue', Tube: 'tube at 0 {y} {z} size 3 12 color silver metal', Cone: 'cone at 0 {y} {z} size 6 8 color yellow', Ring: 'ring at 0 {y} {z} size 8 thick 0.8 color gold metal', Rope: 'rope {rope} thick 0.8 color gold metal', 'Round shape': 'spin 0 0 6 0 7 9 6.4 9 5.4 1 0 1 at 0 {y} {z} color white shiny' };
$('names').textContent = Object.keys(COLORS).filter(c => c !== 'gray').join(', ');
$('starts').innerHTML = Object.keys(START).map(k => `<button class="b" data-a="${k}">${k}</button>`).join('');
const depth = () => { const j = R.at(0, -1.6, .2), h = R.at(0, 1.2, 0); return { y: Math.round(j[1] * 75), z: Math.round((hit({ o: [0, j[1] * .75, 3], d: [0, 0, -1] })?.now[2] ?? j[2]) * 100 + 3), w: Math.round(R.k * 8), n: Math.round(j[1] * 100), top: Math.round(h[1] * 100) }; };
$('starts').onclick = e => { const b = e.target.closest('button'); if (!b) return; snap(); const q = depth(), l = 'ADD ' + START[b.dataset.a].replace('{y}', q.y).replace('{z}', q.z).replace('{rope}', `${-q.w} ${q.n} ${q.z - 6} 0 ${q.y} ${q.z} ${q.w} ${q.n} ${q.z - 6}`); lines = (lines.trim() ? lines.trim() + '\n' : '') + l; show(); const t = $('lines'); t.setSelectionRange(t.value.length, t.value.length); caret = lines.split('\n').length - 1; look('body'); rebuild(); };
let typing, before = null, caret = 0; const where = () => { const t = $('lines'); caret = t.value.slice(0, t.selectionStart).split('\n').length - 1; };
$('lines').addEventListener('keyup', where); $('lines').addEventListener('click', where);
$('lines').oninput = () => { if (before === null) { before = 1; snap(); } where(); lines = $('lines').value; draft(); clearTimeout(typing); typing = setTimeout(() => { before = null; rebuild(); }, 450); };
function place(on) { placing = on; $('put').setAttribute('aria-pressed', String(on)); $('spot').textContent = on ? (lines.trim() ? `Touch the figure to place line ${line() + 1}.` : 'Tap a shape first, then touch the figure.') : ''; }
const line = () => { const l = lines.split('\n'); return l[caret]?.trim() ? caret : l.length - 1; };
$('put').onclick = () => place(!placing);
$('glb').onchange = async e => { const f = e.target.files[0]; if (!f) return; const n = 'objects/' + f.name.replace(/[^\w.-]+/g, '-'); files[n] = await f.arrayBuffer(); e.target.value = ''; snap(); const q = depth(); lines = (lines.trim() ? lines.trim() + '\n' : '') + `ADD file ${n} at 0 ${q.y} ${q.z} size 20`; caret = lines.split('\n').length - 1; show(); rebuild(); $('spot').textContent = `This is only a preview until ${n.slice(8)} is in the app's objects folder. The steps are below.`; };

// ---------- your picture ----------
let pic = null; // { src, x, y, s }: x and y are shares of the pane
function lay() {
  const on = !!pic; $('mine').hidden = !on; $('pair').classList.toggle('two', on); $('picX').hidden = $('over').hidden = !on; $('picT').textContent = on ? 'Change picture' : 'Add your picture'; $('lay').hidden = !on || !+$('lap').value;
  if (!on) return; const w = $('mine').clientWidth, h = $('mine').clientHeight; for (const i of [$('ref'), $('lay')]) { if (i.src !== pic.src) i.src = pic.src; if (!i.naturalWidth) { i.onload = lay; continue; } const s = Math.min(w / i.naturalWidth, h / i.naturalHeight) * pic.s; i.style.transform = `translate(${w / 2 + pic.x * w - i.naturalWidth * s / 2}px,${h / 2 + pic.y * h - i.naturalHeight * s / 2}px) scale(${s})`; } $('lay').style.opacity = $('lap').value / 100;
}
const keepPic = () => { if (!store.set(PIC + fig.id, pic)) console.warn('The picture is too big to remember'); };
$('pic').onchange = async e => { const f = e.target.files[0]; if (!f) return; e.target.value = ''; const im = new Image(), u = URL.createObjectURL(f); im.src = u; try { await im.decode(); } catch { say('That picture could not be opened.'); return; } const s = Math.min(1, 1400 / Math.max(im.width, im.height)), c = document.createElement('canvas'); c.width = im.width * s; c.height = im.height * s; c.getContext('2d').drawImage(im, 0, 0, c.width, c.height); URL.revokeObjectURL(u); pic = { src: c.toDataURL('image/jpeg', .85), x: 0, y: 0, s: 1 }; keepPic(); lay(); dirty = true; };
$('picX').onclick = () => { pic = null; store.set(PIC + fig.id, null); lay(); dirty = true; }; $('lap').oninput = lay;
{ const m = $('mine'), P = new Map(); let t; const up = e => { P.delete(e.pointerId); if (pic) keepPic(); };
  m.onpointerdown = e => { P.set(e.pointerId, [e.clientX, e.clientY]); m.setPointerCapture(e.pointerId); }; m.onpointerup = m.onpointercancel = up;
  m.onpointermove = e => { const o = P.get(e.pointerId); if (!o || !pic) return; const a = [...P.values()], far = q => Math.hypot(q[0][0] - q[1][0], q[0][1] - q[1][1]), was = a.length > 1 ? far(a) : 0; pic.x += (e.clientX - o[0]) / m.clientWidth / a.length; pic.y += (e.clientY - o[1]) / m.clientHeight / a.length; P.set(e.pointerId, [e.clientX, e.clientY]); if (was) pic.s = clamp(pic.s * far([...P.values()]) / was, .3, 12); clearTimeout(t); lay(); };
  m.addEventListener('wheel', e => { e.preventDefault(); if (pic) { pic.s = clamp(pic.s * Math.exp(-e.deltaY * .0015), .3, 12); lay(); clearTimeout(t); t = setTimeout(keepPic, 400); } }, { passive: false }); }

// ---------- saving ----------
const copy = async (t, ok) => { try { await navigator.clipboard.writeText(t); say(ok); return true; } catch { $('code').value = t; $('code').focus(); $('code').select(); say('Copying was blocked. The text below is selected, so copy it from there.'); } };
$('keep').onclick = () => { const s = saved(); s[fig.id] = text(); const lost = Object.keys(files).filter(f => lines.includes(f)); say(store.set(MINE, s) ? `Saved. ${fig.name} has your changes in Spindle on this device.${lost.length ? ' Upload ' + lost.map(f => f.slice(8)).join(', ') + ' to the objects folder too, or it stays invisible there.' : ''}` : 'This browser would not save it. Copy your code instead.'); };
$('drop').onclick = async () => { const s = saved(); delete s[fig.id]; store.set(MINE, s); say(`Removed. Spindle on this device shows ${fig.name} without what you saved here. Your work in the editor is still open.`); };
$('copy').onclick = () => { $('code').value = block(); copy(block(), 'Copied. Paste it in the chat.'); };
$('all').onclick = async () => { let f = ''; try { const r = await fetch('my-figures.txt', { cache: 'no-store' }); if (r.ok) f = await r.text(); else throw 0; } catch { say('The file in the app could not be read. Check your connection and try again.'); return; } const head = f.split(/\r?\n/).filter(l => l.trim()[0] === '#').join('\n'), own = split(f); if (text()) own[fig.id] = text() + '\n'; else delete own[fig.id]; copy(`${head}\n\n${Object.entries(own).map(([k, v]) => `FIGURE ${k}\n${v.trim()}\n`).join('\n')}`, 'Copied the whole file. Now open it on GitHub and paste.'); };
$('zero').onclick = () => { snap(); set = blank(); marks = []; lines = ''; total(); show(); rebuild(); say('Back to the start. Undo brings your changes back.'); };
$('code').onchange = () => {
  const t = $('code').value; if (/^\s*drake\s/i.test(t)) { say('That code is from the older Drake editor and is already part of Drake. Start here from how he looks now.'); $('code').value = block(); return; }
  const parts = split(t), ids = Object.keys(parts), id = ids.find(i => i === fig.id) || ids[0]; if (id && id !== fig.id) { if (!FIGURES.some(f => f.id === id)) { say(`There is no figure called ${id}.`); return; } store.set(DRAFT + id, parts[id]); $('who').value = id; open(id); return; }
  snap(); const bad = take(id ? parts[id] : t); total(); show(); rebuild(); say(bad.length ? `Loaded, but I couldn't read: ${bad[0].text}` : 'Code loaded.');
};

// ---------- drawing ----------
const gl = cv.getContext('webgl2', { antialias: true, alpha: false }) || cv.getContext('webgl', { antialias: true, alpha: false }); let W = 0, H = 0, V, eye = [0, 0, 9], cam = null;
const draw = gl && figureRenderer(gl, () => { gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, W, H); });
const LIGHT = (v => v.map(a => a / Math.hypot(...v)))([.52, .80, .72]), sizeOf = () => 1.6 * (fig.size || 1) * .6;
const look = k => { aim = k; zoom = 1; lift = 0; dirty = true; };
const spin = p => { const c = Math.cos(yaw), s = Math.sin(yaw), z = sizeOf(); return [z * (c * p[0] + s * p[2]), z * p[1], z * (c * p[2] - s * p[0])]; };
function camera() {
  const z = sizeOf(), g = 1 + .35 * (set.size || 0) / 100, tall = cur.tall / 1.04, f = aim === 'face' ? R.at(0, .1, .1).map(v => v * g) : [0, tall * .5, 0], half = (aim === 'face' ? Math.hypot(...R.HY) * 1.75 * g : tall * .56) * z / zoom, T = spin(f); T[1] += lift * half; if (aim !== 'face') T[0] = T[2] = 0;
  const asp = W / H, need = half / Math.min(1, asp * (aim === 'face' ? 1.15 : 1.25)), tan = .16, far = need / tan, cp = Math.cos(pitch), sp = Math.sin(pitch); eye = [T[0], T[1] + far * sp, T[2] + far * cp];
  const x = [1, 0, 0], y = [0, cp, -sp], w = [0, sp, cp], n = Math.max(.05, far - 3), F = far + 4, d = a => -(a[0] * eye[0] + a[1] * eye[1] + a[2] * eye[2]), a = 1 / (tan * asp), b = 1 / tan, e = (F + n) / (n - F), q = 2 * F * n / (n - F);
  const view = [x, y, w]; V = new Float32Array(16); for (let c = 0; c < 4; c++) { const r = view.map(v => c < 3 ? v[c] : d(v)); V[c * 4] = r[0] * a; V[c * 4 + 1] = r[1] * b; V[c * 4 + 2] = r[2] * e + (c === 3 ? q : 0); V[c * 4 + 3] = -r[2]; } cam = { x, y, w, tan, asp, need };
}
function frame() {
  requestAnimationFrame(frame); if (!cur || !gl) return; const D = Math.min(2, devicePixelRatio || 1), w = Math.round($('stage').clientWidth * D), h = Math.round($('stage').clientHeight * D); if (!w || !h) return; if (w !== W || h !== H) { cv.width = W = w; cv.height = H = h; dirty = true; lay(); } if (!dirty) return; dirty = false;
  camera(); const c = Math.cos(yaw), s = Math.sin(yaw), z = sizeOf(), M = new Float32Array([c * z, 0, -s * z, 0, 0, z, 0, 0, s * z, 0, c * z, 0, 0, 0, 0, 1]), b = fig.beams; gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, W, H); gl.disable(gl.BLEND); gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.clearColor(.125, .082, .102, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  if (!cur.sheet && gone !== cur) { openSheet(cur).then(() => dirty = true, () => {}); }
  const sc = k => v => v * k; draw(cur, M, V, { eye, light: LIGHT, a: b[0].map(sc(.8)), b: b[1].map(sc(.8)), floor: b[2].map(sc(.8)), y: 0, holo: [.2, .8, 1], solid: 1, fade: 1, tall: cur.tall * z, mirror: 0, matte: 0, t: 1, step: 2, lite: false, under() {} }); gone = cur;
}
addEventListener('resize', () => dirty = true);
cv.addEventListener('webglcontextlost', e => { e.preventDefault(); $('stage').append(Object.assign(document.createElement('div'), { id: 'wait', textContent: 'The 3D picture stopped. Reload the page. Your work is kept.' })); });

// ---------- touching the figure ----------
function ray(ev) { const r = cv.getBoundingClientRect(), x = ((ev.clientX - r.left) / r.width * 2 - 1) * cam.tan * cam.asp, y = (1 - (ev.clientY - r.top) / r.height * 2) * cam.tan, d = [0, 1, 2].map(i => cam.x[i] * x + cam.y[i] * y - cam.w[i]); return { o: home(eye), d: home(d) }; }
const home = v => { const c = Math.cos(yaw), s = Math.sin(yaw), z = sizeOf(); return [(c * v[0] - s * v[2]) / z, v[1] / z, (s * v[0] + c * v[2]) / z]; };
function hit({ o, d }) {
  const p = moved, I = base.idx, m = base.m0; let best = 1e9, got = null; const [dx, dy, dz] = d;
  for (let i = 0; i < m; i += 3) {
    const a = I[i] * 3, b = I[i + 1] * 3, c = I[i + 2] * 3, x1 = p[b] - p[a], y1 = p[b + 1] - p[a + 1], z1 = p[b + 2] - p[a + 2], x2 = p[c] - p[a], y2 = p[c + 1] - p[a + 1], z2 = p[c + 2] - p[a + 2], px = dy * z2 - dz * y2, py = dz * x2 - dx * z2, pz = dx * y2 - dy * x2, det = x1 * px + y1 * py + z1 * pz; if (Math.abs(det) < 1e-14) continue;
    const tx = o[0] - p[a], ty = o[1] - p[a + 1], tz = o[2] - p[a + 2], u = (tx * px + ty * py + tz * pz) / det; if (u < 0 || u > 1) continue; const qx = ty * z1 - tz * y1, qy = tz * x1 - tx * z1, qz = tx * y1 - ty * x1, v = (dx * qx + dy * qy + dz * qz) / det; if (v < 0 || u + v > 1) continue; const t = (x2 * qx + y2 * qy + z2 * qz) / det; if (t > 0 && t < best) { best = t; got = [a, b, c, u, v]; }
  }
  if (!got) return null; const [a, b, c, u, v] = got, mix = q => [0, 1, 2].map(j => q[a + j] * (1 - u - v) + q[b + j] * u + q[c + j] * v); return { t: best, now: mix(moved), at: mix(R.base) };
}
const P = new Map(); let act = null;
const f2 = v => +(v * 100).toFixed(2);
function live() { // the stroke under the finger, on top of what was there
  if (!act?.m) return; const o = new Float32Array(act.from); for (const m of act.both ? [act.m, act.both] : [act.m]) mark(R, m, o); const s = sum; sum = o; reshape(); sum = s;
}
function setMark(...v) { const h = act.hit.at, r = radius(); act.m = tool === 'pull' ? ['pull', ...h.map(f2), ...v.map(f2), r] : ['puff', ...h.map(f2), +v[0].toFixed(2), r]; act.both = $('both').checked ? mirror(R, act.m) : null; if (act.both && Math.hypot(...[1, 2, 3].map(i => act.both[i] - act.m[i])) < r * .25) act.both = null; }
cv.onpointerdown = e => {
  if (!cam || !cur) return; cv.setPointerCapture(e.pointerId); P.set(e.pointerId, [e.clientX, e.clientY]); if (P.size > 1) { if (act?.m) { act = null; reshape(); } act = { kind: 'zoom' }; $('brush').hidden = true; return; }
  const got = tool !== 'turn' || placing ? hit(ray(e)) : null;
  if (placing) { if (got && lines.trim()) { const l = lines.split('\n'), i = line(), v = got.now.map(q => Math.round(q * 1000) / 10).join(' '); snap(); l[i] = /\bat(\s+[-+\d.]+){1,3}/i.test(l[i]) ? l[i].replace(/\bat(\s+[-+\d.]+){1,3}/i, 'at ' + v) : l[i].trim() + ' at ' + v; lines = l.join('\n'); show(); rebuild(); $('spot').textContent = `Line ${i + 1} is now at ${v}. Touch again to move it.`; act = { kind: 'none' }; return; } if (got) $('spot').textContent = `That spot is at ${got.now.map(q => Math.round(q * 1000) / 10).join(' ')}. Tap a shape first to place it.`; }
  if (tool === 'turn' || placing || !got) { act = { kind: 'turn' }; return; }
  act = { kind: tool, hit: got, x: e.clientX, y: e.clientY, from: sum || new Float32Array(base.n * 3), m: null };
  const b = $('brush'), k = cv.clientHeight / 2 / cam.tan * sizeOf() / got.t * radius() / 100; b.hidden = false; b.style.cssText = `left:${e.clientX - cv.getBoundingClientRect().left}px;top:${e.clientY - cv.getBoundingClientRect().top}px;width:${k * 2}px;height:${k * 2}px`;
  if (tool !== 'pull') { const me = act, t0 = performance.now(), sg = tool === 'puff' ? 1 : -1; (function swell() { if (act !== me) return; setMark(sg * Math.min(1, (performance.now() - t0) / 2200) * radius() * .7); live(); requestAnimationFrame(swell); })(); }
};
let queued = false;
cv.onpointermove = e => {
  const o = P.get(e.pointerId); if (!o || !act) return; const a = [...P.values()], far = q => Math.hypot(q[0][0] - q[1][0], q[0][1] - q[1][1]), was = a.length > 1 ? far(a) : 0; P.set(e.pointerId, [e.clientX, e.clientY]);
  if (act.kind === 'zoom') { if (was) zoom = clamp(zoom * far([...P.values()]) / was, .5, 9); lift = clamp(lift + (e.clientY - o[1]) / cv.clientHeight, -3, 3); dirty = true; }
  else if (act.kind === 'turn') { yaw += (e.clientX - o[0]) * .01; pitch = clamp(pitch + (e.clientY - o[1]) * .006, -.35, 1.2); dirty = true; }
  else if (act.kind === 'pull') { const k = 2 * cam.tan * act.hit.t / cv.clientHeight / (1 + .35 * set.size / 100), dx = (e.clientX - act.x) * k, dy = -(e.clientY - act.y) * k, v = home([0, 1, 2].map(i => (cam.x[i] * dx + cam.y[i] * dy))).map(q => q * sizeOf()), most = Math.min(1, radius() * .006 / (Math.hypot(...v) || 1)); setMark(...v.map(q => q * most)); if (!queued) { queued = true; requestAnimationFrame(() => { queued = false; live(); }); } }
};
cv.onpointerup = cv.onpointercancel = e => {
  P.delete(e.pointerId); $('brush').hidden = true; const a = act; if (P.size) return; act = null; if (!a?.m) return; const amount = a.m[0] === 'pull' ? Math.hypot(a.m[4], a.m[5], a.m[6]) : Math.abs(a.m[4]); if (amount < .02) { reshape(); return; }
  snap(); marks.push(a.m); if (a.both) marks.push(a.both); total(); show(); reshape(true);
};
cv.addEventListener('wheel', e => { e.preventDefault(); zoom = clamp(zoom * Math.exp(-e.deltaY * .0012), .5, 9); dirty = true; }, { passive: false });
$('views').onclick = e => { const b = e.target.closest('button'); if (!b) return; if (b.dataset.y != null) { yaw = +b.dataset.y; pitch = .08; dirty = true; } if (b.dataset.z) look(b.dataset.z); };

// ---------- choosing a figure ----------
$('who').innerHTML = FIGURES.map(f => `<option value="${f.id}">${f.name.replace(/&/g, '&amp;')}</option>`).join('');
$('who').onchange = () => open($('who').value);
async function open(id) {
  const f = FIGURES.find(q => q.id === id) || FIGURES[0]; fig = f; cur = null; past = []; caret = 0; say(''); $('errs').replaceChildren(); place(false); const w = $('wait') || $('stage').appendChild(Object.assign(document.createElement('div'), { id: 'wait' })); w.textContent = `Loading ${f.name}`; store.set('spindle.editor', f.id); $('who').value = f.id; history.replaceState(null, '', '?id=' + f.id); pic = store.get(PIC + f.id); lay();
  const e = await loadFigure(f, true).wait; if (fig !== f) return; if (!e.data) { w.textContent = 'The figure could not be loaded. Check your connection and reload.'; return; }
  base = e.data; if (base.sheet) { base.width = base.sheet.width; base.sheet.width = base.sheet.height = 0; base.sheet = null; } bend(base, { set: {}, marks: [] }); R = base.rig; const kept = store.get(DRAFT + f.id), t = kept ?? await changesFor(f.id); if (fig !== f) return; take(t); total();
  const no = missing(base); document.querySelectorAll('[data-s]').forEach(q => q.hidden = no.has(q.dataset.s)); document.querySelectorAll('#face section,#body section').forEach(s => s.hidden = [...s.querySelectorAll('.s')].every(q => q.hidden)); moved = bend(base, { set, marks, sum }, R);
  await rebuild(); if (fig !== f) return; look(aim); show(); $('wait')?.remove();
}
if (!gl) $('wait').textContent = 'This browser could not show the 3D figure. Try Safari or Chrome.'; else { ring(); tab('face'); hand('turn'); $('rad').value = 95; ring(); open(new URLSearchParams(location.search).get('id') || store.get('spindle.editor') || 'travis'); requestAnimationFrame(frame); }
if (TEST) self.editor = { get state() { return { set, marks, lines, cur, base, R, moved, W, H }; }, turn(y, p = pitch) { yaw = y; pitch = p; dirty = true; }, look, load(t) { const b = take(t); total(); show(); return rebuild().then(() => b); } };
