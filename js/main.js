import * as sp from './spotify.js';
import * as yt from './youtube.js';
import * as link_ from './connector.js';
import * as au from './audius.js';
import * as demo from './demo.js';
import { palette, pickScene, SCENES } from './mood.js';
import { createVisuals } from './visuals.js';
import { paintDiscs, label, ARM, ARM_SHADOW, BASE } from './disc.js';

const $ = id => document.getElementById(id), { store } = sp;
const el = (tag, props = {}, ...kids) => { const n = document.createElement(tag); for (const k in props) k in n ? n[k] = props[k] : n.setAttribute(k, props[k]); n.append(...kids); return n; };
const icon = id => { const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), u = document.createElementNS('http://www.w3.org/2000/svg', 'use'); u.setAttribute('href', '#' + id); s.append(u); return s; };
// A shared address (one origin for many people's pages) must never hold sign-ins or keys: other pages there could read them.
const shared = location.hostname.endsWith('githack.com');
const framed = window.self !== window.top; // A preview frame can't reach Spotify or YouTube.
const still = matchMedia('(prefers-reduced-motion: reduce)');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const press = (box, attr, v) => box.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset[attr] === v));

const S = {
  engine: null, live: false, comp: false, follow: false, list: [], next: null, tab: 'demo', playlists: [],
  queue: [], idx: -1, out: 'engine', want: store.get('spindle.want') || 'video', view: 'disc',
  medium: store.get('spindle.medium') || 'vinyl', turn: 0, pal: null, scene: 'aurora', videoPaused: false,
};
const cur = () => S.queue[S.idx];
const visuals = createVisuals($('scene'));

let toastT;
function toast(msg, ms = 5000) { $('toast').textContent = msg; $('toast').classList.add('up'); clearTimeout(toastT); toastT = setTimeout(() => $('toast').classList.remove('up'), ms); }

// ---------- collection ----------
function setMedium(m) {
  S.medium = m; store.set('spindle.medium', m);
  $('grid').className = $('stage').dataset.m = m; $('stage').classList.toggle('dvd', m === 'dvd');
  press($('medium'), 'm', m);
}
function tint(node, { c }) { c.forEach((v, i) => node.style.setProperty('--c' + (i + 1), `rgb(${v})`)); }
const seen = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { seen.unobserve(e.target); palette(e.target.dataset.art).then(p => tint(e.target, p)); } }), { rootMargin: '300px' });

function card(t, i) {
  const pick = el('button', { className: 'pick', ariaLabel: `Play ${t.title} by ${t.artist}` },
    el('span', { className: 'disc' }), el('span', { className: 'sleeve' }, ...(t.art ? [el('img', { src: t.art, alt: '', loading: 'lazy' })] : [])));
  pick.onclick = () => playAt(S.list, i, pick.querySelector('.disc'));
  const info = el('div', { className: 't' }, el('div', {}, el('b', { textContent: t.title }), el('span', { textContent: t.artist })));
  if (t.link && !t.yt && !t.web) info.append(el('a', { href: t.link, target: '_blank', rel: 'noopener', ariaLabel: `Open ${t.title} in Spotify` }, icon('sp')));
  const c = el('div', { className: 'card' }, pick, info);
  c.dataset.art = t.art; seen.observe(c);
  return c;
}
function show(tracks, next, append) {
  const from = append ? S.list.length : 0;
  S.list = append ? [...S.list, ...tracks] : tracks; S.next = next;
  const cards = tracks.map((t, i) => card(t, from + i));
  append ? $('grid').append(...cards) : $('grid').replaceChildren(...cards);
  $('more').hidden = !next;
}
let loadNo = 0;
async function load(tab, fetcher) {
  const no = ++loadNo; if (tab !== 'ytsearch') S.tab = tab; press($('tabs'), 't', S.tab); hint();
  $('note').textContent = 'Pulling records…'; $('grid').replaceChildren(); $('more').hidden = true;
  try {
    const p = await fetcher(); if (no !== loadNo) return;
    show(p.tracks, p.next);
    $('note').textContent = p.hidden && p.tracks.length ? `Spotify is holding back ${p.hidden} more of these songs here for licensing reasons.` : p.hidden ? 'Spotify found songs, but licensing stops it showing them here. Try another search.' : p.tracks.length ? '' : tab === 'songs' ? 'No free songs matched. For big hits, try the YouTube tab.' : tab === 'search' ? 'No songs matched that search.' : 'Nothing here yet.';
  } catch (e) { if (no === loadNo) { $('note').textContent = e.message; if (!S.comp) sync(); } }
}
$('more').onclick = async () => {
  const no = loadNo; $('more').disabled = true;
  try { const p = await (S.next.audius ? au.search(S.next.audius, S.next.offset) : S.next.page ? yt.search(S.next.q, S.next.page) : sp.sources.more(S.next)); if (no === loadNo) show(p.tracks, p.next, true); } catch (e) { toast(e.message); }
  $('more').disabled = false;
};
const showSongs = () => { $('search').value = ''; return load('songs', au.trending); };
function showYt() {
  loadNo++; S.tab = 'yt'; press($('tabs'), 't', 'yt'); hint();
  const mine = yt.shelf(); show(mine, null);
  $('note').textContent = mine.length ? 'Songs you’ve played from YouTube. Search or paste a link above for more.' : yt.key() ? 'Search for any song above, and it plays right here.' : 'Paste a YouTube link above and it plays right here.' + (shared ? '' : ' To search YouTube by name, add a free key.');
}
// YouTube is searched when Spotify isn't connected, or when its tab is open.
const viaYt = () => !S.comp && S.tab === 'yt', viaSongs = () => !S.comp && !S.live && !viaYt();
function hint() { $('search').placeholder = viaYt() ? yt.key() ? 'Search YouTube or paste a link' : 'Paste a YouTube link' : viaSongs() ? 'Search songs or artists' : 'Search Spotify'; $('search').ariaLabel = $('search').placeholder; }
const showDemo = () => { loadNo++; S.tab = 'demo'; press($('tabs'), 't', 'demo'); show(demo.tracks, null); $('note').textContent = 'These are sample records with generated music. ' + (S.comp ? 'Search above for real songs from Spotify.' : 'Tap one to play it, or connect Spotify for your own.'); };
function tabs() {
  const items = [['liked', 'Liked songs'], ['top', 'Your top songs'], ['recent', 'Recently played'], ...S.playlists.map(p => ['p:' + p.id, p.name])];
  const mine = { now: () => followSpotify(), recent: () => load('recent', () => link_.search('my recently played songs')), liked: () => load('liked', () => link_.search('my liked songs')), top: () => load('top', () => link_.search('my most played songs')), demo: showDemo };
  const compItems = [['now', 'Now playing'], ['recent', 'Recently played'], ['liked', 'Liked songs'], ['top', 'Your top songs'], ['demo', 'Sample records']];
  $('tabs').replaceChildren(...(S.live ? [...items, ['yt', 'YouTube']] : S.comp ? compItems : framed ? [['demo', 'Sample records']] : [['songs', 'Free songs'], ['yt', 'YouTube']]).map(([id, name]) => {
    const b = el('button', { textContent: name, onclick: () => id === 'yt' ? showYt() : id === 'songs' ? showSongs() : !S.live ? mine[id]() : load(id, () => id.startsWith('p:') ? sp.sources.playlist(id.slice(2)) : sp.sources[id]()) });
    b.dataset.t = id; return b;
  }));
  press($('tabs'), 't', S.tab);
}
$('searchForm').onsubmit = e => {
  e.preventDefault(); const q = $('search').value.trim(); if (!q) return; $('search').blur();
  const id = !S.comp && q.length > 11 && yt.parseLink(q);
  if (id) { $('search').value = ''; return playAt([yt.toTrack(id, 'YouTube song', 'Loading…')], 0); }
  if (viaSongs()) return load('songs', () => au.search(q));
  if (viaYt()) { if (!yt.key()) return setup('yt'); if (S.tab !== 'yt') showYt(); return load('ytsearch', () => yt.search(q)); }
  load('search', () => S.comp ? link_.search(`${q} songs`) : sp.sources.search(q));
};
$('medium').onclick = e => { const m = e.target.dataset.m; if (m) setMedium(m); };

// ---------- connection ----------
function sync() {
  const live = sp.signedIn() && !framed && !shared;
  if (S.engine && live === S.live) return;
  S.engine?.destroy(); S.live = live; closeStage();
  S.engine = live ? sp.createSpotifyEngine({ onState: onEngine, onProblem }) : au.createAudioEngine({ onState: onEngine, onProblem });
  $('connect').hidden = live || shared; $('searchForm').hidden = framed;  $('device').hidden = !live;
  S.playlists = []; tabs();
  if (live) {
    load('liked', sp.sources.liked);
    sp.playlists().then(p => { S.playlists = p; tabs(); }).catch(() => {});
  } else if (framed) showDemo(); else showSongs();
  hint();
}
$('connect').onclick = () => { if (framed) goComp(true); else if (!sp.clientId()) setup(); else sp.signIn().catch(e => toast(e.message)); };
$('settings').onclick = () => setup();
// Inside Claude: use the viewer's own Spotify connection.
async function goComp(asked) {
  if (!S.comp && await link_.open()) {
    S.engine?.destroy(); closeStage(); S.comp = true; S.engine = link_.createCompanionEngine({ onState: onEngine });
    $('searchForm').hidden = false; $('connect').hidden = true; tabs(); hint(); showDemo();
  }
  if (asked) S.comp ? $('search').focus() : setup();
}
let followT;
async function followSpotify(quiet) {
  clearTimeout(followT);
  if (!quiet) $('note').textContent = 'Checking what’s playing in Spotify…';
  try {
    const n = await link_.nowPlaying();
    if (quiet && ($('stage').hidden || !S.follow)) return;
    if (!n) { if (quiet) S.engine.clock?.(S.engine.position(), false); else $('note').textContent = 'Nothing is playing in Spotify right now. Start a song there, then tap Now playing again.'; }
    else {
      if (!quiet) $('note').textContent = '';
      const open = !$('stage').hidden && cur()?.comp;
      if (!open || (n.track.uri !== cur().uri && n.track.title !== cur().title)) await playAt([n.track], 0);
      S.follow = true; S.engine.clock(n.pos, n.playing);
    }
    if (S.follow) followT = setTimeout(() => { if (!document.hidden && !$('stage').hidden && S.follow) followSpotify(true); }, 12000);
  } catch (e) { if (!quiet) $('note').textContent = e.message; else if (e.signIn) S.follow = false; }
}
function onProblem(msg, kind) { toast(msg, 7000); if (kind === 'auth') sync(); if (kind === 'device' && !$('stage').hidden) pickDevice(); }

function dialog(title, ...body) { $('dlgT').textContent = title; $('dlgB').replaceChildren(...body); if (!$('dlg').open) $('dlg').showModal(); }
const p = (...k) => el('p', {}, ...k), link = (href, t) => el('a', { href, target: '_blank', rel: 'noopener', textContent: t });
function setup(at) {
  if (shared) return dialog(at === 'yt' ? 'Paste a YouTube link' : 'Settings', p('Free songs can be searched by name. For YouTube, copy a song’s link from the YouTube app (Share, then Copy link) and paste it in the search box.'), p('Searching YouTube by name and signing in to Spotify are off at this address, because other people’s pages share it and could read your sign-in. They work once the app has its own address.'));
  if (framed) return dialog('Spotify', p(S.comp ? 'Spotify is reached through your Claude connection. Search works here, and songs play in your Spotify app while the disc and visuals run here.' : 'Your Claude account isn’t linked to Spotify in this view. In Claude, open Settings, then Connectors, and connect Spotify. Then open this again.'), p('Full songs playing inside the app, and music videos, need your own hosted copy.'));
  const uri = sp.redirectUri(), ok = location.protocol === 'https:' || location.hostname === '127.0.0.1';
  const id = el('input', { id: 'cid', className: 'field', value: sp.clientId(), autocomplete: 'off', spellcheck: false });
  const key = el('input', { id: 'ykey', className: 'field', value: yt.key(), autocomplete: 'off', spellcheck: false });
  const copy = el('button', { className: 'line', textContent: 'Copy address', onclick: () => navigator.clipboard.writeText(uri).then(() => { copy.textContent = 'Copied'; }, () => toast('Press and hold the address to copy it.')) });
  dialog('Settings',
    el('h3', { textContent: 'Spotify' }),
    ...(ok ? [] : [p(`Spotify only allows secure addresses. Open this at http://127.0.0.1:${location.port || 5173}/ or on an https site.`)]),
    el('ol', {}, el('li', {}, 'In the ', link('https://developer.spotify.com/dashboard', 'Spotify developer dashboard'), ', create an app and tick Web API and Web Playback SDK. The account needs Premium.'),
      el('li', {}, 'Add this as its redirect address: ', el('code', { textContent: uri }), el('div', { className: 'row' }, copy)),
      el('li', {}, 'Paste the app’s Client ID here. Leave the Client Secret where it is.')),
    el('label', { htmlFor: 'cid', textContent: 'Client ID' }), id,
    el('div', { className: 'row' },
      el('button', { className: 'solid', textContent: S.live ? 'Save and reconnect' : 'Save and connect', onclick: () => {
        const v = id.value.trim(); if (!/^[0-9a-f]{32}$/i.test(v)) return toast('A Client ID is 32 letters and numbers.');
        store.set('spindle.clientId', v); sp.signIn().catch(e => toast(e.message)); } }),
      ...(S.live ? [el('button', { className: 'line', textContent: 'Disconnect', onclick: () => { S.engine.pause(); sp.signOut(); $('dlg').close(); sync(); } })] : [])),
    el('h3', { textContent: 'YouTube', id: 'ytHead' }),
    p('Songs and their videos play right here, with no Premium. Pasting links works already. To search by name, YouTube asks for a free key:'),
    el('ol', {}, el('li', {}, 'Open ', link('https://console.cloud.google.com/projectcreate', 'Google Cloud'), ', sign in, and create a project with any name.'),
      el('li', {}, 'Open ', link('https://console.cloud.google.com/apis/library/youtube.googleapis.com', 'YouTube Data API v3'), ' and tap Enable.'),
      el('li', {}, 'Open ', link('https://console.cloud.google.com/apis/credentials', 'Credentials'), ', then Create credentials, then API key. Under website restrictions add ', el('code', { textContent: location.origin + '/*' }), '.'),
      el('li', {}, 'Paste the key here. It stays in this browser and covers 100 searches a day.')),
    el('label', { htmlFor: 'ykey', textContent: 'YouTube API key' }), key,
    el('button', { className: 'solid', textContent: 'Save key', onclick: () => {
      store.set('spindle.youtubeKey', key.value.trim() || null); $('dlg').close(); showYt(); if (yt.key()) { toast('YouTube is connected.'); $('search').focus(); } } }),
    p('With Spotify connected too, a song’s YouTube video plays with its own sound while Spotify pauses. Spotify’s developer rules don’t allow mixing in other services, so keep that to your own private use.'));
  if (at === 'yt') $('ytHead').scrollIntoView();
}
async function pickDevice() {
  const box = el('div', { className: 'list' }, p('Looking for devices…'));
  dialog('Play on', box, p('Open Spotify on your phone, computer or speaker if it isn’t listed, then open this again.'));
  let ds = []; try { ds = await sp.devices(); } catch (e) { toast(e.message); }
  const b = (name, id) => { const x = el('button', { textContent: name, onclick: async () => { const pos = S.engine.position(), going = !S.engine.state.paused; S.engine.setDevice(id); $('dlg').close(); if (cur() && S.out === 'engine') start(going ? pos : 0); } }); x.setAttribute('aria-pressed', (S.engine.deviceId || null) === id); return x; };
  box.replaceChildren(b('This browser', null), ...ds.filter(d => d.id !== S.engine.localId).map(d => b(d.name, d.id)));
}
$('device').onclick = pickDevice;

// ---------- playing ----------
async function start(pos = 0) {
  const turn = S.turn; S.out = 'engine';
  try { await S.engine.play(S.queue, S.idx, pos); } catch (e) {
    if (turn !== S.turn) return;
    toast(e.status === 403 ? 'Spotify refused to play that. Full songs need Premium.' : e.message, 7000);
    if (e.kind === 'device') pickDevice();
    paint();
  }
}
async function playAt(list, i, from) {
  if (!list[i]) return;
  const turn = ++S.turn;
  S.engine.unlock();
  if (S.out === 'video') { video.stop(); S.out = 'engine'; }
  S.queue = list; S.idx = i;
  const opening = $('stage').hidden; if (opening) { $('stage').hidden = false; $('stage').focus(); wake(); }
  dress();
  // The disc drops on the deck first, then the picture takes over.
  setView('disc'); $('deck').firstChild.classList.remove('on'); $('bigdisc').classList.remove('spin');
  if (from && !still.matches) {
    const a = from.getBoundingClientRect(), b = $('bigdisc').getBoundingClientRect();
    $('bigdisc').animate([{ transform: `translate(${a.x + a.width / 2 - b.x - b.width / 2}px,${a.y + a.height / 2 - b.y - b.height / 2}px) scale(${a.width / b.width})` }, { transform: 'none' }], { duration: 650, easing: 'cubic-bezier(.3,.8,.3,1)' });
  }
  const intro = sleep(still.matches ? 0 : from ? 2300 : 900);
  requestAnimationFrame(() => requestAnimationFrame(() => { if (turn === S.turn) $('deck').firstChild.classList.add('on'); }));
  setTimeout(() => { if (turn === S.turn) $('bigdisc').classList.add('spin'); }, from ? 650 : 0);
  if (cur().yt) {
    // YouTube songs always show YouTube's own player, as its rules ask.
    if (!S.engine.state.paused) Promise.resolve(S.engine.pause()).catch(() => {});
    await intro; if (turn === S.turn) playVideo(cur().id); return;
  }
  let ids = [];
  if (S.want === 'video' && !framed && !cur().web) {
    // Hush the last song while looking, so it doesn't play on under the new title.
    if (S.live && !S.engine.state.paused) Promise.resolve(S.engine.pause()).catch(() => {});
    try { ids = await yt.find(cur()); } catch (e) { toast(e.message, 7000); }
    if (turn !== S.turn) return;
  }
  if (ids.length) { await intro; if (turn === S.turn) playVideo(ids[0]); return; }
  start();
  await intro;
  if (turn === S.turn) setView(S.want === 'disc' ? 'disc' : 'visuals');
}
const video = yt.createVideo($('video'), {
  onState: playing => {
    S.videoPaused = !playing; paint();
    const t = cur(), i = video.info;
    if (!playing || !t?.yt || i.video_id !== t.id) return;
    if (i.title && t.artist === 'Loading…') { t.title = i.title; t.artist = (i.author || '').replace(/ - Topic$/, ''); $('title').textContent = t.title; $('artist').textContent = t.artist; }
    yt.keep(t);
  },
  onEnd: () => step(1),
  onBlocked: () => toast('Tap the video to start it.'),
  onError: id => {
    const t = cur();
    if (t.yt) { S.videoPaused = true; video.stop(); setView('disc'); toast('Its owner doesn’t allow that one to play outside YouTube. Try another version.', 7000); return; }
    yt.drop(t, id);
    const rest = yt.known(t) || [];
    if (rest.length) return playVideo(rest[0]);
    toast('That video can’t be played outside YouTube, so here are visuals instead.'); toVisuals('visuals');
  },
});
async function playVideo(id) {
  const turn = S.turn; S.out = 'video'; S.videoPaused = false; setView('video');
  try { await S.engine.pause(); await video.load(id); } catch (e) { if (turn === S.turn) { toast(e.message); if (!cur().yt) toVisuals('visuals'); } }
}
function toVisuals(v) {
  if (S.out === 'video') { video.stop(); start(); }
  setView(v);
}
function step(d) { const n = S.idx + d; if (S.queue[n]) playAt(S.queue, n); else if (d > 0 && S.queue.length) playAt(S.queue, 0); }
function toggle() {
  S.engine.unlock();
  const r = S.out === 'video' ? video.toggle() : S.engine.state.paused ? S.engine.resume() : S.engine.pause();
  r?.catch?.(e => toast(e.message));
}
// Spotify moves on to the next song by itself; keep the picture in step with it.
function onEngine(s) {
  if (S.out === 'engine' && s.uris?.length && cur() && !s.uris.includes(cur().uri) && s.name !== cur().title && !s.paused) {
    const i = S.queue.findIndex((t, k) => k > S.idx && (s.uris.includes(t.uri) || t.title === s.name));
    if (i > S.idx && i - S.idx <= 2) { S.idx = i; S.turn++; dress(); followVideo(); }
  }
  paint();
}
async function followVideo() {
  if (S.want !== 'video' || framed || !S.live) return;
  const turn = S.turn; let ids = [];
  try { ids = await yt.find(cur()); } catch (e) { toast(e.message, 7000); }
  if (turn === S.turn && ids.length) playVideo(ids[0]);
}

// ---------- stage ----------
async function dress() {
  const t = cur(), turn = S.turn;
  $('title').textContent = t.title; $('artist').textContent = [t.artist, t.album].filter(Boolean).join(', ');
  t.art ? $('art').src = t.art : $('art').removeAttribute('src'); $('art').hidden = !t.art;
  $('stage').classList.toggle('comp', !!t.comp); $('go').hidden = !t.comp; if (t.comp) $('go').href = t.link; if (!t.comp) S.follow = false;
  $('stage').classList.toggle('yt', !!t.yt); $('stage').classList.toggle('web', !!t.web); $('open').lastChild.textContent = t.yt ? 'Open in YouTube' : t.web ? 'Open in Audius' : 'Open in Spotify';
  $('open').hidden = !t.link || !!t.comp; if (t.link) $('open').href = t.link;
  if ('mediaSession' in navigator && !S.live) navigator.mediaSession.metadata = new MediaMetadata({ title: t.title, artist: t.artist, album: t.album });
  const [pal, g] = await Promise.all([palette(t.art), S.live && !t.yt ? sp.genres(t.artistId) : []]);
  if (turn !== S.turn) return;
  $('bigdisc').style.setProperty('--label', `url(${label(420, t, pal.c).toDataURL('image/jpeg', .9)})`);
  S.pal = pal; tint($('deck'), pal); $('deck').style.setProperty('--g', `rgb(${pal.c[0].map(v => Math.round(v * .55))})`);
  setScene((store.get('spindle.scenes') || {})[t.uri] || pickScene(t, g, pal));
}
function setScene(s) { S.scene = s; $('scenes').textContent = SCENES[s]; if (S.view === 'visuals') visuals.show(s, S.pal?.c); }
function setView(v) {
  if (v === 'visuals' && !visuals.ok) v = 'disc';
  S.view = v; for (const x of ['video', 'visuals', 'disc']) $('stage').classList.toggle('v-' + x, x === v);
  $('scenes').hidden = v !== 'visuals'; press($('views'), 'v', v);
  v === 'visuals' ? visuals.show(S.scene, S.pal?.c) : visuals.stop();
  nudge();
}
$('views').onclick = async e => {
  const v = e.target.dataset.v; if (!v || !cur()) return;
  S.want = v; store.set('spindle.want', v);
  if (v !== 'video') return toVisuals(v);
  if (S.out === 'video') return;
  if (framed) return dialog('Music videos', p('This preview can’t load YouTube. In your hosted copy, the song’s music video plays here.'));
  const turn = S.turn; let ids = [];
  try { ids = await yt.find(cur()); } catch (err) { toast(err.message, 7000); }
  if (turn !== S.turn) return;
  ids.length ? playVideo(ids[0]) : askVideo();
};
function askVideo() {
  const t = cur(), box = el('input', { id: 'ylink', className: 'field', placeholder: 'https://youtu.be/…', inputMode: 'url', autocomplete: 'off' });
  dialog('Add this song’s video',
    p(yt.key() ? 'No official video turned up for this song.' : 'Add a YouTube key in Settings to have videos found for you, or paste one here.'),
    p(link('https://www.youtube.com/results?search_query=' + encodeURIComponent(`${t.artist} ${t.title} official video`), 'Look for it on YouTube')),
    el('label', { htmlFor: 'ylink', textContent: 'YouTube link' }), box,
    el('div', { className: 'row' }, el('button', { className: 'solid', textContent: 'Play this video', onclick: () => {
      const id = yt.parseLink(box.value); if (!id) return toast('That doesn’t look like a YouTube video link.');
      yt.choose(t, id); $('dlg').close(); if (cur() === t) playVideo(id); } })));
}
$('scenes').onclick = () => {
  const t = cur(), box = el('div', { className: 'list' }, ...Object.entries(SCENES).map(([k, name]) => {
    const b = el('button', { textContent: name, onclick: () => { store.set('spindle.scenes', { ...store.get('spindle.scenes'), [t.uri]: k }); if (cur() === t) setScene(k); $('dlg').close(); } });
    b.setAttribute('aria-pressed', k === S.scene); return b;
  }));
  dialog('Visuals for this song', box);
};
const mmss = ms => { const s = Math.max(0, Math.floor(ms / 1000)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; };
let dragging = false;
function paint() {
  if ($('stage').hidden) return;
  const v = S.out === 'video', paused = v ? S.videoPaused : S.engine.state.paused;
  const pos = v ? video.pos : S.engine.position(), dur = (v ? video.dur : S.engine.state.dur) || cur()?.dur || 0;
  $('toggle').firstChild.firstChild.setAttribute('href', paused ? '#play' : '#pause'); $('toggle').ariaLabel = paused ? 'Play' : 'Pause';
  $('bigdisc').classList.toggle('halt', paused);
  if (!dragging) { $('seek').value = dur ? pos / dur * 1000 : 0; $('t0').textContent = mmss(pos); $('seek').style.setProperty('--p', $('seek').value / 10 + '%'); }
  $('t1').textContent = mmss(dur);
  $('deck').style.setProperty('--at', dur ? Math.min(1, pos / dur).toFixed(3) : 0);
}
setInterval(paint, 300);
const dur = () => (S.out === 'video' ? video.dur : S.engine.state.dur) || cur()?.dur || 0;
$('seek').oninput = () => { dragging = true; $('t0').textContent = mmss($('seek').value / 1000 * dur()); $('seek').style.setProperty('--p', $('seek').value / 10 + '%'); nudge(); };
$('seek').onchange = () => { dragging = false; seekTo($('seek').value / 1000 * dur()); };
function seekTo(ms) { ms = Math.max(0, Math.min(dur() - 500, ms)); S.out === 'video' ? video.seek(ms) : Promise.resolve(S.engine.seek(ms)).catch(e => toast(e.message)); }
$('toggle').onclick = $('bigdisc').onclick = toggle;
$('go').onclick = () => { S.engine.clock?.(0, true); S.follow = true; clearTimeout(followT); followT = setTimeout(() => followSpotify(true), 9000); };
$('next').onclick = () => step(1); $('prev').onclick = () => { (S.out === 'video' ? video.pos : S.engine.position()) > 4000 ? seekTo(0) : step(-1); };

let idleT;
function nudge() { $('stage').classList.remove('idle'); clearTimeout(idleT); idleT = setTimeout(() => { if (S.view === 'visuals' && !$('dlg').open && !$('bar').contains(document.activeElement?.matches(':focus-visible') ? document.activeElement : null)) $('stage').classList.add('idle'); }, 3500); }
for (const ev of ['pointermove', 'pointerdown', 'keydown']) $('stage').addEventListener(ev, nudge);
let lock;
async function wake() { try { lock = await navigator.wakeLock?.request('screen'); if ($('stage').hidden) sleepy(); } catch {} }
function sleepy() { lock?.release().catch(() => {}); lock = null; }
document.addEventListener('visibilitychange', () => {
  if ($('stage').hidden) return;
  if (document.hidden) visuals.stop(); else { wake(); if (S.follow) { clearTimeout(followT); followT = setTimeout(() => followSpotify(true), 1200); } if (S.view === 'visuals') visuals.show(S.scene, S.pal?.c); }
});
function closeStage() {
  if ($('stage').hidden) return;
  S.follow = false; clearTimeout(followT); S.turn++; video.stop(); if (S.tab === 'yt' && !$('search').value) setTimeout(showYt); Promise.resolve(S.engine.pause()).catch(() => {}); S.out = 'engine';
  visuals.stop(); sleepy(); clearTimeout(idleT); $('stage').hidden = true;
  if (document.fullscreenElement) document.exitFullscreen();
}
$('close').onclick = closeStage;
if (!document.documentElement.requestFullscreen) $('fs').hidden = true;
$('fs').onclick = () => { (document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen()).catch(() => toast('Full screen isn’t available here.')); };
addEventListener('keydown', e => {
  if ($('stage').hidden || $('dlg').open || e.metaKey || e.ctrlKey || e.altKey) return;
  const inSlider = e.target === $('seek'), onButton = e.target.closest?.('button,a');
  if (e.key === ' ' && !onButton) { e.preventDefault(); toggle(); }
  else if (e.key === 'ArrowRight' && !inSlider) step(1);
  else if (e.key === 'ArrowLeft' && !inSlider) $('prev').click();
  else if (e.key === 'Escape') closeStage();
  else if (e.key === 'f') $('fs').click();
});
if ('mediaSession' in navigator) for (const [a, f] of [['nexttrack', () => step(1)], ['previoustrack', () => step(-1)], ['play', () => toggle()], ['pause', () => toggle()]]) try { navigator.mediaSession.setActionHandler(a, f); } catch {}

$('base').innerHTML = BASE; const [armShadow, arm] = document.querySelectorAll('.arm'); armShadow.innerHTML = ARM_SHADOW; arm.innerHTML = ARM;
setMedium(S.medium);
setTimeout(paintDiscs, 60);
if (!framed && !shared) await sp.finishSignIn().catch(e => toast(e.message, 8000));
sync();
if (framed) goComp();
window.spindle = { visuals, S };
