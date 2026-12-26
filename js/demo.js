// Eight invented records with their own generated music, so the app works before Spotify is connected.
const cover = (bg, body) => 'data:image/svg+xml,' + encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 300" width="300" height="300"><rect width="300" height="300" fill="${bg}"/>${body}</svg>`);
const rays = (n, c) => Array.from({ length: n }, (_, i) => `<path d="M150 190L${150 + 400 * Math.cos(i * 6.283 / n)} ${190 + 400 * Math.sin(i * 6.283 / n)}L${150 + 400 * Math.cos((i + .5) * 6.283 / n)} ${190 + 400 * Math.sin((i + .5) * 6.283 / n)}Z" fill="${c}"/>`).join('');
const rows = [
  ['Harbour lights', 'Mara Quill', 'Slow ferry', '2021', 'coast', 84, 'triangle', [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]], 'soft',
    cover('#f58a4b', `<circle cx="150" cy="150" r="66" fill="#ffe3a3"/><rect y="170" width="300" height="130" fill="#17636b"/><path d="M0 205q38-18 75 0t75 0 75 0 75 0v95H0z" fill="#0f4650"/><path d="M95 176h110l-22 30h-68z" fill="#fff3dc"/><path d="M147 90h6v86h-6z" fill="#fff3dc"/><path d="M157 96l44 70h-44z" fill="#d9402f"/>`)],
  ['Night bus home', 'Oslo Tenant', 'Window seat', '2019', 'rain', 72, 'sine', [[50, 57, 60, 65], [55, 59, 62, 65], [48, 55, 59, 64], [45, 52, 55, 60]], 'lofi',
    cover('#24365e', `<rect x="34" y="70" width="232" height="150" rx="22" fill="#e8b23f"/><rect x="52" y="90" width="58" height="60" rx="6" fill="#ffe9b0"/><rect x="121" y="90" width="58" height="60" rx="6" fill="#24365e"/><rect x="190" y="90" width="58" height="60" rx="6" fill="#ffe9b0"/><circle cx="86" cy="222" r="24" fill="#101a30"/><circle cx="214" cy="222" r="24" fill="#101a30"/><circle cx="150" cy="116" r="12" fill="#e98f7c"/><path d="M130 150a20 20 0 0 1 40 0z" fill="#e98f7c"/>`)],
  ['Turbo sunset', 'Vanta Coupe', 'Coast mode', '1986', 'drive', 112, 'sawtooth', [[45, 52, 57], [41, 48, 53], [48, 55, 60], [43, 50, 55]], 'four',
    cover('#e23a6e', `<circle cx="150" cy="140" r="86" fill="#ffc64a"/>${[128, 150, 172, 194].map((y, i) => `<rect y="${y}" width="300" height="${5 + i * 3}" fill="#e23a6e"/>`).join('')}<path d="M0 226h300v74H0z" fill="#3a1650"/><path d="M60 236l28-28h108l36 28 22 6v20H44v-18z" fill="#fff"/><circle cx="92" cy="264" r="14" fill="#1b0a28"/><circle cx="212" cy="264" r="14" fill="#1b0a28"/>`)],
  ['Velvet static', 'Juno Farrow', 'Smoke signals', '2023', 'smoke', 68, 'triangle', [[48, 51, 55, 58], [44, 48, 51, 55], [41, 44, 48, 51], [43, 47, 50, 53]], 'trap',
    cover('#5a1f3d', `<path d="M150 300C40 240 250 190 140 130S190 50 150 0h60c30 60-90 90 0 150s-60 110 10 150z" fill="#f0a6a0"/><path d="M110 300c-60-70 90-110 20-170S140 40 100 0H70c30 60-50 90 0 150s-60 90-10 150z" fill="#c24a5d"/>`)],
  ['Mirrorball math', 'The Even Odds', 'Count me in', '1979', 'disco', 120, 'square', [[52, 55, 59], [57, 60, 64], [50, 54, 57], [55, 59, 62]], 'four',
    cover('#2f49d1', `${rays(14, '#4d69f0')}<circle cx="150" cy="150" r="78" fill="#dfe6ff"/>${[0, 1, 2, 3, 4].map(i => `<ellipse cx="150" cy="150" rx="${8 + i * 17}" ry="78" fill="none" stroke="#2f49d1" stroke-width="3"/>`).join('')}${[-50, -25, 0, 25, 50].map(d => `<path d="M60 ${150 + d}h180" stroke="#2f49d1" stroke-width="3"/>`).join('')}<circle cx="150" cy="150" r="93" fill="none" stroke="#2f49d1" stroke-width="30"/><path d="M147 0h6v72h-6z" fill="#dfe6ff"/>`)],
  ['Ember parade', 'Iron Orchard', 'Kiln', '2008', 'ember', 138, 'sawtooth', [[40, 47, 52], [43, 50, 55], [38, 45, 50], [36, 43, 48]], 'rock',
    cover('#1d1412', `<path d="M150 20c20 70 90 100 80 180a80 80 0 0 1-160 4c-4-50 40-60 36-110 22 14 30 34 30 54 20-30 24-80 14-128z" fill="#ee4b22"/><path d="M152 150c10 34 40 44 36 78a38 38 0 0 1-76 0c0-26 22-32 22-54 10 6 14 14 14 24 6-12 8-30 4-48z" fill="#ffc23d"/>`)],
  ['Glass planetarium', 'Ada Lumen', 'Low orbit', '2015', 'aurora', 60, 'sine', [[48, 55, 62, 64], [45, 52, 59, 64], [41, 48, 55, 60], [43, 50, 57, 62]], 'none',
    cover('#0d3b45', `<circle cx="150" cy="150" r="72" fill="#9fe3cf"/><circle cx="126" cy="130" r="72" fill="#0d3b45" opacity=".28"/><ellipse cx="150" cy="150" rx="130" ry="32" fill="none" stroke="#f7e9c0" stroke-width="9" transform="rotate(-18 150 150)"/><path d="M80 134a72 72 0 0 1 140-4l-140 44z" fill="#9fe3cf"/>${[[40, 50], [250, 60], [220, 250], [60, 240], [180, 34], [270, 200]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="4" fill="#f7e9c0"/>`).join('')}`)],
  ['Orchard road', 'Wren & Daughters', 'Second picking', '1972', 'meadow', 96, 'triangle', [[55, 59, 62], [48, 52, 55], [50, 54, 57], [55, 59, 62]], 'soft',
    cover('#f2d43d', `<path d="M0 190q75-50 150-10t150-10v130H0z" fill="#4c8a3a"/><path d="M0 240q90-40 170 0t130-6v66H0z" fill="#2e6330"/><path d="M144 130h12v90h-12z" fill="#6b3d1f"/><circle cx="150" cy="104" r="56" fill="#3b7a33"/>${[[126, 92], [166, 78], [176, 118], [142, 128]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="10" fill="#e2412b"/>`).join('')}`)],
];
export const tracks = rows.map(([title, artist, album, year, mood, bpm, wave, chords, beat, art], i) =>
  ({ demo: true, uri: `demo:${i}`, id: `demo${i}`, title, artist, album, year, mood, dur: 90000, art, song: { bpm, wave, chords, beat } }));

const hz = n => 440 * 2 ** ((n - 69) / 12);
export function createDemoEngine({ onState, onEnded }) {
  let ctx, out, noise, timer, list = [], idx = 0, step = 0, nextAt = 0, startAt = 0, offset = 0, paused = true;
  const cur = () => list[idx];
  const pos = () => paused || !ctx ? offset : Math.max(0, offset + (ctx.currentTime - startAt) * 1000);
  const report = () => onState({ uris: [cur()?.uri], name: cur()?.title, paused, pos: pos(), dur: cur()?.dur || 0, at: Date.now() });
  function unlock() {
    if (!ctx) {
      ctx = new (window.AudioContext || window.webkitAudioContext)();
      const b = noise = ctx.createBuffer(1, ctx.sampleRate / 2, ctx.sampleRate), d = b.getChannelData(0);
      for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    }
    ctx.resume();
  }
  function tone(f, t, len, vol, type, cut) {
    const o = ctx.createOscillator(), g = ctx.createGain(), l = ctx.createBiquadFilter();
    o.type = type; o.frequency.value = f; l.frequency.value = cut;
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + .02); g.gain.exponentialRampToValueAtTime(.0008, t + len);
    o.connect(l).connect(g).connect(out); o.start(t); o.stop(t + len + .05);
  }
  function kick(t) {
    const o = ctx.createOscillator(), g = ctx.createGain();
    o.frequency.setValueAtTime(130, t); o.frequency.exponentialRampToValueAtTime(42, t + .14);
    g.gain.setValueAtTime(.5, t); g.gain.exponentialRampToValueAtTime(.001, t + .28);
    o.connect(g).connect(out); o.start(t); o.stop(t + .3);
  }
  function hiss(t, len, vol, cut) {
    const s = ctx.createBufferSource(), g = ctx.createGain(), f = ctx.createBiquadFilter();
    s.buffer = noise; f.type = 'highpass'; f.frequency.value = cut;
    g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.001, t + len);
    s.connect(f).connect(g).connect(out); s.start(t); s.stop(t + len);
  }
  function schedule() {
    if (pos() >= cur().dur) { if (onEnded) { offset = cur().dur; paused = true; halt(); onEnded(); } else { idx = (idx + 1) % list.length; start(0); } return; }
    const { bpm, wave, chords, beat } = cur().song, len = 60 / bpm / 4;
    while (nextAt < ctx.currentTime + .25) {
      const s = step % 16, c = chords[(step >> 4) % chords.length], t = Math.max(nextAt, ctx.currentTime);
      if (s === 0) c.forEach(n => tone(hz(n + 12), t, len * 17, .055, wave, 1100));
      if (s % 4 === 0 || (beat === 'four' && s % 2 === 0)) tone(hz(c[0] - 12), t, len * 3, .2, 'triangle', 500);
      if (beat !== 'none' || s % 4 === 0) if ([0, 3, 6, 8, 11, 14].includes(s)) tone(hz(c[(step * 5 + (step >> 5)) % c.length] + 24), t, len * 5, .05, wave === 'square' ? 'triangle' : wave, 2400);
      if (beat === 'four' && s % 4 === 0 || beat === 'rock' && [0, 6, 8].includes(s) || beat === 'lofi' && [0, 7, 10].includes(s) || beat === 'trap' && [0, 10].includes(s) || beat === 'soft' && s % 8 === 0) kick(t);
      if (beat !== 'none' && beat !== 'soft' && (s === 4 || s === 12)) hiss(t, .16, .14, 1400);
      if (beat !== 'none' && (s % 2 === 0 || beat === 'trap')) hiss(t, .035, .035, 7000);
      nextAt += len; step++;
    }
  }
  function halt() { clearInterval(timer); if (out) { const o = out; o.gain.setTargetAtTime(0, ctx.currentTime, .03); setTimeout(() => o.disconnect(), 250); out = null; } }
  function start(ms) {
    halt();
    out = ctx.createGain(); out.gain.value = .85; out.connect(ctx.destination);
    offset = ms; startAt = ctx.currentTime + .05; nextAt = startAt; paused = false;
    step = Math.floor(ms / 1000 / (60 / cur().song.bpm / 4));
    timer = setInterval(schedule, 60); schedule(); report();
  }
  return {
    unlock,
    async play(l, i, p = 0) { unlock(); list = l; idx = i; start(p); },
    async pause() { offset = pos(); paused = true; if (ctx) halt(); report(); },
    async resume() { if (cur()) { unlock(); start(offset); } },
    async seek(ms) { offset = ms; paused ? report() : start(ms); },
    position: pos, get state() { return { paused, dur: cur()?.dur || 0 }; },
    destroy() { if (ctx) { halt(); ctx.close(); ctx = null; } },
  };
}
