// Finds, loads and draws an artist's figure: one small mesh with one texture, made by tools/figures.
import { FIGURES } from './figures.js';
import { read, split, customize } from './shape.js';
export { FIGURES };
const esc = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
const FIND = FIGURES.flatMap(f => f.names.map(n => [f, new RegExp(`(?:^|[,&/+]|\\b(?:feat|ft|with|x|and|vs)\\b\\.?)\\s*${esc(n)}\\s*(?:$|[,&/+)\\]]|\\s(?:feat|ft|with|x|and|vs)\\b)`, 'i')]));
const first = s => { let best, at = 1e9; for (const [f, re] of FIND) { const m = re.exec(s); if (m && (m.index < at)) { best = f; at = m.index; } } return best; };
// The artist decides. Uploads often carry the artist in the title instead: "Dua Lipa - Levitating (remix)".
const whose = (artist, title) => first(artist || '') || (/ [-–—] /.test(title || '') ? first(title.split(/ [-–—] /)[0]) : undefined);
// Some figures belong to one album of an artist: its name, or one of its songs, brings them out. "Donda 2" is another album.
const ALBUMS = FIGURES.filter(f => f.of).map(f => [f, new RegExp(`(?:^|[^\\w])${esc(f.album)}(?![\\w]|\\s*(?:2|ii)\\b)`, 'i'), new RegExp(`(?:^|\\s[-–—]\\s*)(?:${f.songs.map(esc).join('|')})(?:\\s*,?\\s*(?:pt|part)\\.?\\s*2)?\\s*(?:$|[([]|[-–—]\\s|(?:feat|ft)\\b)`, 'i')]);
export const figureFor = (artist, title, album) => { const f = whose(artist, title); return f && ALBUMS.find(([o, a, s]) => o.of === f.id && (a.test(album || '') || a.test(title || '') || s.test((title || '').trim())))?.[0] || f; };

// A plainer copy of a heavy mesh, for its shadow and its faint reflection: corners closer than a hair's breadth become one.
function plain(d) {
  if (d.m < 180000) return d.idx.subarray(0, d.m0);
  const seen = new Map(), to = new Uint32Array(d.n), out = [], cell = 110;
  for (let i = 0; i < d.n; i++) {
    const way = (d.nor[i * 4] > 0 ? 4 : 0) + (d.nor[i * 4 + 1] > 0 ? 2 : 0) + (d.nor[i * 4 + 2] > 0 ? 1 : 0); // Both sides of thin cloth stay apart.
    const k = ((d.p[i * 3] / cell | 0) + 512) + ((d.p[i * 3 + 1] / cell | 0) + 512) * 1024 + ((d.p[i * 3 + 2] / cell | 0) + 512) * 1048576 + ((d.uv[i * 2] >> 12) * 16 + (d.uv[i * 2 + 1] >> 12) + way * 256) * 1073741824;
    const v = seen.get(k); if (v === undefined) { seen.set(k, i); to[i] = i; } else to[i] = v;
  }
  for (let i = 0; i < d.m0; i += 3) { const a = to[d.idx[i]], b = to[d.idx[i + 1]], c = to[d.idx[i + 2]]; if (a !== b && b !== c && a !== c) out.push(a, b, c); }
  return new d.idx.constructor(out);
}

const loaded = new Map();
// The owner's own changes: my-figures.txt for everyone, and what the editor saved on this device on top of it.
export const MINE = 'spindle.mine';
let file; const theirs = () => file ||= fetch('my-figures.txt', { cache: 'no-cache' }).then(r => r.ok ? r.text() : '').then(split).catch(() => ({}));
export const saved = () => { try { return JSON.parse(localStorage.getItem(MINE)) || {}; } catch { return {}; } };
export const changesFor = async id => { const s = saved()[id]; return typeof s === 'string' ? s : (await theirs())[id] || ''; };
export const getFile = f => fetch(f).then(r => { if (!r.ok) throw new Error(`There is no file called ${f} in the app`); return r.arrayBuffer(); });
// The numbers are stored as steps from one to the next, one axis after the other.
function unpack(d) {
  const run = (a, k, out = new a.constructor(a.length)) => { const n = a.length / k; for (let j = 0, q = 0; j < k; j++) for (let i = 0, v = 0; i < n; i++) out[i * k + j] = v = v + a[q++] | 0; return out; };
  d.p = run(d.p, 3); d.nor = run(d.nor, 4); d.uv = run(d.uv, 2); d.ao = run(d.ao, 1); d.idx = run(d.idx, 1);
}
// The picture is unpacked only until the graphics chip has it; only the small file is kept.
export async function openSheet(d) {
  if (d.sheet || d.opening) return; d.opening = true;
  const im = new Image(); im.src = URL.createObjectURL(d.pic);
  try {
    await new Promise((ok, no) => { im.onload = ok; im.onerror = no; });
    const c = document.createElement('canvas'); c.width = c.height = im.width > 1024 ? 2048 : 1024; const x = c.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(im, 0, 0, c.width, c.height); d.sheet = d.paint ? d.paint(c) : c;
  } finally { URL.revokeObjectURL(im.src); d.opening = false; }
}
/** plain: the figure as it was made, without the owner's changes. */
export function loadFigure(f, plain) {
  if (!loaded.has(f.id)) {
    const e = { id: f.id, data: null, failed: false };
    e.wait = fetch(`figures/${f.id}.bin?v=${f.v}`).then(r => { if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); }).then(async buf => {
      const [tag, n, m, big] = new Uint32Array(buf, 0, 4); let at = 16; const take = (T, k) => { const a = new T(buf, at, k); at += (a.byteLength + 3) & ~3; return a; };
      const d = { id: f.id, n, m, big, p: take(Int16Array, n * 3), nor: take(Int8Array, n * 4), uv: take(Uint16Array, n * 2), ao: take(Uint8Array, n), idx: take(big ? Uint32Array : Uint16Array, m) };
      if (tag === 0x32474946) unpack(d); // 'FIG2', made by tools/figures/slim.py
      // Lenses of glasses (-.89) come last in a file; they are drawn after everything else, see-through.
      d.m0 = d.m; while (d.m0 && d.nor[d.idx[d.m0 - 1] * 4 + 3] === -113) d.m0 -= 3;
      let top = 0; for (let i = 1; i < d.p.length; i += 3) top = Math.max(top, d.p[i]); d.tall = top * 1.04e-4;
      d.pic = new Blob([new Uint8Array(buf, at)], { type: 'image/webp' }); await openSheet(d);
      const text = plain ? '' : await changesFor(f.id); let c = d; if (text) try { c = await customize(d, read(text), { getFile }); c.sheet = c.paint ? c.paint(d.sheet) : d.sheet; c.rig = null; } catch (err) { console.error('changes', err); c = d; if (!d.sheet?.width) { d.sheet = null; await openSheet(d); } }
      e.data = c; return e;
    }).catch(() => { e.failed = true; setTimeout(() => loaded.delete(f.id), 20000); return e; });
    loaded.set(f.id, e);
    if (loaded.size > 4) loaded.delete(loaded.keys().next().value);
  }
  return loaded.get(f.id);
}

// Written once for WebGL 2; on older phones the same code runs in WebGL 1 without cast shadows.
const PRE = [`#version 300 es
#define IN in
#define VOUT out
`, `#define IN attribute
#define VOUT varying
`], PREF = [`#version 300 es
precision highp float;precision highp sampler2D;
#define VIN in
#define TEX texture
out vec4 O;
`, `#extension GL_OES_standard_derivatives : enable
precision highp float;
#define VIN varying
#define TEX texture2D
#define O gl_FragColor
#define FLAT
`];
const VS = `IN vec3 p;IN vec4 n;IN vec2 w;IN float a;uniform mat4 M,V;uniform float T;VOUT vec3 P,N;VOUT vec2 U;VOUT vec2 A;
// Juice in a glass (-.82) and the ice in it (-.85): w holds the angle and how much the spot moves, a the distance from the middle. The surface tips to and fro and ripples; the cubes ride on it, bob and drift.
void main(){vec3 o=p*1e-4;if(n.w<-.8&&n.w>-.87){float h=w.x*6.2832,g=.75+.25*sin(T*.43);o.y+=w.y*a*g*(.0046*(cos(h)*sin(T*2.7)+sin(h)*sin(T*2.2+1.))+.0011*sin(h*3.+T*5.3));if(n.w<-.835)o+=vec3(.0016*sin(T*.9+h*3.),.0011*sin(T*1.9+h*2.),.0016*cos(T*.7+h*5.));}vec4 q=M*vec4(o,1.);P=q.xyz;N=mat3(M[0].xyz,M[1].xyz,M[2].xyz)*n.xyz;U=w;A=vec2(a,n.w);gl_Position=V*q;}`;
// How much of the key light reaches a point, softened at the edges.
const SHADE = `uniform float Q;uniform sampler2D Z;uniform mat4 S;float lit(vec3 q,float soft){
#ifdef FLAT
return 1.;
#else
vec3 c=(S*vec4(q,1.)).xyz*.5+.5;if(any(lessThan(c.xy,vec2(.01)))||any(greaterThan(c.xy,vec2(.99))))return 1.;float s=0.,g=fract(sin(dot(gl_FragCoord.xy,vec2(12.99,78.23)))*43758.5)*6.283;
for(int i=0;i<16;i++){float k=float(i),r=sqrt((k+.5)/Q)*soft,a=k*2.4+g;s+=step(c.z,texture(Z,c.xy+vec2(cos(a),sin(a))*r).r);if(k+1.5>Q)break;}return s/Q;
#endif
}`;
// Skin, cloth, leather and metal under a soft key light, two coloured lights from behind and a dim room.
// H is how solid the figure is: below the rising line it is real, above it is a hologram.
const FS = `uniform sampler2D X;uniform vec3 E,L,CA,CB,G,HC;uniform vec4 B;uniform float H,F,T,R;uniform vec2 J;VIN vec3 P,N;VIN vec2 U;VIN vec2 A;
${SHADE}
float h2(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
float ggx(vec3 n,vec3 v,vec3 l,float r){vec3 h=normalize(v+l);float a=r*r,nh=max(dot(n,h),0.),nl=max(dot(n,l),0.),nv=max(dot(n,v),.05),d=nh*nh*(a*a-1.)+1.,k=(r+1.)*(r+1.)/8.;return min(a*a/(3.1416*d*d)*nl/(4.*(nl*(1.-k)+k)*(nv*(1.-k)+k)),8.);}
vec3 room(vec3 d,float r){float w=.08+r*.9;vec3 c=mix(G*.10,vec3(.05,.05,.065),smoothstep(-.4,.5,d.y));c+=vec3(1.,.95,.88)*1.5*smoothstep(.80-w,.80+w*.35,dot(d,L))/(1.+r*3.);
c+=CA*.9*smoothstep(.72-w,.74+w*.4,dot(d,normalize(vec3(-.85,.3,-.4))))/(1.+r*2.);return c+CB*.9*smoothstep(.72-w,.74+w*.4,dot(d,normalize(vec3(.88,.32,-.35))))/(1.+r*2.);}
void main(){float mk=1.;vec4 t=TEX(X,U,-.7);if(t.a<(H<1.?.42:.12))discard;t.rgb*=mix(vec3(1.),(1.+.45*J.x)*vec3(1.+.10*J.y,1.,1.-.22*J.y),step(-.4,A.y)*step(A.y,-.05));vec3 v=normalize(E-P),n=normalize(N);if(dot(n,v)<0.)n-=2.*dot(n,v)*v;
if(R>0.){float k=(E.y-R+1.)/(E.y-P.y);vec3 q=E+(P-E)*k;if(length(q.xz)>1.84)discard;mk=mix(.06,1.,smoothstep(B.w-.008,B.w+.008,length(q.xz)));}
float m=abs(A.y),ph=step(A.y,-.45),sk=step(A.y,-.05)*(1.-ph),me=step(.93,m),ey=step(.87,m)*step(m,.92);float lum=dot(t.rgb,vec3(.3,.6,.1));
float hh=lum*mix(.010,.0025,sk);vec3 dx=dFdx(P),dy=dFdy(P);vec3 c1=cross(dy,n),c2=cross(n,dx);float dt=dot(dx,c1);
vec2 ux=dFdx(U),uy=dFdy(U);float l0=dot(TEX(X,U,.6).rgb,vec3(.3,.6,.1)),lx=dot(TEX(X,U+ux,.6).rgb,vec3(.3,.6,.1))-l0,ly=dot(TEX(X,U+uy,.6).rgb,vec3(.3,.6,.1))-l0;
if(m<.55){vec3 g=sign(dt)*(dFdx(hh)*c1+dFdy(hh)*c2);n=normalize(max(abs(dt),1e-9)*n-clamp(g/max(abs(dt),1e-9),-1.2,1.2)*abs(dt));}
vec3 al=pow(t.rgb,vec3(2.2));al*=mix(vec3(.9),vec3(1.04,.98,.95),sk);float ro=mix(mix(.86,.20,smoothstep(.08,.85,m)),.46,sk),ao=mix(A.x,max(A.x,.75),ey);al=mix(al,min(al*1.5,1.),ey);
float nl=dot(n,L),sh=lit(P+n*.025,.0045);vec3 wr=mix(vec3(.12),vec3(.42,.20,.14),sk);vec3 kd=clamp((nl+wr)/(1.+wr),0.,1.);kd*=kd*.35+.65;vec3 ss=mix(vec3(sh),pow(vec3(sh+.001),vec3(.62,.95,1.05)),sk);
vec3 la=normalize(vec3(-.85,.30,-.42)),lb=normalize(vec3(.88,.32,-.35)),lf=normalize(vec3(-.55,.35,.75));
vec3 K=vec3(1.,.95,.89)*1.75;vec3 d=K*kd*ss+(CA*.9*max(0.,dot(n,la)+.12)+CB*.9*max(0.,dot(n,lb)+.12))*(.3+.7*ao)+vec3(.62,.68,.85)*.34*max(0.,dot(n,lf)*.6+.4)*ao+mix(G*.16,vec3(.17,.17,.21),n.y*.5+.5)*ao;
float nv=max(dot(n,v),0.),fr=pow(1.-nv,5.);vec3 f0=mix(vec3(.04),max(al,vec3(.04)),me),f1=f0+(1.-f0)*fr*(1.-ro*.75);
vec3 sp=K*1.2*ggx(n,v,L,ro)*sh*(f0+.02)+CA*2.*ggx(n,v,la,ro)*ao*(f0+.02)+CB*2.*ggx(n,v,lb,ro)*ao*(f0+.02)+sk*K*.5*ggx(n,v,L,.28)*sh*.03;
vec3 c=al*(1.-me)*d*(1.-f1)+sp+room(reflect(-v,n),ro)*f1*mix(.45,1.,ao)*(1.+2.*me);
c*=.62;c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);c=pow(clamp(c,0.,1.),vec3(1./2.2));c=mix(vec3(dot(c,vec3(.3,.6,.1))),c,.86)*.95;
// A figure made from a picture carries the picture's own light, so the room only shades it a little and rims it.
if(ph>.5){float k=.70+.36*smoothstep(-.5,.9,nl)*mix(.55,1.,sh);k*=mix(.80,1.03,A.x);vec3 q=pow(t.rgb,vec3(1.04));c=q*k*mix(vec3(1.),vec3(1.03,1.,.96),.6)+(CA*pow(max(dot(n,la),0.),2.)+CB*pow(max(dot(n,lb),0.),2.))*(.10+.45*pow(1.-nv,2.5))*(lum*.8+.2)*A.x;
// Leather on such a figure (-.75): folds catch the key light and both coloured lights, so the shine moves as the disc turns.
float le=smoothstep(-.64,-.71,A.y)*smoothstep(-.9,-.8,A.y);if(le>.01){vec3 g=sign(dt)*(lx*c1+ly*c2)*.012;vec3 m2=normalize(max(abs(dt),1e-9)*n-clamp(g/max(abs(dt),1e-9),-.7,.7)*abs(dt));float dk=1.-smoothstep(.30,.55,lum);
vec3 sh2=(K*.17*ggx(m2,v,L,.40)*(.35+.65*sh)+K*.17*ggx(m2,v,lf,.46)+CA*.22*ggx(m2,v,la,.40)+CB*.22*ggx(m2,v,lb,.40))*A.x+room(reflect(-v,m2),.42)*(.09+.40*pow(1.-max(dot(m2,v),0.),4.))*A.x;c+=le*dk*sh2;}}
// Living skin on such a figure (-.5): a thin uneven shine over the pores that slides as the disc turns.
if(A.y<-.45&&A.y>-.55){vec3 g=sign(dt)*(lx*c1+ly*c2)*.003;vec3 m2=normalize(max(abs(dt),1e-9)*n-clamp(g/max(abs(dt),1e-9),-.5,.5)*abs(dt));float w=mix(.55,1.15,smoothstep(.12,.45,lum));
c+=w*A.x*(K*.026*ggx(m2,v,L,.42)*(.4+.6*sh)+K*.016*ggx(m2,v,lf,.50)+CA*.045*ggx(m2,v,la,.42)+CB*.045*ggx(m2,v,lb,.42)+room(reflect(-v,m2),.5)*(.008+.07*pow(1.-max(dot(m2,v),0.),4.)));}
// Strands of hair: N runs along the strand, so the shine slides over the waves as the disc turns.
if(A.y<-.9){vec3 h=normalize(N);float sn=sqrt(max(0.,1.-pow(dot(h,L),2.))),sj=fract(U.y*91.7+U.x*571.3)*.12-.06;vec3 hv=normalize(L+v);float a1=dot(h,hv)+.06+sj,a2=dot(h,hv)-.12+sj;
float s1=pow(max(0.,1.-a1*a1),90.),s2=pow(max(0.,1.-a2*a2),26.);vec3 q=pow(t.rgb,vec3(1.04));c=q*(.42+.62*sn*mix(.45,1.,sh))*A.x+(vec3(1.,.86,.74)*s1*.12+q*s2*.55)*sh*A.x*A.x;
c+=(CA*pow(max(0.,1.-pow(dot(h,normalize(la+v)),2.)),30.)*max(0.,dot(-v,la)+.6)+CB*pow(max(0.,1.-pow(dot(h,normalize(lb+v)),2.)),30.)*max(0.,dot(-v,lb)+.6))*.10*A.x;}
// A glass of juice: the drink glows and swirls, the ice is pale, the glass (-.88) shows only its edges and glints (A.x is how solid it is).
float ga=1.;
// Lenses of glasses (-.89): clear, with a polished edge (A.x), with soft bars of light that slide across as the disc turns, stronger towards the edges.
if(A.y<-.886&&A.y>-.895){vec3 r=reflect(-v,n);float s=r.x+r.y*.55,f=pow(1.-nv,3.),q=smoothstep(.30,.34,s)*smoothstep(.50,.46,s)+.6*smoothstep(.54,.57,s)*smoothstep(.63,.60,s)+.8*smoothstep(-.40,-.36,s)*smoothstep(-.22,-.26,s);vec3 g=min(K*.2*ggx(n,v,L,.12)*sh+CA*.3*ggx(n,v,la,.12)+CB*.3*ggx(n,v,lb,.12),vec3(1.));
float w=q*.36;ga=clamp(.05+w+f*.45+dot(g,vec3(.09)),0.,.6);float e=smoothstep(.1,1.,A.x);ga=max(ga,e*.75);c=mix(vec3(.62,.70,.80),vec3(1.,.99,.97),clamp(w*3.+dot(g,vec3(.5)),0.,1.))+(CA+CB)*.10*f;c=mix(c,vec3(.80,.89,.95)*(.72+.28*n.y),e*.8);}
else if(A.y<-.8&&A.y>-.895){vec3 gl=K*.5*ggx(n,v,L,.16)*sh+CA*.6*ggx(n,v,la,.2)+CB*.6*ggx(n,v,lb,.2)+K*.12*ggx(n,v,lf,.2);float f=pow(1.-nv,2.);
if(A.y>-.835){float s=vn(n.xz*2.4+vec2(T*.35,P.y*34.-T*.5)),b=vn(n.xz*5.+vec2(-T*.5,P.y*70.+T*.8));c=mix(vec3(.80,.66,.10),vec3(1.,.93,.42),.25+.55*s+.25*b)*(.72+.30*max(nl,0.)*sh+.10*smoothstep(.6,.9,n.y))+(CA+CB)*.10*f+gl*.35;}
else if(A.y>-.865)c=mix(vec3(.90,.88,.74),vec3(1.),smoothstep(.2,.9,n.y))*(.66+.34*max(nl,0.)*sh)+gl*.6+f*.12;
else{ga=clamp(f*.72+A.x*.6+dot(gl,vec3(.4)),0.,1.);if(ga<.26)discard;c=mix(vec3(.50,.56,.62),vec3(.92,.96,1.),clamp(f+A.x*.25,0.,1.))*.8+(CA+CB)*.12*f+gl;}}
float a=clamp((t.a-.42)/max(fwidth(t.a),.02)+.5,0.,1.);if(H<1.){float y=(P.y-B.x)/B.y+.035*(vn(P.xz*9.+P.y*5.)-.5),f=H*1.14-.07,s=smoothstep(f+.012,f-.012,y),e=exp(-pow((y-f)/.022,2.))*smoothstep(0.,.05,H);
float rim=pow(1.-nv,1.6),ln=.72+.28*sin(P.y*190.-T*5.),bd=smoothstep(.93,1.,sin(P.y*2.2-T*1.7));vec3 o=mix(HC,vec3(lum)*1.1+HC*.25,.35)*(.16+lum*.75)*ln+HC*(rim*1.05+.16*bd+.05);
c=mix(o,c,s)+(HC*.8+.35)*e;a=mix(clamp(.34+rim*.6+lum*.35,0.,.92)*F,1.,s);}a*=ga;
if(R>0.){a*=mk*B.z*exp(-max(0.,R-1.-P.y)*.85);}O=vec4(c,a);}`;
const GROUND = [`IN vec3 p;uniform mat4 V;uniform float Y;VOUT vec3 P;void main(){P=vec3(p.x*1.86,Y,p.y*1.86);gl_Position=V*vec4(P,1.);}`,
  `uniform float H;VIN vec3 P;
${SHADE}
void main(){float r=length(P.xz);if(r>1.855)discard;O=vec4(0.,0.,.01,(1.-lit(P,.012))*.62*H*smoothstep(1.855,1.7,r));}`];

/** Draws a loaded figure with the engine's camera: its shadow, its reflection in the disc, then itself. */
export function figureRenderer(gl, scene) {
  const two = typeof WebGL2RenderingContext !== 'undefined' && gl instanceof WebGL2RenderingContext, e = two ? 0 : 1; let SZ = 1536; let pr, gr, map, quad; const kept = new Map(); if (!two) { gl.getExtension('OES_element_index_uint'); gl.getExtension('OES_standard_derivatives'); }
  const build = (vs, fs) => {
    const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, PRE[e] + vs], [gl.FRAGMENT_SHADER, PREF[e] + fs]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS) && !gl.isContextLost()) console.error('figure', gl.getShaderInfoLog(h)); gl.attachShader(p, h); }
    ['p', 'n', 'w', 'a'].forEach((a, i) => gl.bindAttribLocation(p, i, a)); gl.linkProgram(p); const u = {}; for (const k of 'MVEXLGHFTRSZBYQJ'.split('').concat('CA', 'CB', 'HC')) u[k] = gl.getUniformLocation(p, k); return { p, u };
  };
  const upload = d => {
    const b = [d.p, d.nor, d.uv, d.ao].map(a => { const q = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, q); gl.bufferData(gl.ARRAY_BUFFER, a, gl.STATIC_DRAW); return q; }), i = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, i); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, d.idx, gl.STATIC_DRAW);
    const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, d.sheet); gl.generateMipmap(gl.TEXTURE_2D); d.sheet.width = d.sheet.height = 0; d.sheet = null; gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    const x = gl.getExtension('EXT_texture_filter_anisotropic'); if (x) gl.texParameterf(gl.TEXTURE_2D, x.TEXTURE_MAX_ANISOTROPY_EXT, 4); return { b, i, t };
  };
  const mapTarget = () => { const t = gl.createTexture(), f = gl.createFramebuffer(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, SZ, SZ); for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, t, 0); return { t, f }; };
  // The key light's own view of the disc and whoever sits on it.
  const lightView = (L, y) => { const n = v => { const l = Math.hypot(...v); return v.map(a => a / l); }, x = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], f = n(L), r = n(x([0, 1, 0], f)), u = x(f, r), c = [0, y + .9, 0], k = 1 / 2.35, d = v => -(v[0] * c[0] + v[1] * c[1] + v[2] * c[2]) * k; return new Float32Array([r[0] * k, u[0] * k, -f[0] * k, 0, r[1] * k, u[1] * k, -f[1] * k, 0, r[2] * k, u[2] * k, -f[2] * k, 0, d(r), d(u), -d(f), 1]); };
  /** o: eye, light, a, b, floor (colours), y (height of the disc), holo (colour), tall (height), solid 0..1, mirror 0..1 (how strongly the disc reflects), matte (radius of a label that doesn't), fade 0..1, t, step 0..3 (how much a slow phone leaves out), under() redraws the disc for depth only */
  const drop = () => { kept.forEach(o => { o.b.forEach(q => gl.deleteBuffer(q)); gl.deleteBuffer(o.i); if (o.low) gl.deleteBuffer(o.low.i); gl.deleteTexture(o.t); }); kept.clear(); };
  const free = () => { drop(); if (map) { gl.deleteTexture(map.t); gl.deleteFramebuffer(map.f); map = null; } };
  return Object.assign(function (d, M, V, o) {
    pr ||= build(VS, FS); let g = kept.get(d);
    if (!g) { if (!d.sheet) { openSheet(d).catch(() => {}); return; } drop(); kept.set(d, g = upload(d)); }
    const few = o.lite && (g.low ||= (() => { const a = plain(d), i = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, i); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, a, gl.STATIC_DRAW); return { i, m: a.length }; })());
    const taps = (o.lite ? [9, 6, 4, 4] : [16, 9, 6, 4])[o.step || 0], u = pr.u, SV = lightView(o.light, o.y), mesh = () => { [[3, gl.SHORT, false], [4, gl.BYTE, true], [2, gl.UNSIGNED_SHORT, true], [1, gl.UNSIGNED_BYTE, true]].forEach(([n, t, z], i) => { gl.enableVertexAttribArray(i); gl.bindBuffer(gl.ARRAY_BUFFER, g.b[i]); gl.vertexAttribPointer(i, n, t, z, 0, 0); }); gl.disableVertexAttribArray(4); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, g.i); };
    const go = () => gl.drawElements(gl.TRIANGLES, d.m0, d.big ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT, 0), lenses = () => { if (d.m0 === d.m) return; blend(); gl.depthMask(false); gl.drawElements(gl.TRIANGLES, d.m - d.m0, d.big ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT, d.m0 * (d.big ? 4 : 2)); gl.depthMask(true); }, rough = () => { if (!few) return go(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, few.i); gl.drawElements(gl.TRIANGLES, few.m, d.big ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT, 0); }, hide = f => { gl.colorMask(false, false, false, false); f(); gl.colorMask(true, true, true, true); };
    const set = (M, V, R) => { gl.useProgram(pr.p); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, R < 0 ? null : map?.t || null); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, g.t); gl.uniform1i(u.X, 0); gl.uniform1i(u.Z, 1); gl.uniformMatrix4fv(u.M, false, M); gl.uniformMatrix4fv(u.V, false, V); gl.uniformMatrix4fv(u.S, false, SV); gl.uniform3f(u.E, ...o.eye); gl.uniform3f(u.L, ...o.light); gl.uniform3f(u.CA, ...o.a); gl.uniform3f(u.CB, ...o.b); gl.uniform3f(u.G, ...o.floor); gl.uniform3f(u.HC, ...o.holo); gl.uniform4f(u.B, o.y, o.tall, o.mirror ?? .30, o.matte || -1); gl.uniform1f(u.H, o.solid); gl.uniform1f(u.F, o.fade); gl.uniform1f(u.T, o.t); gl.uniform1f(u.R, R > 0 ? R : 0); gl.uniform1f(u.Q, taps); gl.uniform2f(u.J, ...(d.tint || [0, 0])); mesh(); };
    if (two && o.solid > 0) { const sz = o.lite ? 1024 : 1536; if (map && sz !== SZ) { gl.deleteTexture(map.t); gl.deleteFramebuffer(map.f); map = null; } SZ = sz; map ||= mapTarget(); gl.bindFramebuffer(gl.FRAMEBUFFER, map.f); gl.viewport(0, 0, SZ, SZ); gl.clear(gl.DEPTH_BUFFER_BIT); set(M, SV, -1); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.5, 3); rough(); gl.disable(gl.POLYGON_OFFSET_FILL); scene(); }
    const blend = () => { gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE); };
    gl.clear(gl.DEPTH_BUFFER_BIT); gl.depthFunc(gl.LEQUAL);
    // Mirrored in the polished disc.
    const I = new Float32Array(M); for (const i of [1, 5, 9]) I[i] *= -1; I[13] = 2 * o.y - M[13]; if (!(o.step > 1)) { set(I, V, 1 + o.y); hide(rough); blend(); rough(); } blend();
    if (two && o.solid > 0) { gr ||= build(...GROUND); quad ||= (() => { const q = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, q); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 0, 1, -1, 0, -1, 1, 0, 1, 1, 0]), gl.STATIC_DRAW); return q; })(); gl.disable(gl.DEPTH_TEST); gl.useProgram(gr.p); for (let i = 1; i < 5; i++) gl.disableVertexAttribArray(i); gl.enableVertexAttribArray(0); gl.bindBuffer(gl.ARRAY_BUFFER, quad); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0); gl.uniformMatrix4fv(gr.u.V, false, V); gl.uniformMatrix4fv(gr.u.S, false, SV); gl.uniform1i(gr.u.Z, 1); gl.uniform1f(gr.u.Y, o.y + .012); gl.uniform1f(gr.u.H, o.solid); gl.uniform1f(gr.u.Q, o.step ? taps : 16); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.enable(gl.DEPTH_TEST); }
    gl.disable(gl.BLEND); gl.clear(gl.DEPTH_BUFFER_BIT); hide(o.under); set(M, V, 0); if (o.solid < 1) { hide(go); blend(); } else if (two) gl.enable(gl.SAMPLE_ALPHA_TO_COVERAGE); go(); gl.disable(gl.SAMPLE_ALPHA_TO_COVERAGE); lenses(); gl.disable(gl.BLEND); gl.depthFunc(gl.LESS); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, null); gl.activeTexture(gl.TEXTURE0);
  }, {
    free,
    /** For the editor: the same figure with its corners moved. */
    moved(d) { const g = kept.get(d); if (g) [d.p, d.nor].forEach((a, i) => { gl.bindBuffer(gl.ARRAY_BUFFER, g.b[i]); gl.bufferSubData(gl.ARRAY_BUFFER, 0, a); }); },
  });
}
