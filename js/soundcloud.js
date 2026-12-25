// SoundCloud through its official embedded player, which stays on screen while it plays.
// Searching SoundCloud by name needs a paid SoundCloud plan and a secret key, so songs come in by link:
// a song, a playlist, or a whole profile.
import { store } from './spotify.js';
const SITE = /^(www\.|m\.)?soundcloud\.com$/;
export function parseLink(s) {
  s = (s.match(/https?:\/\/\S+/) || [s.trim()])[0];
  if (/^((www|m|on)\.)?soundcloud\.com\//i.test(s)) s = 'https://' + s;
  try {
    const u = new URL(s), path = u.pathname.replace(/\/+$/, '');
    if (u.hostname === 'on.soundcloud.com' && path.length > 1) return 'https://on.soundcloud.com' + path;
    if (!SITE.test(u.hostname) || path.length < 2) return null;
    const secret = u.searchParams.get('secret_token');
    return 'https://soundcloud.com' + path + (secret ? '?secret_token=' + encodeURIComponent(secret) : '');
  } catch { return null; }
}
const script = src => new Promise((ok, no) => { const s = document.createElement('script'); s.src = src; s.onload = () => { s.remove(); ok(); }; s.onerror = () => { s.remove(); no(new Error('SoundCloud couldn’t be reached. A content blocker may be the cause.')); }; document.head.append(s); });
// The phone app shares short links; SoundCloud's own lookup turns them into full ones.
async function expand(url) {
  if (!url.startsWith('https://on.')) return url;
  let got; const name = 'spindleSc' + Date.now(); window[name] = j => { got = j; };
  try { await Promise.race([script(`https://soundcloud.com/oembed?format=js&callback=${name}&url=${encodeURIComponent(url)}`), new Promise(r => setTimeout(r, 6000))]); } catch {}
  delete window[name];
  try {
    const src = new DOMParser().parseFromString(got.html, 'text/html').querySelector('iframe').getAttribute('src'), full = new URL(new URL(src).searchParams.get('url'));
    if (/^(api\.)?soundcloud\.com$/.test(full.hostname)) return full.href;
  } catch {}
  return url;
}
const saved = () => (store.get('spindle.soundcloud') || []).filter(x => typeof x?.url === 'string' && parseLink(x.url));
export const shelf = saved;
function remember(url, name) { store.set('spindle.soundcloud', [{ url, name }, ...saved().filter(x => x.url !== url)].slice(0, 20)); }
export const forget = url => store.set('spindle.soundcloud', saved().filter(x => x.url !== url));

function toTrack(s, n, set) {
  const art = (s.artwork_url || s.user?.avatar_url || '').replace('-large.', '-t500x500.');
  return {
    sc: true, uri: 'sc:' + s.id, id: s.id, title: s.title || `Song ${n + 1}`, artist: s.user?.username || 'SoundCloud', album: '', year: '', dur: s.full_duration || s.duration || 0,
    art: art.startsWith('https://') ? art : '', genre: s.genre || '', link: /^https:\/\/soundcloud\.com\//.test(s.permalink_url || '') ? s.permalink_url : 'https://soundcloud.com', set, n,
  };
}
// Wraps another player and takes over for SoundCloud songs.
export function createSoundCloudEngine(host, { onState, onProblem }, base) {
  let w, frame, on = false, loaded = '', list = [], i = 0, last = { paused: true, pos: 0, dur: 0, at: Date.now() }, nudge;
  const cur = () => list[i];
  const here = () => Math.min(last.dur || Infinity, last.pos + (last.paused ? 0 : Date.now() - last.at));
  const tell = x => { last = { ...last, pos: here(), ...x, at: Date.now() }; if (on && cur()) onState({ uris: [cur().uri], name: cur().title, paused: last.paused, pos: last.pos, dur: last.dur }); };
  const ask = f => new Promise(r => { const t = setTimeout(() => r(null), 5000); w[f](v => { clearTimeout(t); r(v); }); });
  async function widget(url) {
    const opts = { auto_play: false, show_artwork: true, show_user: true, hide_related: true, show_comments: false, show_reposts: false, show_teaser: false, visual: false, buying: false, sharing: false, download: false, color: '5a1622' };
    if (!window.SC?.Widget) await script('https://w.soundcloud.com/player/api.js');
    const target = await expand(url);
    await new Promise((ok, no) => {
      const t = setTimeout(() => no(new Error('SoundCloud took too long. Try that link again.')), 15000), done = () => { clearTimeout(t); ok(); };
      if (w) return w.load(target, { ...opts, callback: done });
      frame = document.createElement('iframe'); frame.allow = 'autoplay; encrypted-media'; frame.title = 'SoundCloud player';
      frame.src = 'https://w.soundcloud.com/player/?' + new URLSearchParams({ url: target, ...opts }); host.append(frame);
      w = window.SC.Widget(frame); const E = window.SC.Widget.Events;
      w.bind(E.READY, done);
      w.bind(E.PLAY, async () => {
        clearTimeout(nudge); if (!on) return;
        const [n, s, d] = await Promise.all([ask('getCurrentSoundIndex'), ask('getCurrentSound'), ask('getDuration')]);
        if (n != null && list[n]) i = n;
        if (s?.title && cur()) Object.assign(cur(), toTrack(s, i, cur().set));
        tell({ paused: false, dur: d || cur()?.dur || 0 });
      });
      w.bind(E.PAUSE, () => tell({ paused: true }));
      w.bind(E.PLAY_PROGRESS, e => { last = { ...last, paused: false, pos: e.currentPosition, at: Date.now() }; });
      w.bind(E.ERROR, () => { if (on) onProblem('SoundCloud won’t let that song play here. Try another one.', 'song'); });
    });
    loaded = url;
  }
  return {
    async open(url) {
      if (on) { w?.pause(); on = false; }
      await widget(url);
      let s = await ask('getSounds');
      if (s?.some(x => !x.title)) { await new Promise(r => setTimeout(r, 1200)); s = await ask('getSounds') || s; }
      if (!s?.length) { loaded = ''; throw new Error(url.startsWith('https://on.') ? 'That short link didn’t open. Open the song at soundcloud.com in your browser and copy the address from there.' : 'Nothing playable was found at that link. It may be private.'); }
      const tracks = s.map((x, n) => toTrack(x, n, url)), one = tracks.length === 1;
      remember(url, one ? tracks[0].title : /\/sets\//.test(url) ? `${tracks[0].artist} playlist` : tracks[0].artist);
      return { tracks, next: null };
    },
    unlock() { if (!on) base.unlock(); },
    async play(l, k, p = 0) {
      if (!l[k].sc) { if (on) w?.pause(); on = false; return base.play(l, k, p); }
      base.pause(); on = true; list = l; i = k; last = { paused: true, pos: 0, dur: l[k].dur, at: Date.now() };
      if (loaded !== l[k].set) await widget(l[k].set);
      if (l.length > 1) w.skip(l[k].n); else if (!p) w.seekTo(0);
      w.play();
      clearTimeout(nudge); nudge = setTimeout(() => { if (on && last.paused) onProblem('Tap the play button on the SoundCloud player below to start the sound.', 'gesture'); }, 2500);
    },
    async pause() { if (on) { clearTimeout(nudge); w?.pause(); tell({ paused: true }); } else return base.pause(); },
    async resume() { if (on) w.play(); else return base.resume(); },
    async seek(ms) { if (on) { w.seekTo(ms); tell({ pos: ms }); } else return base.seek(ms); },
    position: () => on ? here() : base.position(),
    get state() { return on ? last : base.state; },
    destroy() { clearTimeout(nudge); if (on) w?.pause(); on = false; base.destroy(); },
  };
}
