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
// Wraps another player and takes over for SoundCloud songs. There are two SoundCloud players, so a new link
// can be looked through while a song from another one keeps playing.
export function createSoundCloudEngine(host, { onState, onProblem, onEnded }, base) {
  const decks = []; let act = null, on = false, t = null, at0 = 0, last = { paused: true, pos: 0, dur: 0, at: Date.now() }, nudge;
  const here = () => Math.min(last.dur || Infinity, last.pos + (last.paused ? 0 : Date.now() - last.at));
  const tell = x => { last = { ...last, pos: here(), ...x, at: Date.now() }; if (on && t) onState({ uris: [t.uri], name: t.title, track: t, paused: last.paused, pos: last.pos, dur: last.dur }); };
  const ask = (d, f) => new Promise(r => { const c = setTimeout(() => r(null), 5000); d.w[f](v => { clearTimeout(c); r(v); }); });
  const use = d => { act = d; decks.forEach(x => { x.frame.classList.toggle('off', x !== d); }); };
  async function fill(d, url) {
    const opts = { auto_play: false, show_artwork: true, show_user: true, hide_related: true, show_comments: false, show_reposts: false, show_teaser: false, visual: false, buying: false, sharing: false, download: false, color: '5a1622' };
    if (!window.SC?.Widget) await script('https://w.soundcloud.com/player/api.js');
    const target = await expand(url); d.loaded = '';
    await new Promise((ok, no) => {
      const c = setTimeout(() => no(new Error('SoundCloud took too long. Try that link again.')), 15000), done = () => { clearTimeout(c); ok(); };
      if (d.w) return d.w.load(target, { ...opts, callback: done });
      const frame = d.frame = document.createElement('iframe'); frame.allow = 'autoplay; encrypted-media'; frame.title = 'SoundCloud player';
      frame.src = 'https://w.soundcloud.com/player/?' + new URLSearchParams({ url: target, ...opts }); host.append(frame); decks.push(d);
      const w = d.w = window.SC.Widget(frame), E = window.SC.Widget.Events, live = () => on && act === d;
      w.bind(E.READY, done);
      w.bind(E.PLAY, async () => {
        if (!live()) return w.pause(); // It moves on to its own next song by itself.
        clearTimeout(nudge);
        const [n, s, len] = await Promise.all([ask(d, 'getCurrentSoundIndex'), ask(d, 'getCurrentSound'), ask(d, 'getDuration')]);
        if (!live()) return;
        if (n != null && d.count > 1 && n !== t.n) {
          if (Date.now() - at0 < 2500) return w.skip(t.n); // Its own step got in after ours.
          t = toTrack(s || {}, n, d.loaded); // Someone picked another song in SoundCloud's own player.
        } else if (s?.title) Object.assign(t, toTrack(s, t.n, t.set));
        tell({ paused: false, dur: len || t.dur || 0 });
      });
      w.bind(E.PAUSE, () => { if (live()) tell({ paused: true }); });
      w.bind(E.PLAY_PROGRESS, e => { if (live()) last = { ...last, paused: false, pos: e.currentPosition, at: Date.now() }; });
      w.bind(E.FINISH, () => { if (live()) onEnded(); });
      w.bind(E.ERROR, () => { if (live()) onProblem('SoundCloud won’t let that song play here.', 'song'); });
    });
    d.loaded = url;
  }
  const spare = () => decks.find(d => d !== act) || {};
  return {
    async open(url) {
      let d = decks.find(x => x.loaded === url);
      if (!d) { d = on || !act ? spare() : act; await fill(d, url); if (!act) use(d); else d.frame.classList.toggle('off', d !== act); }
      let s = await ask(d, 'getSounds');
      if (s?.some(x => !x.title)) { await new Promise(r => setTimeout(r, 1200)); s = await ask(d, 'getSounds') || s; }
      if (!s?.length) { d.loaded = ''; throw new Error(url.startsWith('https://on.') ? 'That short link didn’t open. Open the song at soundcloud.com in your browser and copy the address from there.' : 'Nothing playable was found at that link. It may be private.'); }
      d.count = s.length;
      const tracks = s.map((x, n) => toTrack(x, n, url)), one = tracks.length === 1;
      remember(url, one ? tracks[0].title : /\/sets\//.test(url) ? `${tracks[0].artist} playlist` : tracks[0].artist);
      return { tracks, next: null };
    },
    unlock() { if (!on) base.unlock(); },
    async play(l, k, p = 0) {
      const next = l[k];
      if (!next.sc) { if (on) { on = false; act?.w.pause(); } clearTimeout(nudge); return base.play(l, k, p); }
      base.pause(); on = true; t = next; last = { paused: true, pos: p, dur: t.dur, at: Date.now() };
      let d = decks.find(x => x.loaded === t.set);
      if (d !== act) act?.w.pause();
      if (!d) { d = spare(); await fill(d, t.set); d.count = (await ask(d, 'getSounds'))?.length || 1; if (t !== next || !on) return; }
      use(d); at0 = Date.now();
      if (d.count > 1) d.w.skip(t.n); else if (!p) d.w.seekTo(0);
      d.w.play(); if (p) d.w.seekTo(p);
      clearTimeout(nudge); nudge = setTimeout(() => { if (on && last.paused) onProblem('Tap the play button on the SoundCloud player below to start the sound.', 'gesture'); }, 2500);
    },
    async pause() { if (on) { clearTimeout(nudge); act?.w.pause(); tell({ paused: true }); } else return base.pause(); },
    async resume() { if (on) act?.w.play(); else return base.resume(); },
    async seek(ms) { if (on) { act?.w.seekTo(ms); tell({ pos: ms }); } else return base.seek(ms); },
    position: () => on ? here() : base.position(),
    get state() { return on ? last : base.state; },
    destroy() { clearTimeout(nudge); if (on) act?.w.pause(); on = false; base.destroy(); decks.forEach(d => d.frame.remove()); },
  };
}
