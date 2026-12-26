// Spotify sign-in (PKCE, no secret), Web API calls, and playback.
const AUTH = 'https://accounts.spotify.com', API = 'https://api.spotify.com/v1';
const SCOPES = ['streaming', 'user-read-email', 'user-read-private', 'user-read-playback-state',
  'user-modify-playback-state', 'user-library-read', 'playlist-read-private',
  'playlist-read-collaborative', 'user-top-read', 'user-read-recently-played'].join(' ');
const store = {
  get(k) { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } },
  set(k, v) { try { v == null ? localStorage.removeItem(k) : localStorage.setItem(k, JSON.stringify(v)); } catch {} },
};
export { store };

export const clientId = () => store.get('spindle.clientId') || window.SPINDLE_CONFIG?.spotifyClientId || '';
export const redirectUri = () => location.origin + location.pathname.replace(/index\.html$/, '');
export const signedIn = () => !!store.get('spindle.token')?.refresh;
export function signOut() { store.set('spindle.token', null); }

const b64 = buf => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const random = n => b64(crypto.getRandomValues(new Uint8Array(n)));

export async function signIn() {
  const verifier = random(64), state = random(16);
  const challenge = b64(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(verifier)));
  store.set('spindle.pkce', { verifier, state });
  location.assign(`${AUTH}/authorize?` + new URLSearchParams({
    client_id: clientId(), response_type: 'code', redirect_uri: redirectUri(),
    code_challenge_method: 'S256', code_challenge: challenge, state, scope: SCOPES,
  }));
}

// Call once at load. Returns true if this page load finished a sign-in.
export async function finishSignIn() {
  const q = new URLSearchParams(location.search);
  if (!q.has('code') && !q.has('error')) return false;
  const saved = store.get('spindle.pkce');
  store.set('spindle.pkce', null);
  history.replaceState(null, '', location.pathname);
  if (q.has('error')) throw new Error(q.get('error') === 'access_denied' ? 'Spotify sign-in was cancelled.' : `Spotify refused the sign-in (${q.get('error')}).`);
  if (!saved || saved.state !== q.get('state')) throw new Error('That sign-in link had expired. Please connect again.');
  await requestToken({ grant_type: 'authorization_code', code: q.get('code'), redirect_uri: redirectUri(), code_verifier: saved.verifier });
  return true;
}

async function requestToken(body) {
  const r = await fetch(`${AUTH}/api/token`, { method: 'POST', body: new URLSearchParams({ client_id: clientId(), ...body }) });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) {
    // Only a real rejection ends the session; a server hiccup keeps it.
    if (j.error === 'invalid_grant') signOut();
    throw new Error(j.error === 'invalid_grant' ? 'Your Spotify sign-in has expired. Connect again to carry on.' : `Spotify sign-in failed: ${j.error_description || r.status}`);
  }
  const old = store.get('spindle.token');
  store.set('spindle.token', { access: j.access_token, refresh: j.refresh_token || old?.refresh, exp: Date.now() + j.expires_in * 1000 });
  return j.access_token;
}

let refreshing;
export async function token(force) {
  const t = store.get('spindle.token');
  if (!t) throw new Error('Connect Spotify first.');
  if (!force && t.exp - Date.now() > 60e3) return t.access;
  refreshing ||= requestToken({ grant_type: 'refresh_token', refresh_token: t.refresh }).finally(() => { refreshing = null; });
  return refreshing;
}

export async function api(path, { method = 'GET', body } = {}, tries = 0) {
  const r = await fetch(path.startsWith('https://') ? path : API + path, {
    method, headers: { Authorization: `Bearer ${await token()}`, ...(body && { 'Content-Type': 'application/json' }) },
    body: body && JSON.stringify(body),
  });
  if (r.status === 401 && !tries) { await token(true); return api(path, { method, body }, 1); }
  const text = await r.text();
  let j = null; try { j = JSON.parse(text); } catch {}
  if (r.status === 429) {
    const wait = Number(r.headers.get('Retry-After')) || 2;
    if (tries < 2 && wait <= 5) { await new Promise(s => setTimeout(s, wait * 1000)); return api(path, { method, body }, tries + 1); }
    throw Object.assign(new Error('Spotify is limiting requests right now. Try again in a little while.'), { status: 429 });
  }
  if (!r.ok) throw Object.assign(new Error(j?.error?.message || `Spotify error ${r.status}`), { status: r.status, reason: j?.error?.reason });
  return j;
}

// ---------- library ----------
export function toTrack(t) {
  if (!t || typeof t !== 'object' || t.type === 'episode' || !t.uri || t.is_local) return null;
  const imgs = t.album?.images || [];
  return {
    uri: t.uri, id: t.id, title: t.name, artist: t.artists.map(a => a.name).join(', '), artistId: t.artists[0]?.id,
    album: t.album?.name || '', year: (t.album?.release_date || '').slice(0, 4), dur: t.duration_ms,
    art: (imgs.find(i => i.width <= 640) || imgs[0])?.url || '',
    link: t.external_urls?.spotify || `https://open.spotify.com/track/${t.id}`,
  };
}
// Playlist rows moved from `track` to `item`; `track` may now be just `true`.
const row = r => toTrack([r?.item, r?.track, r].find(x => x && typeof x === 'object' && x.uri));
const page = j => ({ tracks: (j.items || []).map(row).filter(Boolean), next: j.next || null });

export const sources = {
  liked: () => api('/me/tracks?limit=50').then(page),
  recent: async () => {
    const p = page(await api('/me/player/recently-played?limit=50')), seen = new Set();
    return { tracks: p.tracks.filter(t => !seen.has(t.uri) && seen.add(t.uri)), next: null };
  },
  top: () => api('/me/top/tracks?limit=50').then(page),
  playlist: id => api(`/playlists/${id}/items?limit=50`).then(page),
  // Personal apps may ask for at most 10 search results at a time.
  search: q => api(`/search?type=track&limit=10&q=${encodeURIComponent(q)}`).then(j => page(j.tracks)),
  more: url => api(url).then(j => page(j.tracks || j)),
};
export async function playlists() {
  const me = await api('/me');
  let url = '/me/playlists?limit=50', out = [];
  while (url && out.length < 200) { const j = await api(url); out.push(...j.items.filter(Boolean)); url = j.next; }
  // Spotify only returns the songs of playlists you own or co-edit.
  return out.filter(p => p.owner?.id === me.id || p.collaborative).map(p => ({ id: p.id, name: p.name }));
}
const genreCache = new Map();
export async function genres(artistId) {
  if (!artistId) return [];
  if (!genreCache.has(artistId)) genreCache.set(artistId, api(`/artists/${artistId}`).then(a => a.genres || []).catch(() => []));
  return genreCache.get(artistId);
}
export const devices = () => api('/me/player/devices').then(j => j.devices.filter(d => d.id && !d.is_restricted));

// ---------- playback ----------
// onState({uris, name, paused, pos, dur}), onProblem(message, kind)
export function createSpotifyEngine({ onState, onProblem, onEnded }) {
  let player, localId, remote = null, poll, ready, readyResolve, sent = [], stale = false, order = 0, chain = Promise.resolve();
  ready = new Promise(r => { readyResolve = r; });
  let last = { paused: true, pos: 0, dur: 0, at: Date.now() };

  // Spotify stops at 0:00 once the songs it was given run out.
  function report(s) {
    const over = s.paused && s.pos < 50 && !last.paused && last.dur > 5000 && last.dur - (last.pos + Date.now() - last.at) < 3000;
    last = { ...s, at: Date.now() }; onState(last); if (over) onEnded?.();
  }
  window.onSpotifyWebPlaybackSDKReady = () => {
    player = new Spotify.Player({
      name: 'Spindle', volume: 0.8, enableMediaSession: true,
      getOAuthToken: cb => token().then(cb).catch(e => onProblem(e.message, 'auth')),
    });
    player.addListener('ready', ({ device_id }) => { localId = device_id; readyResolve(true); });
    player.addListener('not_ready', () => { localId = null; });
    player.addListener('player_state_changed', s => {
      if (!s || remote) return;
      const t = s.track_window.current_track;
      report({ uris: [t?.uri, t?.linked_from?.uri].filter(Boolean), name: t?.name, paused: s.paused, pos: s.position, dur: s.duration });
    });
    player.addListener('autoplay_failed', () => onProblem('Tap play to start the sound.', 'gesture'));
    player.addListener('initialization_error', () => { readyResolve(false); onProblem('This browser can’t play Spotify itself. Pick another device to play on.', 'device'); });
    player.addListener('authentication_error', () => onProblem('Spotify needs you to connect again.', 'auth'));
    player.addListener('account_error', () => { readyResolve(false); onProblem('Spotify Premium is needed to play full songs here.', 'premium'); });
    player.addListener('playback_error', () => onProblem('Spotify could not play that song.', 'song'));
    player.connect();
  };
  const s = document.createElement('script');
  s.src = 'https://sdk.scdn.co/spotify-player.js';
  s.onerror = () => { readyResolve(false); onProblem('Spotify’s player was blocked from loading. A content blocker may be the cause.', 'device'); };
  document.head.append(s);

  async function target() {
    if (remote) return remote;
    if (!localId) await Promise.race([ready, new Promise(r => setTimeout(r, 8000))]);
    if (!localId) throw Object.assign(new Error('No player is ready in this browser. Pick a device to play on.'), { kind: 'device' });
    return localId;
  }
  // Up to 10 songs before this one and 40 from it on, so the lock screen's own back and next buttons have somewhere to go.
  const slice = (list, i) => { const from = Math.max(0, i - 10); return { uris: list.slice(from, i + 40).map(t => t.uri), at: i - from }; };
  async function pollOnce() {
    try {
      const j = await api('/me/player');
      if (remote && j?.item) report({ uris: [j.item.uri, j.item.linked_from?.uri].filter(Boolean), name: j.item.name, paused: !j.is_playing, pos: j.progress_ms, dur: j.item.duration_ms });
    } catch {}
  }
  return {
    // Must run inside the tap itself, or phones refuse to make sound.
    unlock() { try { player?.activateElement?.(); } catch {} },
    // Taps in quick succession go out one at a time, and only the newest one counts.
    play(list, i, pos = 0) {
      const n = ++order, run = chain.then(() => n === order ? this.send(list, i, pos) : null);
      chain = run.catch(() => {}); return run;
    },
    async send(list, i, pos) {
      const id = await target(), { uris, at } = slice(list, i); stale = false;
      const go = () => api(`/me/player/play?device_id=${encodeURIComponent(id)}`, { method: 'PUT', body: { uris, offset: { position: at }, position_ms: Math.round(pos) } });
      try { await go(); } catch (e) {
        if (e.status !== 404) throw e;
        await api('/me/player', { method: 'PUT', body: { device_ids: [id], play: false } });
        await new Promise(r => setTimeout(r, 700));
        await go();
      }
      sent = uris; if (remote) setTimeout(pollOnce, 600);
    },
    // The queue was changed: hand Spotify the new order, at the same spot in the song.
    async requeue(list, i) {
      const rest = list.slice(i + 1, i + 40).map(t => t.uri), had = sent.slice(sent.lastIndexOf(list[i].uri) + 1);
      if (rest.join() === had.slice(0, rest.length).join() && (had.length === rest.length || rest.length === 39)) return;
      if (last.paused) stale = [list, i]; else await this.play(list, i, this.position());
    },
    // Back on screen: catch up with whatever Spotify did meanwhile.
    async catchUp() {
      if (remote) return pollOnce();
      if (!localId) return player?.connect();
      const s = await player?.getCurrentState(), t = s?.track_window.current_track;
      if (t) report({ uris: [t.uri, t.linked_from?.uri].filter(Boolean), name: t.name, paused: s.paused, pos: s.position, dur: s.duration });
    },
    async pause() {
      if (remote) { await api('/me/player/pause', { method: 'PUT' }).catch(e => { if (e.status !== 403 && e.status !== 404) throw e; }); report({ ...last, pos: this.position(), paused: true }); }
      else await player?.pause();
    },
    async resume() {
      if (stale) { this.unlock(); return this.play(...stale, this.position()); }
      if (remote) { await api('/me/player/play', { method: 'PUT' }); report({ ...last, paused: false }); }
      else { this.unlock(); await player?.resume(); }
    },
    async seek(ms) {
      ms = Math.round(ms);
      if (remote) { await api(`/me/player/seek?position_ms=${ms}`, { method: 'PUT' }); report({ ...last, pos: ms }); }
      else await player?.seek(ms);
    },
    position() { return Math.min(last.dur || Infinity, last.pos + (last.paused ? 0 : Date.now() - last.at)); },
    get state() { return last; },
    get deviceId() { return remote; },
    setDevice(id) {
      if (!id && remote) api('/me/player/pause', { method: 'PUT' }).catch(() => {});
      if (id && !remote) player?.pause();
      remote = id === localId ? null : id;
      clearInterval(poll);
      if (remote) poll = setInterval(() => { if (!document.hidden) pollOnce(); }, 4000);
    },
    get localId() { return localId; },
    destroy() { clearInterval(poll); player?.disconnect(); },
  };
}
