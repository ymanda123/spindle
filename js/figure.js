// Finds, loads and draws an artist's figure: one small mesh with one texture, made by tools/figures.
import { FIGURES } from './figures.js';
export { FIGURES };
const esc = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
const FIND = FIGURES.flatMap(f => f.names.map(n => [f, new RegExp(`(?:^|[,&/+]|\\b(?:feat|ft|with|x|and|vs)\\b\\.?)\\s*${esc(n)}\\s*(?:$|[,&/+)\\]]|\\s(?:feat|ft|with|x|and|vs)\\b)`, 'i')]));
const first = s => { let best, at = 1e9; for (const [f, re] of FIND) { const m = re.exec(s); if (m && (m.index < at)) { best = f; at = m.index; } } return best; };
// The artist decides. Uploads often carry the artist in the title instead: "Dua Lipa - Levitating (remix)".
export const figureFor = (artist, title) => first(artist || '') || (/ [-–—] /.test(title || '') ? first(title.split(/ [-–—] /)[0]) : undefined);

const loaded = new Map();
export function loadFigure(f) {
  if (!loaded.has(f.id)) {
    const e = { id: f.id, data: null, failed: false };
    e.wait = fetch(`figures/${f.id}.bin?v=${f.v}`).then(r => { if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); }).then(async buf => {
      const [, n, m, big] = new Uint32Array(buf, 0, 4); let at = 16; const take = (T, k) => { const a = new T(buf, at, k); at += (a.byteLength + 3) & ~3; return a; };
      const d = { n, m, big, p: take(Int16Array, n * 3), nor: take(Int8Array, n * 4), uv: take(Uint16Array, n * 2), ao: take(Uint8Array, n), idx: take(big ? Uint32Array : Uint16Array, m) };
      const im = new Image(); im.src = URL.createObjectURL(new Blob([new Uint8Array(buf, at)], { type: 'image/webp' }));
      await new Promise((ok, no) => { im.onload = ok; im.onerror = no; });
      const c = document.createElement('canvas'); c.width = c.height = 1024; const x = c.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(im, 0, 0, 1024, 1024); URL.revokeObjectURL(im.src);
      d.sheet = c; e.data = d; return e;
    }).catch(() => { e.failed = true; setTimeout(() => loaded.delete(f.id), 20000); return e; });
    loaded.set(f.id, e);
    if (loaded.size > 4) loaded.delete(loaded.keys().next().value);
  }
  return loaded.get(f.id);
}

const VS = `attribute vec3 p;attribute vec4 n;attribute vec2 w;attribute float a;uniform mat4 M,V;uniform vec3 E;varying vec3 vN,vE;varying vec2 vU;varying vec2 vA;
void main(){vec4 q=M*vec4(p*1e-4,1.);vN=normalize(mat3(M[0].xyz,M[1].xyz,M[2].xyz)*n.xyz);vE=normalize(E-q.xyz);vU=w;vA=vec2(a,n.w);gl_Position=V*q;}`;
// Key light, sky and floor bounce, two coloured lights from behind, and a highlight for skin, hair and metal.
const FS = `precision mediump float;uniform sampler2D X;uniform vec3 L,A,B,G;varying vec3 vN,vE;varying vec2 vU;varying vec2 vA;
void main(){vec4 t=texture2D(X,vU,-.6);if(t.a<.42)discard;vec3 e=normalize(vE),n=normalize(vN);float d=dot(n,e);if(d<0.){n-=2.*d*e;d=-d;}
vec3 c=mix(vec3(dot(t.rgb,vec3(.3,.6,.1))),t.rgb,.9);c*=c;float k=clamp(dot(n,L)*.75+.25,0.,1.),o=vA.x;k*=k*.5+.5;vec3 li=vec3(1.12,1.06,1.)*k*mix(.55,1.,o)+(mix(G*.35+.08,vec3(.24,.24,.3),n.y*.5+.5))*o;
float r=1.-d;r*=r;float ra=max(0.,dot(n,normalize(vec3(-.8,.25,-.55)))),rb=max(0.,dot(n,normalize(vec3(.85,.3,-.45))));vec3 rim=(A*ra+B*rb)*(.35+1.5*r)*o;
vec3 h=normalize(L+e);float s=max(0.,dot(n,h)),g=vA.y;float sp=pow(s,mix(14.,70.,g))*g*(.35+g*1.3);
c=c*(li+rim*.55)+(vec3(sp)*k+rim*r*g*.45)*mix(vec3(1.),t.rgb*1.6,step(.8,g)*.6)*o;c=c/(1.+max(0.,max(c.r,max(c.g,c.b))-.7)*.7);gl_FragColor=vec4(sqrt(max(c,0.))*.97,.45);}`;

/** Draws a loaded figure with the engine's camera. */
export function figureRenderer(gl) {
  let pr; const kept = new Map(); gl.getExtension('OES_element_index_uint');
  const build = () => {
    const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS) && !gl.isContextLost()) console.error('figure', gl.getShaderInfoLog(h)); gl.attachShader(p, h); }
    ['p', 'n', 'w', 'a'].forEach((a, i) => gl.bindAttribLocation(p, i, a)); gl.linkProgram(p); const u = {}; for (const k of ['M', 'V', 'E', 'X', 'L', 'A', 'B', 'G']) u[k] = gl.getUniformLocation(p, k); return { p, u };
  };
  const upload = d => {
    const b = [d.p, d.nor, d.uv, d.ao].map(a => { const q = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, q); gl.bufferData(gl.ARRAY_BUFFER, a, gl.STATIC_DRAW); return q; }), i = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, i); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, d.idx, gl.STATIC_DRAW);
    const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, d.sheet); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    return { b, i, t };
  };
  return function (d, M, V, { eye, light, a, b, floor }) {
    pr ||= build(); let g = kept.get(d);
    if (!g) { kept.forEach(o => { o.b.forEach(q => gl.deleteBuffer(q)); gl.deleteBuffer(o.i); gl.deleteTexture(o.t); }); kept.clear(); kept.set(d, g = upload(d)); }
    const u = pr.u; gl.useProgram(pr.p); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, g.t); gl.uniform1i(u.X, 0); gl.uniformMatrix4fv(u.M, false, M); gl.uniformMatrix4fv(u.V, false, V); gl.uniform3f(u.E, ...eye); gl.uniform3f(u.L, ...light); gl.uniform3f(u.A, ...a); gl.uniform3f(u.B, ...b); gl.uniform3f(u.G, ...floor);
    [[3, gl.SHORT, false], [4, gl.BYTE, true], [2, gl.UNSIGNED_SHORT, true], [1, gl.UNSIGNED_BYTE, true]].forEach(([n, t, z], i) => { gl.enableVertexAttribArray(i); gl.bindBuffer(gl.ARRAY_BUFFER, g.b[i]); gl.vertexAttribPointer(i, n, t, z, 0, 0); }); gl.disableVertexAttribArray(4);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, g.i); gl.drawElements(gl.TRIANGLES, d.m, d.big ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT, 0);
  };
}
