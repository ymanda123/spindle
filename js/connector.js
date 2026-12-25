// Inside Claude the app reaches Spotify through the viewer's own Claude connector:
// it can search and see what is playing, while the sound comes from the Spotify app.
import { createDemoEngine } from './demo.js';
import { SCENES, sceneFromWords } from './mood.js';

let mcp;
export async function open() {
  if (!mcp) mcp = await window.claude?.use?.('mcp').catch(() => null);
  return !!mcp;
}
async function call(tool, input) {
  try {
    const r = await mcp.callTool('Spotify', tool, input);
    let p = r.payload;
    if (typeof p === 'string') try { p = JSON.parse(p); } catch {}
    return p;
  } catch (e) {
    const signIn = ['needs_reauth', 'server_not_connected', 'server_not_found', 'consent_required'].includes(e.code) || /sign in|authenticat|unauthori[sz]ed/i.test(e.message || '');
    throw Object.assign(new Error(
      signIn ? 'Spotify needs you to sign in again. In Claude, open Settings, then Connectors, and reconnect Spotify.'
        : ['approval_required', 'not_granted', 'cancelled'].includes(e.code) ? 'Claude needs your OK to use Spotify here. Try again and tap Allow.'
        : e.code === 'rate_limited' ? 'That was a lot of searches. Try again in a minute.'
        : 'Spotify didn’t answer that. Try again in a moment.'), { signIn, code: e.code });
  }
}

const hash = s => [...s].reduce((h, c) => (h * 31 + c.charCodeAt(0)) >>> 0, 7);
const byTempo = (bpm, h) => { const s = !bpm ? Object.keys(SCENES) : bpm > 126 ? ['drive', 'ember', 'disco'] : bpm > 104 ? ['disco', 'drive', 'coast'] : bpm > 88 ? ['coast', 'meadow', 'smoke'] : ['smoke', 'rain', 'aurora']; return s[h % s.length]; };
const INKS = {
  drive: ['#e23a6e', '#ffc64a', '#3a1650'], rain: ['#2c4474', '#e8b860', '#131d36'], coast: ['#f0864c', '#1c7078', '#ffe5b0'], smoke: ['#6b2848', '#efa79c', '#2a1020'],
  ember: ['#d8431f', '#ffc23d', '#24130f'], aurora: ['#0f4d57', '#8fe0c8', '#f4e6bb'], disco: ['#3450d4', '#e4e9ff', '#f26fa5'], meadow: ['#eecb3a', '#3f7d35', '#7a4522'],
};
const xml = s => s.replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
// Covers can't load in this frame, so each song gets a plain sleeve with its own name on it.
function sleeve(title, artist, mood, h) {
  const [a, b, c] = INKS[mood], words = title.replace(/\s*[([].*$/, '').split(/\s+/), lines = [''];
  for (const w of words) (lines.at(-1) + ' ' + w).length > 11 && lines.at(-1) ? lines.push(w) : lines[lines.length - 1] = (lines.at(-1) + ' ' + w).trim();
  const show = lines.slice(0, 4), size = Math.min(46, 400 / Math.max(6, ...show.map(l => l.length))), dark = ['coast', 'meadow'].includes(mood), ink = dark ? '#1d1210' : '#fff';
  const art = [
    `<circle cx="${190 + h % 60}" cy="212" r="120" fill="${b}"/><circle cx="${190 + h % 60}" cy="212" r="62" fill="${c}"/>`,
    `<path d="M0 300V${150 + h % 50}L300 ${90 + h % 60}V300z" fill="${b}"/><path d="M0 300V${225 + h % 30}L300 ${180 + h % 40}V300z" fill="${c}"/>`,
    `<path d="M0 190q75-60 150 0t150 0v110H0z" fill="${b}"/><path d="M0 240q75-60 150 0t150 0v60H0z" fill="${c}"/>`,
    `<rect x="150" y="130" width="150" height="170" fill="${b}"/><circle cx="150" cy="215" r="85" fill="${c}"/>`,
  ][h % 4];
  return 'data:image/svg+xml,' + encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 300" width="300" height="300"><rect width="300" height="300" fill="${a}"/>${art}<g fill="${ink}" font-family="Avenir Next,Futura,Segoe UI,sans-serif"><g font-weight="800" font-size="${size}">${show.map((l, i) => `<text x="18" y="${20 + size * (i + .8)}">${xml(l)}</text>`).join('')}</g><text x="18" y="${40 + size * (show.length + .35)}" font-size="16" font-weight="600">${xml(artist.slice(0, 32))}</text></g></svg>`);
}
export function toTrack(e) {
  if (!/^spotify:track:\w+$/.test(e?.uri || '') || !e.name) return null;
  const id = e.uri.split(':')[2], title = String(e.name), artist = (e.creators || e.artists || []).map(c => c.name || c).join(', '), h = hash(e.uri);
  const mood = sceneFromWords(title) || byTempo(e.bpm, h);
  return { comp: true, uri: e.uri, id, title, artist, album: e.parent?.name || e.album?.name || '', year: '', mood, dur: Number(e.playback?.duration_ms || e.duration_ms) || 0, art: sleeve(title, artist, mood, h), link: `https://open.spotify.com/track/${id}` };
}
export async function search(prompt) {
  const p = await call('search', { prompt: prompt.slice(0, 900), language: navigator.language || 'en-US', limit: 20 }), seen = new Set();
  const tracks = (p?.entities || []).map(toTrack).filter(t => t && !seen.has(t.uri) && seen.add(t.uri));
  return { tracks, next: null, hidden: (p?.explanations || []).reduce((n, x) => n + (/LICENS/.test(x.code) ? x.affected_count || 0 : 0), 0) };
}
// The song playing in Spotify right now, or null.
export async function nowPlaying() {
  const p = await call('get_currently_playing', {});
  let track = null, pos, playing;
  (function walk(o, d) {
    if (!o || typeof o !== 'object' || d > 6) return;
    if (!track) track = toTrack(o);
    for (const k in o) {
      if (/^(progress|position)(_?ms)?$/i.test(k) && pos == null && !isNaN(+o[k])) pos = +o[k];
      if (/^is_?playing$/i.test(k)) playing = !!o[k];
      if (/^is_?paused$/i.test(k)) playing = !o[k];
      walk(o[k], d + 1);
    }
  })(p, 0);
  return track && { track, pos: pos || 0, playing: playing !== false };
}
// Same shape as the other players. Sample records make sound here; Spotify songs are timed only.
export function createCompanionEngine({ onState }) {
  const samples = createDemoEngine({ onState }); let comp = false, t, pos = 0, at = 0, paused = true;
  const here = () => Math.min(t?.dur || Infinity, pos + (paused ? 0 : Date.now() - at));
  const tell = () => onState({ uris: [t.uri], name: t.title, paused, pos: here(), dur: t.dur });
  return {
    unlock() { samples.unlock(); },
    async play(l, i, p = 0) { comp = !!l[i].comp; if (!comp) return samples.play(l, i, p); await samples.pause(); t = l[i]; pos = p; at = Date.now(); paused = true; tell(); },
    clock(p, going) { if (!t) return; pos = p; at = Date.now(); paused = !going; tell(); },
    async pause() { if (!comp) return samples.pause(); pos = here(); paused = true; },
    async resume() { if (!comp) return samples.resume(); at = Date.now(); paused = false; },
    async seek(ms) { if (!comp) return samples.seek(ms); },
    position: () => comp ? here() : samples.position(),
    get state() { return comp ? { paused, dur: t?.dur || 0 } : samples.state; },
    destroy() { samples.destroy(); },
  };
}
