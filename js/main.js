import * as sp from './spotify.js';
import * as sc from './soundcloud.js';
import * as link_ from './connector.js';
import * as au from './audius.js';
import * as demo from './demo.js';
import { palette, cover, mood, SCENES } from './mood.js';
import { FIGURES, figureFor, loadFigure } from './figure.js';
import { createVisuals } from './visuals.js';
import { paintDiscs, label, ARM, ARM_SHADOW, BASE } from './disc.js';

const $ = id => document.getElementById(id), { store } = sp;
// An older cached page may lack the newer parts; add them rather than fail.
if (!$('scw')) document.body.append(Object.assign(document.createElement('div'), { id: 'scw' }));
if (!$('chips')) $('grid').before(Object.assign(document.createElement('div'), { id: 'chips', className: 'scroll' }));
const el = (tag, props = {}, ...kids) => { const n = document.createElement(tag); for (const k in props) k in n ? n[k] = props[k] : n.setAttribute(k, props[k]); n.append(...kids); return n; };
const icon = id => { const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), u = document.createElementNS('http://www.w3.org/2000/svg', 'use'); u.setAttribute('href', '#' + id); s.append(u); return s; };
// A shared address (one origin for many people's pages) must never hold sign-ins or keys: other pages there could read them.
const shared = location.hostname.endsWith('githack.com');
const framed = window.self !== window.top; // A preview frame can't reach music services.
const still = matchMedia('(prefers-reduced-motion: reduce)');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const press = (box, attr, v) => box.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset[attr] === v));

const S = {
  engine: null, live: false, comp: false, follow: false, list: [], next: null, tab: 'demo', playlists: [],
  queue: [], idx: -1, started: false, at: 0, added: 0, more: null, only: false, expect: 0, fails: 0, want: store.get('spindle.view') === 'disc' ? 'disc' : 'visuals', view: 'disc',
  medium: store.get('spindle.medium') || 'vinyl', turn: 0, pal: null, scene: 'aurora',
};
const cur = () => S.queue[S.idx];
const visuals = createVisuals($('scene'));

let toastT;
function toast(msg, ms = 5000) { $('toast').textContent = msg; $('toast').classList.add('up'); clearTimeout(toastT); toastT = setTimeout(() => $('toast').classList.remove('up'), ms); }

// ---------- collection ----------
function setMedium(m) {
  S.medium = m; store.set('spindle.medium', m); visuals.tell({ medium: m });
  $('grid').className = $('stage').dataset.m = m; $('stage').classList.toggle('dvd', m === 'dvd');
  press($('medium'), 'm', m);
}
function tint(node, { c }) { c.forEach((v, i) => node.style.setProperty('--c' + (i + 1), `rgb(${v})`)); }
const seen = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { seen.unobserve(e.target); palette(e.target.dataset.art).then(p => tint(e.target, p)); } }), { rootMargin: '300px' });

function card(t, i) {
  const pick = el('button', { className: 'pick', ariaLabel: `Play ${t.title} by ${t.artist}` },
    el('span', { className: 'disc' }), el('span', { className: 'sleeve' }, ...(t.art ? [el('img', { src: t.art, alt: '', loading: 'lazy', onerror: e => e.target.remove() })] : [])));
  pick.onclick = () => playAt(S.list, i, pick.querySelector('.disc'));
  const info = el('div', { className: 't' }, el('div', {}, el('b', { textContent: t.title }), el('span', { textContent: t.artist })));
  if (!t.comp) info.append(el('button', { className: 'add', ariaLabel: `Add ${t.title} to the queue`, onclick: () => enqueue(t) }, icon('plus')));
  if (t.link && !t.sc && !t.web) info.append(el('a', { href: t.link, target: '_blank', rel: 'noopener', ariaLabel: `Open ${t.title} in Spotify` }, icon('sp')));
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
  const no = ++loadNo; S.tab = tab; press($('tabs'), 't', S.tab); hint();
  $('note').textContent = 'Pulling records…'; $('grid').replaceChildren(); $('more').hidden = true;
  try {
    const p = await fetcher(); if (no !== loadNo) return;
    show(p.tracks, p.next);
    $('note').textContent = p.hidden && p.tracks.length ? `Spotify is holding back ${p.hidden} more of these songs here for licensing reasons.` : p.hidden ? 'Spotify found songs, but licensing stops it showing them here. Try another search.' : p.tracks.length ? '' : tab === 'songs' ? songMix ? 'No mixes or remixes matched. Try another name.' : 'No songs matched here. Try Mixes and remixes, or another name.' : tab === 'search' ? 'No songs matched that search.' : 'Nothing here yet.';
  } catch (e) { if (no === loadNo) { $('note').textContent = e.message; if (!S.comp) sync(); } }
}
const page = n => n.audius ? au.search(n.audius, n.mix, n.offset) : sp.sources.more(n);
$('more').onclick = async () => {
  const no = loadNo; $('more').disabled = true;
  try { const p = await page(S.next); if (no === loadNo) show(p.tracks, p.next, true); } catch (e) { toast(e.message); }
  $('more').disabled = false;
};
let songQ = '', songMix = false;
function songs(q = songQ, mix = songMix) { songQ = q; songMix = mix; return load('songs', () => q ? au.search(q, mix) : au.trending(mix)); }
const showSongs = () => { $('search').value = ''; return songs(''); };
function songChips() {
  $('chips').replaceChildren(...[['Songs', false], ['Mixes and remixes', true]].map(([name, mix]) => { const b = el('button', { className: 'line', textContent: name, onclick: () => songs(songQ, mix) }); b.setAttribute('aria-pressed', mix === songMix); return b; }));
}
// ---------- SoundCloud, by link ----------
function showSc() {
  loadNo++; S.tab = 'sc'; press($('tabs'), 't', 'sc'); hint(); show([], null);
  $('note').textContent = 'In SoundCloud, tap Share, then Copy link, and paste it above. Your profile or a playlist works too, and brings in all its songs.';
  chips(); const last = sc.shelf()[0]; if (last) openSc(last.url);
}
function chips(open) {
  $('chips').replaceChildren(...(S.tab === 'sc' ? sc.shelf() : []).map(x => { const b = el('button', { className: 'line', textContent: x.name, onclick: () => openSc(x.url) }); b.setAttribute('aria-pressed', x.url === open); return b; }));
}
async function openSc(url, playIt) {
  await load('sc', () => S.engine.open(url)); if (S.tab !== 'sc') return;
  chips(url); if (playIt && S.list.length === 1 && S.list[0].sc) playAt(S.list, 0);
}
const viaSc = () => !S.comp && !S.live && S.tab === 'sc', viaSongs = () => !S.comp && !S.live && !viaSc();
function hint() { $('search').placeholder = viaSc() ? 'Paste a SoundCloud link' : viaSongs() ? 'Search songs or artists' : 'Search Spotify'; $('search').ariaLabel = $('search').placeholder; if (S.tab === 'songs') songChips(); else if (S.tab !== 'sc') $('chips').replaceChildren(); }
const showDemo = () => { loadNo++; S.tab = 'demo'; press($('tabs'), 't', 'demo'); show(demo.tracks, null); $('note').textContent = 'These are sample records with generated music. ' + (S.comp ? 'Search above for real songs from Spotify.' : 'Tap one to play it, or connect Spotify for your own.'); };
function tabs() {
  const items = [['liked', 'Liked songs'], ['top', 'Your top songs'], ['recent', 'Recently played'], ...S.playlists.map(p => ['p:' + p.id, p.name])];
  const mine = { now: () => followSpotify(), recent: () => load('recent', () => link_.search('my recently played songs')), liked: () => load('liked', () => link_.search('my liked songs')), top: () => load('top', () => link_.search('my most played songs')), demo: showDemo };
  const compItems = [['now', 'Now playing'], ['recent', 'Recently played'], ['liked', 'Liked songs'], ['top', 'Your top songs'], ['demo', 'Sample records']];
  $('tabs').replaceChildren(...(S.live ? items : S.comp ? compItems : framed ? [['demo', 'Sample records']] : [['songs', 'Free songs'], ['sc', 'SoundCloud']]).map(([id, name]) => {
    const b = el('button', { textContent: name, onclick: () => id === 'sc' ? showSc() : id === 'songs' ? showSongs() : !S.live ? mine[id]() : load(id, () => id.startsWith('p:') ? sp.sources.playlist(id.slice(2)) : sp.sources[id]()) });
    b.dataset.t = id; return b;
  }));
  press($('tabs'), 't', S.tab);
}
$('searchForm').onsubmit = e => {
  e.preventDefault(); const q = $('search').value.trim(); if (!q) return; $('search').blur();
  const url = !S.comp && !S.live && sc.parseLink(q);
  if (url) { $('search').value = ''; return openSc(url, true); }
  if (viaSc()) return toast('SoundCloud only lets apps search with a paid plan, so paste a link here. To search by name, use Free songs.', 7000);
  if (viaSongs()) return songs(q);
  load('search', () => S.comp ? link_.search(`${q} songs`) : sp.sources.search(q));
};
$('medium').onclick = e => { const m = e.target.dataset.m; if (m) setMedium(m); };

// ---------- connection ----------
function sync() {
  const live = sp.signedIn() && !framed && !shared;
  if (S.engine && live === S.live) return;
  stopAll(); S.engine?.destroy(); S.live = live;
  S.engine = live ? sp.createSpotifyEngine({ onState: onEngine, onProblem, onEnded }) : sc.createSoundCloudEngine($('scw'), { onState: onEngine, onProblem, onEnded }, au.createAudioEngine({ onState: onEngine, onProblem, onEnded, peek: () => S.queue[S.idx + 1] || S.queue[0] }));
  $('connect').hidden = live || shared; $('searchForm').hidden = framed;  $('device').hidden = !live;
  S.playlists = []; tabs();
  if (live) {
    load('liked', sp.sources.liked);
    sp.playlists().then(p => { S.playlists = p; tabs(); }).catch(() => {});
  } else if (framed) showDemo(); else showSongs();
  hint(); restore();
}
$('connect').onclick = () => { if (framed) goComp(true); else if (!sp.clientId()) setup(); else sp.signIn().catch(e => toast(e.message)); };
$('settings').onclick = () => setup();
// Inside Claude: use the viewer's own Spotify connection.
async function goComp(asked) {
  if (!S.comp && await link_.open()) {
    stopAll(); S.engine?.destroy(); S.comp = true; S.engine = link_.createCompanionEngine({ onState: onEngine });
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
function onProblem(msg, kind) {
  if (kind === 'song' && !S.live) {
    const skip = S.queue.length > 1 && ++S.fails <= 3; toast(msg + (skip ? ' Playing the next one.' : ' Try another one.'), 7000); if (skip) step(1); return;
  }
  toast(msg, 7000); if (kind === 'auth') sync(); if (kind === 'device' && !$('stage').hidden) pickDevice(); }

function dialog(title, ...body) { queueUp = false; $('dlgT').textContent = title; $('dlgB').replaceChildren(...body); if (!$('dlg').open) $('dlg').showModal(); }
const p = (...k) => el('p', {}, ...k), link = (href, t) => el('a', { href, target: '_blank', rel: 'noopener', textContent: t });
// ---------- battery ----------
// On a phone the pictures are lighter, and after three minutes without a touch the screen goes black while the song plays on.
const phone = matchMedia('(pointer: coarse)').matches, REST = 180000;
let saving = phone && store.get('spindle.saver') !== false, resting = false, restT;
const saverBox = () => {
  if (!phone) return [];
  const c = el('input', { type: 'checkbox', checked: saving, onchange: () => { saving = c.checked; store.set('spindle.saver', saving); visuals.saver?.(saving); restSoon(); } });
  return [el('label', { className: 'saver' }, c, el('span', { textContent: 'Save battery: lighter pictures, and a black screen after 3 minutes without a touch. The music keeps playing.' }))];
};
function restSoon() { clearTimeout(restT); if (saving && !$('stage').hidden) restT = setTimeout(rest, REST); }
// These keep playing with the phone locked, so then the phone may switch its screen off by itself.
const lockable = () => !!cur()?.web || !!S.engine?.deviceId;
function rest() {
  if (resting || !saving || $('stage').hidden || document.hidden || $('dlg').open || !cur() || cur().comp || cur().sc || S.engine.state.paused) return restSoon();
  resting = true; $('restTitle').textContent = cur().title; $('stage').classList.add('rest'); visuals.stop(); if (lockable()) sleepy();
}
function unrest() { if (!resting) return; resting = false; $('stage').classList.remove('rest'); if ($('stage').hidden) return; wake(); setView(S.want === 'disc' ? 'disc' : 'visuals'); $('deck').firstChild.classList.add('on'); $('bigdisc').classList.add('spin'); paint(); }
function setup() {
  if (shared) return dialog('Settings', ...saverBox(), p('Free songs can be searched by name. For SoundCloud, copy a link from the SoundCloud app (Share, then Copy link) and paste it in the search box.'), p('Signing in to Spotify is off at this address, because other people’s pages share it and could read your sign-in. It works once the app has its own address.'));
  if (framed) return dialog('Spotify', p(S.comp ? 'Spotify is reached through your Claude connection. Search works here, and songs play in your Spotify app while the disc and visuals run here.' : 'Your Claude account isn’t linked to Spotify in this view. In Claude, open Settings, then Connectors, and connect Spotify. Then open this again.'), p('Full songs playing inside the app need your own hosted copy.'));
  const uri = sp.redirectUri(), ok = location.protocol === 'https:' || location.hostname === '127.0.0.1';
  const id = el('input', { id: 'cid', className: 'field', value: sp.clientId(), autocomplete: 'off', spellcheck: false });
  const copy = el('button', { className: 'line', textContent: 'Copy address', onclick: () => navigator.clipboard.writeText(uri).then(() => { copy.textContent = 'Copied'; }, () => toast('Press and hold the address to copy it.')) });
  dialog('Settings', ...saverBox(),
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
      ...(S.live ? [el('button', { className: 'line', textContent: 'Disconnect', onclick: () => { S.engine.pause(); store.set('spindle.queue', null); sp.signOut(); $('dlg').close(); sync(); } })] : [])));
}
async function pickDevice() {
  const box = el('div', { className: 'list' }, p('Looking for devices…'));
  dialog('Play on', box, p('To keep music going with your phone locked, pick your phone here. Its Spotify app then makes the sound, and this shows the disc.'), p('If it isn’t listed, open Spotify on it, then open this again.'));
  let ds = []; try { ds = await sp.devices(); } catch (e) { toast(e.message); }
  const b = (name, id) => { const x = el('button', { textContent: name, onclick: async () => { const pos = S.engine.position(), going = !S.engine.state.paused; S.engine.setDevice(id); $('dlg').close(); if (cur() ) start(going ? pos : 0); } }); x.setAttribute('aria-pressed', (S.engine.deviceId || null) === id); return x; };
  box.replaceChildren(b('This browser', null), ...ds.filter(d => d.id !== S.engine.localId).map(d => b(d.name, d.id)));
}
$('device').onclick = pickDevice;

// ---------- playing ----------
async function start(pos = 0) {
  const turn = S.turn; S.started = true; S.expect = S.live ? Date.now() + 6000 : 0; showMini();
  try { await S.engine.play(S.queue, S.idx, pos); } catch (e) {
    if (turn !== S.turn) return;
    S.expect = 0; toast(e.status === 403 ? 'Spotify refused to play that. Full songs need Premium.' : e.message, 7000);
    if (e.kind === 'device') pickDevice();
    paint();
  }
}
// Play a list from one of its songs. Songs added by hand and not heard yet stay next in line.
function playAt(list, i, from) {
  if (!list[i]) return;
  const kept = list[i].comp ? [] : S.queue.slice(S.idx + 1, S.idx + 1 + S.added), rest = list.length > 1 ? list.slice(i + 1) : S.list.includes(list[i]) || list[i].comp ? [] : S.list;
  S.queue = [...list.slice(0, i + 1), ...kept, ...rest]; S.idx = i; S.added = kept.length; S.only = false;
  S.more = list === S.list ? S.next : null;
  return go(i, from, true);
}
async function go(i, from, open) {
  if (!S.queue[i]) return;
  const turn = ++S.turn, by = i - S.idx;
  S.engine.unlock();
  S.idx = i; if (S.added && by) S.added = Math.max(0, S.added - by);
  if (open && $('stage').hidden) { $('stage').hidden = false; $('stage').focus(); wake(); }
  dress();
  const seen = !$('stage').hidden && !resting; if (resting) $('restTitle').textContent = cur().title;
  if (seen) {
    // The disc drops on the deck first, then the picture takes over.
    setView('disc'); $('deck').firstChild.classList.remove('on'); $('bigdisc').classList.remove('spin');
    if (from && !still.matches) {
      const a = from.getBoundingClientRect(), b = $('bigdisc').getBoundingClientRect();
      $('bigdisc').animate([{ transform: `translate(${a.x + a.width / 2 - b.x - b.width / 2}px,${a.y + a.height / 2 - b.y - b.height / 2}px) scale(${a.width / b.width})` }, { transform: 'none' }], { duration: 650, easing: 'cubic-bezier(.3,.8,.3,1)' });
    }
  }
  const intro = sleep(still.matches ? 0 : from ? 2300 : 900);
  requestAnimationFrame(() => requestAnimationFrame(() => { if (turn === S.turn) $('deck').firstChild.classList.add('on'); }));
  setTimeout(() => { if (turn === S.turn) $('bigdisc').classList.add('spin'); }, from ? 650 : 0);
  start(); moved();
  await intro;
  if (seen && turn === S.turn && !$('stage').hidden) setView(S.want === 'disc' ? 'disc' : 'visuals');
}
async function step(d) {
  const n = S.idx + d; if (!cur()) return;
  if (n < 0) return S.started ? seekTo(0) : start();
  if (n >= S.queue.length && S.queue.length === 1) { const turn = S.turn; S.only = false; await topUp(); if (turn !== S.turn) return; }
  return go(S.queue[n] ? n : 0);
}
// A song came to its own end.
function onEnded() { if (S.only && S.queue.length === 1) return paint(); step(1); }
function toggle() {
  if (!cur()) return;
  S.engine.unlock();
  if (!S.started) { $('bigdisc').classList.add('spin'); return start(S.at); }
  setPlaying(S.engine.state.paused);
}
function setPlaying(on) { (on ? S.engine.resume() : S.engine.pause())?.catch?.(e => toast(e.message)); }

// ---------- queue ----------
const EDIT = 900; let queueUp = false, editT, topping;
// The queue moved on to another song.
function moved() { save(); topUp(); if (queueUp) showQueue(); }
// Songs that carry on once the queue runs out: the rest of the list it came from, or what's on the shelf for a single song.
function topUp() {
  if (S.comp || S.only || topping) return topping;
  const add = ts => { const have = new Set(S.queue.map(t => t.uri)); S.queue.push(...ts.filter(t => !have.has(t.uri))); save(); if (queueUp) showQueue(); };
  if (S.more && S.queue.length - S.idx < 4) {
    const n = S.more, q = S.queue; S.more = null;
    return topping = page(n).then(p => { if (q === S.queue) { S.more = p.next; add(p.tracks); } }).catch(() => {}).finally(() => { topping = null; });
  }
  if (S.queue.length > 1) return;
  add(S.list); if (S.queue.length > 1 || framed) return;
  const q = S.queue;
  return topping = (S.live ? sp.sources.liked() : au.trending(false)).then(p => { if (q === S.queue) add(p.tracks); }).catch(() => {}).finally(() => { topping = null; });
}
// Changed by hand. Spotify plays from its own copy, so it gets the new order once the taps stop.
function edited() {
  save(); if (queueUp) showQueue(); clearTimeout(editT);
  if (S.started) editT = setTimeout(() => { if (cur()) Promise.resolve(S.engine.requeue?.(S.queue, S.idx)).catch(e => toast(e.message)); }, EDIT);
}
function enqueue(t) {
  if (!cur() || cur().comp) { S.queue = [t]; S.idx = 0; S.added = 0; S.at = 0; S.started = false; S.more = null; S.only = false; dress(); showMini(); save(); return toast(`${t.title} is ready. Tap play below.`, 3000); }
  S.queue.splice(S.idx + 1 + S.added++, 0, t); S.only = false; edited();
  toast(S.added > 1 ? `Added ${t.title}, number ${S.added} in line.` : `${t.title} plays next.`, 3000);
}
function showQueue() {
  const rowBtn = (id, label, onclick) => el('button', { ariaLabel: label, onclick }, icon(id)), i0 = Math.max(0, S.idx - 10);
  const row = (t, k) => {
    const n = i0 + k, r = el('div', { className: 'q' + (n < S.idx ? ' past' : '') },
      el('button', { className: 'jump', ariaLabel: `Play ${t.title}`, onclick: () => { if (n !== S.idx) go(n); else if (!S.started || S.engine.state.paused) toggle(); } }, t.art ? el('img', { src: t.art, alt: '', loading: 'lazy' }) : el('i'), el('span', {}, el('b', { textContent: t.title }), el('span', { textContent: n === S.idx ? `Now playing, ${t.artist}` : t.artist }))));
    if (n === S.idx) r.setAttribute('aria-current', 'true');
    if (n > S.idx + 1) r.append(rowBtn('up', `Move ${t.title} up`, () => { S.queue.splice(n - 1, 0, ...S.queue.splice(n, 1)); if (n === S.idx + 1 + S.added) S.added++; edited(); }));
    if (n > S.idx) r.append(rowBtn('cross', `Remove ${t.title}`, () => { S.queue.splice(n, 1); if (n <= S.idx + S.added) S.added--; if (S.queue.length === 1) S.only = true; edited(); }));
    return r;
  };
  const rows = S.queue.slice(i0, S.idx + 101).map(row), left = S.queue.length - S.idx - 1, top = $('dlg').scrollTop, was = queueUp;
  dialog('Queue', p(!cur() ? 'Nothing here yet. Tap a disc to play it, or the plus next to a song to line it up.' : left ? `${left} ${left === 1 ? 'song' : 'songs'} up next. Tap one to jump to it.` : 'Nothing after this song. Tap the plus next to a song to add it.'),
    el('div', {}, ...rows), ...(left ? [el('div', { className: 'row' }, el('button', { className: 'solid', textContent: 'Clear what’s next', onclick: () => { S.queue = [cur()]; S.idx = 0; S.added = 0; S.more = null; S.only = true; edited(); } }))] : []));
  queueUp = true;
  if (was) $('dlg').scrollTop = top; else if (S.idx - i0 > 1) rows[S.idx - i0].scrollIntoView({ block: 'center' });
}
$('dlg').addEventListener('close', () => { queueUp = false; });
$('queueBtn').onclick = $('miniQueue').onclick = showQueue;
// The queue is still there after the app is closed and opened again.
function save() {
  if (S.comp || shared || framed) return;
  const from = Math.max(0, S.idx - 20), q = S.queue.slice(from, S.idx + 150).filter(t => !t.demo);
  store.set('spindle.queue', cur() && q.length ? { live: S.live, q, idx: S.idx - from, added: S.added, only: S.only, at: S.started ? Math.round(S.engine.position()) : S.at } : null);
}
function restore() {
  if (shared || framed) return;
  const o = store.get('spindle.queue'); if (!o || o.live !== S.live || !Array.isArray(o.q) || !o.q[o.idx]?.uri) return;
  Object.assign(S, { queue: o.q, idx: o.idx, added: o.added || 0, only: !!o.only, at: o.at || 0, started: false }); dress(); showMini();
}

// The phone's or browser's own controls (lock screen, headset buttons). Spotify's player sets up its own.
function controls(s) {
  const m = navigator.mediaSession; if (!m || S.live) return;
  // iPhones only take these once sound is running, and show back and next only if the 10 second skips are off.
  const set = (a, f) => { try { m.setActionHandler(a, f); } catch {} };
  if (!s.paused) { set('play', () => S.started ? setPlaying(true) : toggle()); set('pause', () => setPlaying(false)); set('nexttrack', () => step(1)); set('previoustrack', () => step(-1)); set('seekto', e => seekTo(e.seekTime * 1000)); set('seekbackward', null); set('seekforward', null); }
  m.playbackState = s.paused ? 'paused' : 'playing';
  try { if (s.dur > 0) m.setPositionState({ duration: s.dur / 1000, position: Math.min(s.pos, s.dur) / 1000, playbackRate: 1 }); } catch {}
}
try { if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch {} // Sound carries on with the ring switch off.

// Players move on by themselves too, from the lock screen for one; keep the picture in step with them.
function onEngine(s) {
  const t = cur(); if (!t) return;
  const is = x => s.uris?.includes(x.uri) || !!s.name && x.title === s.name;
  const follow = k => { const by = k - S.idx; S.idx = k; if (S.added) S.added = Math.max(0, S.added - by); S.turn++; dress(); moved(); };
  if (s.track && s.track.uri !== t.uri) { // Picked in SoundCloud's own player.
    const k = S.queue.findIndex(x => x.uri === s.track.uri); k < 0 ? S.queue.splice(S.idx + 1, 0, s.track) : Object.assign(S.queue[k], s.track); follow(k < 0 ? S.idx + 1 : k);
  } else if (s.uris?.length && !is(t)) {
    if (s.paused || Date.now() < S.expect) return paint(); // Still news about the song before.
    let best = -1; S.queue.forEach((x, k) => { if (is(x) && (best < 0 || Math.abs(k - S.idx) < Math.abs(best - S.idx))) best = k; });
    if (best >= 0) follow(best);
  } else { S.expect = 0; if (t.sc && $('title').textContent !== t.title) dress(); }
  controls(s); paint();
}
// ---------- stage ----------
async function dress() {
  const t = cur(), turn = S.turn, figure = store.get('spindle.figure')?.[t.uri];
  const f = figure == null ? figureFor(t.artist, t.title, t.album) : FIGURES.find(q => q.id === figure); if (f && visuals.ok && !$('stage').hidden) loadFigure(f);
  visuals.tell({ cover: null }); cover([t.art, ...(t.arts || [])]).then(c => { if (turn === S.turn) visuals.tell({ cover: c }); });
  $('title').textContent = t.title; $('artist').textContent = [t.artist, t.album].filter(Boolean).join(', ');
  for (const [im, a, b] of [['art'], ['miniArt', 'miniTitle', 'miniArtist']]) { t.art ? $(im).src = t.art : $(im).removeAttribute('src'); $(im).hidden = !t.art; if (a) { $(a).textContent = t.title; $(b).textContent = t.artist; } }
  $('stage').classList.toggle('comp', !!t.comp); $('go').hidden = !t.comp; if (t.comp) $('go').href = t.link; if (!t.comp) S.follow = false;
  $('stage').classList.toggle('sc', !!t.sc); $('stage').classList.toggle('web', !!t.web); $('open').lastChild.textContent = t.sc ? 'Open in SoundCloud' : t.web ? 'Open in Audius' : 'Open in Spotify';
  $('open').hidden = !t.link || !!t.comp; if (t.link) $('open').href = t.link;
  if ('mediaSession' in navigator && !S.live) navigator.mediaSession.metadata = new MediaMetadata({ title: t.title, artist: t.artist, album: t.album || '', artwork: t.art ? [{ src: t.art, sizes: t.web ? '480x480' : '500x500' }] : [] });
  const [pal, g] = await Promise.all([palette(t.art), S.live ? sp.genres(t.artistId) : t.genre ? [t.genre] : []]);
  if (turn !== S.turn) return;
  $('bigdisc').style.setProperty('--label', `url(${label(420, t, pal.c).toDataURL('image/jpeg', .9)})`);
  S.pal = pal; tint($('deck'), pal); $('deck').style.setProperty('--g', `rgb(${pal.c[0].map(v => Math.round(v * .55))})`);
  visuals.tell({ artist: t.artist, title: t.title, album: t.album, figure, mood: mood(t, g, pal), label: label(512, t, pal.c), key: turn });
  setScene((store.get('spindle.scene') || {})[t.uri] || 'statue');
}
function setScene(s) { S.scene = s; $('scenes').textContent = SCENES[s]; if (S.view === 'visuals') look(); }
// Pictures only run while someone can see them; the sound goes on without.
function look() { if (!document.hidden && !$('stage').hidden && !resting) visuals.show(S.scene, S.pal?.c); }
function setView(v) {
  if (v === 'visuals' && !visuals.ok) v = 'disc';
  S.view = v; for (const x of ['visuals', 'disc']) $('stage').classList.toggle('v-' + x, x === v);
  $('scenes').hidden = v !== 'visuals'; press($('views'), 'v', v);
  v === 'visuals' ? look() : visuals.stop();
  nudge();
}
$('views').onclick = e => { const v = e.target.dataset.v; if (!v || !cur()) return; S.want = v; store.set('spindle.view', v); setView(v); };
const keep = (k, uri, v) => store.set(k, { ...store.get(k), [uri]: v });
$('scenes').onclick = () => {
  const t = cur(), pick = store.get('spindle.figure')?.[t.uri], auto = figureFor(t.artist, t.title, t.album);
  const choose = k => { keep('spindle.scene', t.uri, k); if (cur() === t) setScene(k); $('dlg').close(); };
  const who = el('select', { onchange: () => {
    const v = who.value === 'auto' ? undefined : who.value; keep('spindle.figure', t.uri, v); if (cur() === t) visuals.tell({ figure: v }); choose('statue');
  } }, ...[['auto', `Automatic (${auto ? auto.name : 'album cover'})`], ['', 'Just the album cover'], ...FIGURES.map(f => [f.id, f.name]).sort((a, b) => a[1].localeCompare(b[1]))].map(([value, textContent]) => el('option', { value, textContent })));
  who.value = pick ?? 'auto';
  const box = el('div', { className: 'list' }, el('label', { className: 'who' }, el('span', { textContent: 'On the disc' }), who), ...((pick ?? auto?.id) ? [el('a', { className: 'line shape', href: `editor.html?id=${pick ?? auto.id}`, textContent: 'Customize this figure' })] : []), ...Object.entries(SCENES).map(([k, name]) => {
    const b = el('button', { textContent: name, onclick: () => choose(k) });
    b.setAttribute('aria-pressed', k === S.scene); return b;
  }));
  dialog('Visuals for this song', box);
};
const mmss = ms => { const s = Math.max(0, Math.floor(ms / 1000)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; };
let dragging = false;
function paint() {
  if (!cur() || !S.engine) return;
  const paused = !S.started || S.engine.state.paused;
  if (!paused && S.fails && S.engine.position() > 2000) S.fails = 0;
  if ($('stage').hidden) { $('miniToggle').firstChild.firstChild.setAttribute('href', paused ? '#play' : '#pause'); $('miniToggle').ariaLabel = paused ? 'Play' : 'Pause'; return; }
  if (S.started && paused !== S.dozing) { S.dozing = paused; paused ? sleepy() : wake(); } // The screen may sleep while paused.
  const pos = S.started ? S.engine.position() : S.at, dur = S.started && S.engine.state.dur || cur().dur || 0;
  $('toggle').firstChild.firstChild.setAttribute('href', paused ? '#play' : '#pause'); $('toggle').ariaLabel = paused ? 'Play' : 'Pause';
  $('bigdisc').classList.toggle('halt', paused); visuals.tell({ playing: !paused, left: dur && S.engine.state.dur ? (dur - pos) / 1000 : null });
  if ($('stage').classList.contains('idle') || resting) return; // Nobody can see the time.
  if (!dragging) { $('seek').value = dur ? pos / dur * 1000 : 0; $('t0').textContent = mmss(pos); $('seek').style.setProperty('--p', $('seek').value / 10 + '%'); }
  $('t1').textContent = mmss(dur);
  $('deck').style.setProperty('--at', dur ? Math.min(1, pos / dur).toFixed(3) : 0);
}
setInterval(paint, phone ? 500 : 300);
const dur = () => S.engine.state.dur || cur()?.dur || 0;
$('seek').oninput = () => { dragging = true; $('t0').textContent = mmss($('seek').value / 1000 * dur()); $('seek').style.setProperty('--p', $('seek').value / 10 + '%'); nudge(); };
$('seek').onchange = () => { dragging = false; seekTo($('seek').value / 1000 * dur()); };
function seekTo(ms) { ms = Math.max(0, Math.min(dur() - 500, ms)); if (!S.started) { S.at = ms; return paint(); } Promise.resolve(S.engine.seek(ms)).catch(e => toast(e.message)); }
$('toggle').onclick = $('bigdisc').onclick = toggle;
$('go').onclick = () => { S.engine.clock?.(0, true); S.follow = true; clearTimeout(followT); followT = setTimeout(() => followSpotify(true), 9000); };
$('next').onclick = $('miniNext').onclick = () => step(1); $('prev').onclick = $('miniPrev').onclick = () => step(-1);
$('miniToggle').onclick = toggle; $('miniOpen').onclick = openStage;

// The scene keeps the figure and the disc clear of the controls, however tall those are at this window size.
if (window.ResizeObserver) new ResizeObserver(() => { const h = $('bar').offsetHeight; if (h) visuals.tell({ bar: h - 32 }); }).observe($('bar'));
$('rest').onclick = () => { unrest(); nudge(); };
let idleT;
function nudge() { restSoon(); if ($('stage').classList.contains('idle')) { $('stage').classList.remove('idle'); paint(); } clearTimeout(idleT); idleT = setTimeout(() => { if (S.view === 'visuals' && !S.engine.state.paused && !$('dlg').open && !$('bar').contains(document.activeElement?.matches(':focus-visible') ? document.activeElement : null)) $('stage').classList.add('idle'); }, 3500); }
for (const ev of ['pointermove', 'pointerdown', 'keydown']) $('stage').addEventListener(ev, nudge);
let lock;
// Only ever one hold on the screen: a second would never be let go, and the screen would stay lit through a pause.
const lit = () => !$('stage').hidden && !(S.started && S.engine?.state.paused) && !(resting && lockable());
let asking = false;
async function wake() { if (!lit() || asking || lock && !lock.released) return; asking = true; try { lock = await navigator.wakeLock?.request('screen'); } catch {} asking = false; if (!lit()) sleepy(); }
function sleepy() { lock?.release().catch(() => {}); lock = null; }
document.addEventListener('visibilitychange', () => {
  if (document.hidden) save(); else S.started && S.engine.catchUp?.()?.catch?.(() => {});
  if ($('stage').hidden) return;
  if (document.hidden) visuals.stop(); else { unrest(); restSoon(); wake(); if (S.follow) { clearTimeout(followT); followT = setTimeout(() => followSpotify(true), 1200); } if (S.view === 'visuals') look(); }
});
addEventListener('pagehide', save);
function closeStage() {
  if ($('stage').hidden) return;
  S.follow = false; clearTimeout(followT); if (cur()?.comp) Promise.resolve(S.engine.pause()).catch(() => {});
  visuals.stop(); sleepy(); clearTimeout(idleT); clearTimeout(restT); $('stage').hidden = true; unrest(); showMini(); paint();
  if (document.fullscreenElement) document.exitFullscreen();
}
function openStage() {
  $('stage').hidden = false; $('stage').focus(); wake(); dress(); $('deck').firstChild.classList.add('on'); $('bigdisc').classList.add('spin');
  setView(S.want === 'disc' ? 'disc' : 'visuals'); showMini(); paint();
}
// The small player under the collection, and SoundCloud's own player, which has to stay in sight.
function showMini() {
  const on = !!cur() && !cur().comp && $('stage').hidden, wide = !!cur()?.sc && (S.started || !$('stage').hidden);
  $('mini').hidden = !on; $('scw').classList.toggle('up', wide); document.body.classList.toggle('on', on); document.body.classList.toggle('onsc', wide);
}
function stopAll() {
  if (S.engine && S.started) Promise.resolve(S.engine.pause()).catch(() => {});
  S.turn++; S.queue = []; S.idx = -1; S.started = false; S.added = 0; S.at = 0; S.more = null; clearTimeout(editT); closeStage(); showMini();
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
for (const k of ['youtubeKey', 'videos', 'ytlist', 'want', 'scenes']) store.set('spindle.' + k, null);
setMedium(S.medium); visuals.saver?.(saving);
setTimeout(paintDiscs, 60);
if (!framed && !shared) await sp.finishSignIn().catch(e => toast(e.message, 8000));
sync();
if (framed) goComp();
window.spindle = { visuals, S, rest };
