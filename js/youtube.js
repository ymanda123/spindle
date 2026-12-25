// Finds and plays a song's music video. The video plays with its own sound,
// so Spotify is paused while it runs; the two are never layered.
import { store } from './spotify.js';
export const key = () => store.get('spindle.youtubeKey') || window.SPINDLE_CONFIG?.youtubeKey || '';
const MONTH = 30 * 864e5;
const cache = store.get('spindle.videos') || {};
const save = () => store.set('spindle.videos', cache);

export function parseLink(s) {
  s = s.trim();
  if (/^[\w-]{11}$/.test(s)) return s;
  try {
    const u = new URL(s), h = u.hostname.replace(/^(www|m|music)\./, '');
    const id = h === 'youtu.be' ? u.pathname.slice(1) : h === 'youtube.com' ? (u.searchParams.get('v') || u.pathname.match(/^\/(?:embed|shorts|live)\/([\w-]{11})/)?.[1]) : null;
    return /^[\w-]{11}$/.test(id || '') ? id : null;
  } catch { return null; }
}
export function choose(track, id) { cache[track.uri] = { ids: id ? [id] : [], mine: true, at: Date.now() }; save(); }
export function forget(track) { delete cache[track.uri]; save(); }
export const known = track => {
  const c = cache[track.uri];
  return c && (c.mine || Date.now() - c.at < MONTH) ? c.ids : null;
};
export function drop(track, id) { const c = cache[track.uri]; if (c) { c.ids = c.ids.filter(x => x !== id); save(); } }

const plain = s => s.normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/&amp;/g, '&').replace(/&#39;|&quot;|['’"]/g, '').replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
export const baseTitle = t => t.replace(/\s*[([][^)\]]*(feat|ft\.|with|remaster|version|edit|mono|stereo)[^)\]]*[)\]]/gi, '').replace(/\s+-\s+.*(remaster|version|edit|mix|mono|live).*$/i, '').trim() || t;

// Higher is better; null means "not this song's video".
export function score(track, item) {
  const title = plain(item.title), chan = plain(item.channel), song = plain(baseTitle(track.title)), who = plain(track.artist.split(',')[0]);
  if (!` ${title} `.includes(` ${song} `)) return null;
  if (!`${title} ${chan}`.replace(/ /g, '').includes(who.replace(/ /g, ''))) return null;
  const has = w => ` ${title} `.includes(` ${w} `) && !` ${song} `.includes(` ${w} `);
  if (['lyrics', 'lyric', 'audio', 'cover', 'reaction', 'karaoke', 'live', 'instrumental', 'slowed', 'sped up', 'tutorial', 'visualizer', 'visualiser'].some(has)) return null;
  return (has('official') ? 2 : 0) + (has('video') ? 3 : 0) + (chan.includes('vevo') ? 2 : 0) + (chan.replace(/ /g, '').includes(who.replace(/ /g, '')) ? 2 : 0);
}
export async function find(track) {
  const have = known(track);
  if (have) return have;
  if (!key() || track.demo) return [];
  const r = await fetch('https://www.googleapis.com/youtube/v3/search?' + new URLSearchParams({
    part: 'snippet', type: 'video', videoEmbeddable: 'true', maxResults: 8, key: key(),
    q: `${track.artist.split(',')[0]} ${baseTitle(track.title)} official music video`,
  }));
  const j = await r.json().catch(() => ({}));
  if (!r.ok) {
    const why = j.error?.errors?.[0]?.reason || '';
    throw new Error(/quota|rateLimit/i.test(why) || r.status === 429 ? 'YouTube’s 100 free searches for today are used up, so new songs get visuals until tomorrow.' : `YouTube search failed: ${j.error?.message || r.status}`);
  }
  const ids = (j.items || []).map(i => ({ id: i.id.videoId, s: score(track, { title: i.snippet.title, channel: i.snippet.channelTitle }) }))
    .filter(x => x.s !== null && x.s >= 3).sort((a, b) => b.s - a.s).slice(0, 3).map(x => x.id);
  cache[track.uri] = { ids, at: Date.now() }; save();
  return ids;
}

// ---------- YouTube as a music source of its own ----------
const text = s => new DOMParser().parseFromString(s, 'text/html').documentElement.textContent;
export function toTrack(id, title, artist) {
  return { yt: true, uri: 'yt:' + id, id, title, artist, album: '', year: '', dur: 0, art: `https://i.ytimg.com/vi/${id}/hqdefault.jpg`, link: `https://www.youtube.com/watch?v=${id}` };
}
export async function search(q, page = '') {
  const r = await fetch('https://www.googleapis.com/youtube/v3/search?' + new URLSearchParams({
    part: 'snippet', type: 'video', videoCategoryId: '10', videoEmbeddable: 'true', maxResults: 25, q, key: key(), ...(page && { pageToken: page }),
  }));
  const j = await r.json().catch(() => ({}));
  if (!r.ok) {
    const why = j.error?.errors?.[0]?.reason || '';
    throw new Error(/quota|rateLimit/i.test(why) || r.status === 429 ? 'YouTube’s 100 free searches for today are used up. You can still paste links.'
      : /key/i.test(why + (j.error?.message || '')) ? 'YouTube didn’t accept that key. Check it in Settings.' : `YouTube search failed: ${j.error?.message || r.status}`);
  }
  const tracks = (j.items || []).filter(i => i.id?.videoId).map(i => toTrack(i.id.videoId, text(i.snippet.title), text(i.snippet.channelTitle).replace(/ - Topic$/, '').replace(/VEVO$/, '')));
  return { tracks, next: j.nextPageToken ? { q, page: j.nextPageToken } : null };
}
// The last 60 songs played from YouTube, kept in this browser.
const saved = () => (store.get('spindle.ytlist') || []).filter(t => /^[\w-]{11}$/.test(t.id));
export const shelf = () => saved().map(t => toTrack(t.id, t.title, t.artist));
export function keep(t) { store.set('spindle.ytlist', [{ id: t.id, title: t.title, artist: t.artist }, ...saved().filter(x => x.id !== t.id)].slice(0, 60)); }

let apiReady;
const loadApi = () => apiReady ||= new Promise((ok, no) => {
  window.onYouTubeIframeAPIReady = () => ok(window.YT);
  const s = document.createElement('script');
  s.src = 'https://www.youtube.com/iframe_api';
  s.onerror = () => { apiReady = null; no(new Error('YouTube was blocked from loading.')); };
  document.head.append(s);
});
export function createVideo(host, { onState, onEnd, onError, onBlocked }) {
  let p, current;
  return {
    async load(id) {
      const YT = await loadApi();
      current = id;
      this.stop(true);
      const slot = document.createElement('div');
      host.replaceChildren(slot);
      const mine = p = new YT.Player(slot, {
        videoId: id, width: '100%', height: '100%',
        playerVars: { autoplay: 1, playsinline: 1, rel: 0, origin: location.origin },
        events: {
          onReady: () => mine === p && mine.playVideo(),
          onStateChange: e => { if (mine !== p) return; e.data === 0 ? onEnd() : onState(e.data === 1 || e.data === 3); },
          onError: e => mine === p && onError(current, e.data),
          onAutoplayBlocked: () => mine === p && onBlocked(),
        },
      });
    },
    toggle() { p?.getPlayerState?.() === 1 ? p.pauseVideo() : p?.playVideo?.(); },
    seek(ms) { p?.seekTo?.(ms / 1000, true); },
    get info() { return p?.getVideoData?.() || {}; },
    get pos() { return (p?.getCurrentTime?.() || 0) * 1000; },
    get dur() { return (p?.getDuration?.() || 0) * 1000; },
    stop(keep) { const old = p; p = null; try { old?.destroy(); } catch {} if (!keep) host.replaceChildren(); },
  };
}
