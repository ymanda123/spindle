// The scenes, and the mood of a song from its artist's genres, its words and its cover colours.
// Songs open on the spinning figure. The mood picks what drifts around it.
export const SCENES = {
  statue: 'Spinning figure',
  racer: 'Game: Night racer', fighter: 'Game: Star fighter', temple: 'Game: Moon temple', cubes: 'Game: Crystal city', ride: 'Game: Snowboard run',
  warp: 'Space travel', plasma: 'Static energy', lens: 'Black hole', worlds: 'Distant worlds', tunnel: 'Light tunnel',
  orb: 'Energy orb', whirl: 'Sky whirl', frost: 'Moonlit snow', halo: 'Ice halo',
  drive: 'Sunset drive', rain: 'Rainy window', coast: 'Open water', smoke: 'Slow smoke',
  ember: 'Embers', aurora: 'Northern lights', disco: 'Mirrorball', meadow: 'Golden field',
};
const GENRES = [
  ['ember', /metal|punk|grunge|hard rock|hardcore|emo|garage rock|industrial|shoegaze/],
  ['drive', /synthwave|retrowave|new wave|synth ?pop|electro|techno|trance|dubstep|drum and bass|hyperpop|phonk|k-?pop|edm|rave/],
  ['disco', /disco|funk|house|dance|garage|afrobeats?|amapiano|reggaeton|latin|soca|dancehall|boogie|motown/],
  ['rain', /lo-?fi|sad|jazz|blues|trip hop|bedroom|slowcore|chillhop|torch|bossa/],
  ['smoke', /hip hop|rap|trap|drill|r&b|r and b|neo soul|soul|grime|cloud/],
  ['aurora', /ambient|classical|piano|soundtrack|score|post-rock|new age|choral|orchestra|dream pop|gospel|worship/],
  ['coast', /reggae|surf|tropical|beach|yacht|chill|dub|soft rock/],
  ['meadow', /folk|country|americana|acoustic|singer-songwriter|bluegrass|indie|celtic/],
  ['drive', /pop|electronic/], ['ember', /rock/],
];
const WORDS = [
  ['warp', /\b(space|galaxy|cosmic|universe|rocket|astro\w*|orbit|star ?boy|interstellar|light ?speed)\b/i],
  ['plasma', /\b(electric|energy|static|lightning|thunder|power|shock|voltage)\b/i],
  ['frost', /\b(snow|winter|christmas|cold|frozen|ice|icy|freeze)\b/i],
  ['rain', /\b(rain|rainy|cry|crying|tears?|lonely|alone|blue|goodbye|miss|umbrella)\b/i],
  ['ember', /\b(fire|burn|burning|hell|blood|rage|war|flames?|kill)\b/i],
  ['aurora', /\b(stars?|moon|sky|heaven|dreams?|angels?)\b/i],
  ['coast', /\b(sea|ocean|waves?|beach|island|summer|river|water|swim)\b/i],
  ['disco', /\b(dance|dancing|disco|party|groove|move|boogie)\b/i],
  ['drive', /\b(drive|driving|car|highway|city|neon|midnight|speed|lights)\b/i],
  ['meadow', /\b(sun|sunflower|home|field|flowers?|garden|honey|golden|morning)\b/i],
  ['smoke', /\b(smoke|high|money|slow|velvet|ghost|devil)\b/i],
];
export const sceneFromWords = s => WORDS.find(([, re]) => re.test(s))?.[0];
export function mood(track, genres = [], pal) {
  for (const [s, re] of WORDS.slice(0, 3)) if (re.test(track.title)) return s;
  if (track.mood) return track.mood;
  // The most specific genre rule wins, so "k-pop" beats "pop".
  const g = genres.join(' | ').toLowerCase();
  if (g) for (const [s, re] of GENRES) if (re.test(g)) return s;
  for (const [s, re] of WORDS) if (re.test(track.title)) return s;
  for (const [s, re] of WORDS) if (re.test(track.album)) return s;
  if (!pal) return 'aurora';
  const [h, sat, l] = pal.hsl;
  if (sat < .15) return l < .35 ? 'smoke' : 'rain';
  if (h < 25 || h > 340) return l < .35 ? 'ember' : 'drive';
  if (h < 70) return 'meadow';
  if (h < 170) return 'aurora';
  if (h < 215) return 'coast';
  if (h < 260) return 'rain';
  return 'drive';
}

export function rgbToHsl([r, g, b]) {
  r /= 255; g /= 255; b /= 255;
  const M = Math.max(r, g, b), m = Math.min(r, g, b), d = M - m, l = (M + m) / 2;
  if (!d) return [0, 0, l];
  const h = M === r ? ((g - b) / d + 6) % 6 : M === g ? (b - r) / d + 2 : (r - g) / d + 4;
  return [h * 60, d / (1 - Math.abs(2 * l - 1)), l];
}
const cache = new Map();
/** The whole cover, as a square picture the 3D scene can use: the first address that loads, or null. */
export const cover = ([src, ...rest]) => src ? new Promise(done => {
  const img = new Image(); if (!src.startsWith('data:')) img.crossOrigin = 'anonymous';
  img.onerror = () => done(cover(rest));
  img.onload = () => {
    const cv = document.createElement('canvas'), k = 512 / Math.max(img.width, img.height), w = img.width * k, h = img.height * k; cv.width = cv.height = 512;
    const x = cv.getContext('2d'); x.imageSmoothingQuality = 'high'; x.fillRect(0, 0, 512, 512); x.drawImage(img, (512 - w) / 2, (512 - h) / 2, w, h);
    try { x.getImageData(0, 0, 1, 1); done(cv); } catch { done(null); }
  };
  img.src = src;
}) : Promise.resolve(null);
const FALL = [[196, 74, 82], [240, 178, 120], [58, 28, 48]];
export function palette(src) {
  if (!src) return Promise.resolve({ c: FALL, hsl: rgbToHsl(FALL[0]) });
  if (!cache.has(src)) cache.set(src, new Promise(done => {
    const img = new Image();
    if (!src.startsWith('data:')) img.crossOrigin = 'anonymous';
    img.onerror = () => done({ c: FALL, hsl: rgbToHsl(FALL[0]) });
    img.onload = () => {
      try {
        const cv = document.createElement('canvas'); cv.width = cv.height = 40;
        const x = cv.getContext('2d', { willReadFrequently: true }); x.drawImage(img, 0, 0, 40, 40);
        const d = x.getImageData(0, 0, 40, 40).data, bins = new Map();
        for (let i = 0; i < d.length; i += 4) {
          const k = (d[i] >> 5) << 6 | (d[i + 1] >> 5) << 3 | d[i + 2] >> 5, b = bins.get(k) || [0, 0, 0, 0];
          b[0] += d[i]; b[1] += d[i + 1]; b[2] += d[i + 2]; b[3]++; bins.set(k, b);
        }
        const cs = [...bins.values()].map(b => ({ rgb: b.slice(0, 3).map(v => Math.round(v / b[3])), n: b[3] }))
          .map(c => ({ ...c, w: Math.sqrt(c.n) * (.25 + (Math.max(...c.rgb) - Math.min(...c.rgb)) / 255) })).sort((a, b) => b.w - a.w);
        const far = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
        const out = [cs[0].rgb];
        for (const min of [110, 60, 0]) for (const c of cs) if (out.length < 3 && !out.includes(c.rgb) && out.every(o => far(o, c.rgb) > min)) out.push(c.rgb);
        while (out.length < 3) out.push(out[0].map(v => Math.round(v * .5)));
        done({ c: out, hsl: rgbToHsl(out[0]) });
      } catch { done({ c: FALL, hsl: rgbToHsl(FALL[0]) }); }
    };
    img.src = src;
  }));
  return cache.get(src);
}
