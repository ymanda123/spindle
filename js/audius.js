// Free full songs from Audius, an open service for independent artists. No key or account needed.
import { createDemoEngine } from './demo.js';
const API = 'https://api.audius.co/v1', APP = 'app_name=Spindle';
const MOODS = {
  Energizing: 'drive', Upbeat: 'disco', Excited: 'disco', Rowdy: 'disco', Empowering: 'drive', Cool: 'drive', Fiery: 'ember', Aggressive: 'ember', Defiant: 'ember', Gritty: 'ember',
  Melancholy: 'rain', Yearning: 'rain', Sentimental: 'rain', Brooding: 'smoke', Sensual: 'smoke', Serious: 'smoke', Sophisticated: 'smoke', Romantic: 'coast', Easygoing: 'coast', Tender: 'meadow', Peaceful: 'aurora', Stirring: 'aurora',
};
// The artist's own label, listeners' flags, and AI tool names in the title, tags or description. An unlabelled AI song can still slip through.
const AI = /\b(a\.i\.|suno(v\d)?|udio|ai[\s_-]?(generated|music|song|cover|vocals?|made|assisted|artist|remix)|(made|created|generated|written) (with|by|using) ai|artificial intelligence)\b/i;
const isAi = t => !!(t.is_ai_generated || t.is_ai_labeled || t.ai_attribution_user_id) || AI.test([t.title, t.description, t.user?.name].join(' ')) || (t.tags || '').split(',').some(x => /^(ai|aimusic|aisong|suno|sunoai|udio)$/i.test(x.trim()));
const MIX = /\b(re-?mix(es|ed)?|(mini|year|mega)?mix(es|tape|ed)?|bootleg|flip|(re-?|v\.?i\.?p\.? )edit|mash-?up|(live|dj) set|radio #?\d+|cover|rework|chopped|type beat|\w+[’']s take)\b/i;
const isMix = t => t.duration > 720 || !!t.remix_of?.tracks?.length || MIX.test(t.title.replace(/\b(original|extended) mix\b/ig, ''));
function toTrack(t) {
  if (!t?.id || !t.title || t.is_streamable === false || t.is_stream_gated || t.access?.stream === false || isAi(t)) return null;
  const art = t.artwork?.['480x480'] || t.artwork?.['150x150'] || '';
  return {
    web: true, mix: isMix(t), uri: 'audius:' + t.id, id: t.id, title: t.title, artist: t.user?.name || '', album: '', year: '', dur: (t.duration || 0) * 1000,
    art: art.startsWith('https://') ? art : '', arts: (art.startsWith('https://') && t.artwork.mirrors || []).filter(m => /^https:\/\/[\w.-]+$/.test(m)).map(m => m + new URL(art).pathname), mood: MOODS[t.mood], link: 'https://audius.co' + (t.permalink || ''),
  };
}
async function get(path) {
  let r; try { r = await fetch(`${API}${path}${path.includes('?') ? '&' : '?'}${APP}`); } catch { throw new Error('Couldn’t reach the music service. Check your connection and try again.'); }
  if (!r.ok) throw new Error(r.status === 429 ? 'Too many searches at once. Wait a moment and try again.' : 'The music service had a problem. Try again in a moment.');
  const raw = (await r.json()).data || [];
  return { full: raw.length, tracks: raw.map(toTrack).filter(Boolean) };
}
const PAGE = 50;
// `mix` picks one side: mixes, remixes and covers, or everything else.
export async function search(q, mix = false, offset = 0) {
  let tracks = [], full = PAGE;
  for (let n = 0; n < 3 && tracks.length < 12 && full >= PAGE; n++, offset += PAGE) {
    const r = await get(`/tracks/search?query=${encodeURIComponent(q)}&limit=${PAGE}&offset=${offset}`);
    full = r.full; tracks = tracks.concat(r.tracks.filter(t => t.mix === mix));
  }
  return { tracks, next: full >= PAGE ? { audius: q, mix, offset } : null };
}
export async function trending(mix = false) {
  const sets = await Promise.all(['week', 'month'].map(t => get(`/tracks/trending?limit=100&time=${t}`)));
  const ids = new Set();
  return { tracks: sets.flatMap(r => r.tracks).filter(t => t.mix === mix && !ids.has(t.id) && ids.add(t.id)).slice(0, 60), next: null };
}

// iPhones shut the sound off when a song plays to its very end with the phone locked, and won't let the next one start.
// So there the song is set to loop, and the jump back to its start is taken as the end.
const IOS = /iP(hone|ad|od)/.test(navigator.userAgent) || (/Mac/.test(navigator.platform) && navigator.maxTouchPoints > 1);
// onEnded() asks the app to play what's next; peek() says what that will be, so it can be fetched ahead.
export function createAudioEngine({ onState, onProblem, onEnded, peek }) {
  const samples = createDemoEngine({ onState, onEnded }), a = new Audio(); let web = false, now = null, was = 0, mine = false, ahead = null, blob = '';
  a.preload = 'auto'; a.loop = IOS;
  const dur = () => (isFinite(a.duration) && a.duration > 0 ? a.duration * 1000 : now?.dur || 0);
  const tell = () => web && now && onState({ uris: [now.uri], name: now.title, paused: a.paused, pos: a.currentTime * 1000, dur: dur() });
  const url = t => `${API}/tracks/${encodeURIComponent(t.id)}/stream?${APP}`;
  const drop = () => { ahead?.stop.abort(); if (ahead?.src) URL.revokeObjectURL(ahead.src); ahead = null; };
  const jump = s => { mine = true; was = s; a.currentTime = s; };
  // The next song is fetched during the last 40 seconds, so a locked phone has no gap to fall asleep in.
  function prime() {
    const n = peek?.(); if (ahead && ahead.uri === n?.uri) return; drop();
    if (!n?.web || n.uri === now.uri || n.dur > 12 * 60e3) return;
    const me = ahead = { uri: n.uri, src: '', stop: new AbortController() };
    fetch(url(n), { signal: me.stop.signal }).then(r => r.ok ? r.blob() : null).then(b => { if (b && ahead === me) me.src = URL.createObjectURL(b); }).catch(() => {});
  }
  function go(pos) {
    if (blob) URL.revokeObjectURL(blob); blob = '';
    if (ahead?.uri === now.uri && ahead.src) { blob = ahead.src; ahead = null; } else drop();
    was = 0; a.src = blob || url(now); if (pos) jump(pos / 1000);
    return a.play().catch(e => { if (e.name === 'NotAllowedError') onProblem('Tap play to start the sound.', 'gesture'); });
  }
  for (const e of ['play', 'playing', 'pause', 'seeked', 'durationchange']) a.addEventListener(e, tell);
  a.addEventListener('timeupdate', () => { if (!web || a.seeking) return; was = a.currentTime; if (dur() / 1000 - was < 40) prime(); });
  a.addEventListener('seeking', () => { const end = !mine && a.loop && was > 1 && dur() / 1000 - was < 3 && a.currentTime < 1; mine = false; if (end && web) { was = 0; a.pause(); onEnded(); } });
  a.addEventListener('ended', () => { if (web) onEnded(); });
  a.addEventListener('error', () => { if (web && a.getAttribute('src')) onProblem('That song wouldn’t load.', 'song'); });
  return {
    unlock() { if (!web) samples.unlock(); },
    async play(l, k, p = 0) { web = !!l[k].web; if (!web) { a.pause(); return samples.play(l, k, p); } samples.pause(); now = l[k]; return go(p); },
    async pause() { if (web) a.pause(); else return samples.pause(); },
    async resume() { if (web) await a.play(); else return samples.resume(); },
    async seek(ms) { if (web) jump(ms / 1000); else return samples.seek(ms); },
    position: () => web ? a.currentTime * 1000 : samples.position(),
    get state() { return web ? { paused: a.paused, dur: dur() } : samples.state; },
    destroy() { a.pause(); a.removeAttribute('src'); drop(); samples.destroy(); },
  };
}
