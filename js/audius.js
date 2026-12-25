// Free full songs from Audius, an open service for independent artists. No key or account needed.
import { createDemoEngine } from './demo.js';
const API = 'https://api.audius.co/v1', APP = 'app_name=Spindle';
const MOODS = {
  Energizing: 'drive', Upbeat: 'disco', Excited: 'disco', Rowdy: 'disco', Empowering: 'drive', Cool: 'drive', Fiery: 'ember', Aggressive: 'ember', Defiant: 'ember', Gritty: 'ember',
  Melancholy: 'rain', Yearning: 'rain', Sentimental: 'rain', Brooding: 'smoke', Sensual: 'smoke', Serious: 'smoke', Sophisticated: 'smoke', Romantic: 'coast', Easygoing: 'coast', Tender: 'meadow', Peaceful: 'aurora', Stirring: 'aurora',
};
function toTrack(t) {
  if (!t?.id || !t.title || t.is_streamable === false || t.is_stream_gated || t.access?.stream === false) return null;
  const art = t.artwork?.['480x480'] || t.artwork?.['150x150'] || '';
  return {
    web: true, uri: 'audius:' + t.id, id: t.id, title: t.title, artist: t.user?.name || '', album: '', year: '', dur: (t.duration || 0) * 1000,
    art: art.startsWith('https://') ? art : '', mood: MOODS[t.mood], link: 'https://audius.co' + (t.permalink || ''),
  };
}
async function get(path) {
  let r; try { r = await fetch(`${API}${path}${path.includes('?') ? '&' : '?'}${APP}`); } catch { throw new Error('Couldn’t reach the music service. Check your connection and try again.'); }
  if (!r.ok) throw new Error(r.status === 429 ? 'Too many searches at once. Wait a moment and try again.' : 'The music service had a problem. Try again in a moment.');
  return ((await r.json()).data || []).map(toTrack).filter(Boolean);
}
const PAGE = 30;
export async function search(q, offset = 0) {
  const tracks = await get(`/tracks/search?query=${encodeURIComponent(q)}&limit=${PAGE}&offset=${offset}`);
  return { tracks, next: tracks.length >= PAGE / 2 ? { audius: q, offset: offset + PAGE } : null };
}
export const trending = async () => ({ tracks: (await get('/tracks/trending?time=week')).slice(0, 60), next: null });

export function createAudioEngine({ onState, onProblem }) {
  const samples = createDemoEngine({ onState }), a = new Audio(); let web = false, list = [], i = 0;
  a.preload = 'auto';
  const t = () => list[i], dur = () => (isFinite(a.duration) && a.duration > 0 ? a.duration * 1000 : t()?.dur || 0);
  const tell = () => web && t() && onState({ uris: [t().uri], name: t().title, paused: a.paused, pos: a.currentTime * 1000, dur: dur() });
  const go = pos => {
    a.src = `${API}/tracks/${encodeURIComponent(t().id)}/stream?${APP}`; if (pos) a.currentTime = pos / 1000;
    return a.play().catch(e => { if (e.name === 'NotAllowedError') onProblem('Tap play to start the sound.', 'gesture'); });
  };
  for (const e of ['play', 'playing', 'pause', 'seeked', 'durationchange']) a.addEventListener(e, tell);
  a.addEventListener('ended', () => { if (list[i + 1]) { i++; go(0); } });
  a.addEventListener('error', () => { if (web && a.getAttribute('src')) onProblem('That song wouldn’t load. Try another one.', 'song'); });
  return {
    unlock() { if (!web) samples.unlock(); },
    async play(l, k, p = 0) { web = !!l[k].web; if (!web) { a.pause(); return samples.play(l, k, p); } samples.pause(); list = l; i = k; return go(p); },
    async pause() { if (web) a.pause(); else return samples.pause(); },
    async resume() { if (web) await a.play(); else return samples.resume(); },
    async seek(ms) { if (web) a.currentTime = ms / 1000; else return samples.seek(ms); },
    position: () => web ? a.currentTime * 1000 : samples.position(),
    get state() { return web ? { paused: a.paused, dur: dur() } : samples.state; },
    destroy() { a.pause(); a.removeAttribute('src'); samples.destroy(); },
  };
}
