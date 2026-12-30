// Full-screen ambient scenes, one small shader each, tinted with the cover's colours.
// They drift on their own clock and are deliberately not timed to the recording.
import { MORE } from './scenes.js';
import { PS2, createPS2 } from './ps2.js';
const HEAD = `precision highp float;uniform vec2 R;uniform float T;uniform vec3 A,B,C;
float h1(float n){return fract(sin(n)*43758.5453);}
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*n(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return s;}
vec3 lit(vec3 c,float l){float m=max(max(c.r,c.g),max(c.b,.05));return c/m*l;}
`;
const S = { ...MORE,
drive: `void main(){vec2 u=(gl_FragCoord.xy-.5*R)/min(R.x,R.y);float hz=-.08;vec3 a=lit(A,1.),b=lit(B,1.),d=lit(C,.22);
vec3 c;if(u.y>hz){float y=(u.y-hz);c=mix(mix(a,b,.35),d,smoothstep(0.,.75,y));vec2 s=u-vec2(0.,hz+.2);float r=length(s);
float cut=step(0.,sin((s.y-T*.02)*75.)+s.y*5.+.75);c+=a*.45*exp(-r*3.2);c=mix(c,mix(a,vec3(1.,.86,.5),smoothstep(-.25,.25,s.y)),smoothstep(.262,.256,r)*cut);
float m=hz+.03+.13*fbm(vec2(u.x*2.6+7.,1.))*smoothstep(.1,.7,abs(u.x));c=mix(c,d*.55,smoothstep(m+.003,m,u.y));
c+=step(.9975,h(floor(gl_FragCoord.xy/2.5)))*smoothstep(.3,.6,y);}
else{float z=.09/(hz-u.y);vec2 g=vec2(u.x*z*7.,z*5.+T*1.1);vec2 e=abs(fract(g)-.5);vec2 w=vec2(.03,.03)*(1.+z*1.4);
float road=smoothstep(.9,.86,abs(g.x)/1.6);float l=max(smoothstep(.5-w.x,.5,e.x),smoothstep(.5-w.y,.5,e.y));
c=d*.5+a*l*.85*exp(-z*.35)*(1.-road);c=mix(c,d*.32,road*.9);c+=vec3(1.,.93,.8)*road*smoothstep(.07,.04,abs(g.x))*step(.5,fract(g.y*.35))*exp(-z*.3);c+=a*.35*exp(-(hz-u.y)*14.);}
gl_FragColor=vec4(c,1.);}`,
rain: `vec2 drop(vec2 u,float t,float s){u*=s;float col=floor(u.x);u.y+=t*(.5+.5*h1(col))+h1(col*7.);vec2 id=floor(u*vec2(1.,.5)),f=fract(u*vec2(1.,.5))-.5;f.y*=2.;
float k=h(id);if(k<.45)return vec2(0.);vec2 p=f-vec2((k-.7)*.8,sin(t*.8+k*20.)*.25);float r=.09+.08*k;float d=smoothstep(r,r*.5,length(p*vec2(1.,.8)));
float tr=smoothstep(.035,.0,abs(p.x))*smoothstep(0.,.2,p.y)*smoothstep(.9,.1,p.y)*.35;return p*(d+tr)*3.;}
vec3 city(vec2 u){vec3 c=mix(vec3(.03,.05,.12),mix(lit(A,.34),vec3(.1,.17,.34),.7),smoothstep(.6,-.5,u.y));for(int i=0;i<26;i++){float f=float(i);vec2 p=vec2((h1(f*3.1)-.5)*2.8,(h1(f*5.7)-.62)*.9);p.x+=sin(T*.05+f)*.12;
float r=.06+.09*h1(f*9.);float d=length(u-p);float k=.55+.45*sin(T*.3+f*2.);vec3 q=h1(f*2.)<.5?lit(A,1.):(h1(f*4.)<.6?lit(B,1.):vec3(1.,.8,.5));c+=q*(smoothstep(r,r*.82,d)*.3+smoothstep(r*2.4,0.,d)*.12)*k;}return c;}
void main(){vec2 u=(gl_FragCoord.xy-.5*R)/min(R.x,R.y);vec2 o=drop(u,T*.32,5.)+drop(u+3.7,T*.5,9.)*.7+drop(u+9.1,T*.1,17.)*.4;
vec3 c=city(u-o*.55);c+=.35*max(0.,-o.x-o.y*.6)*vec3(1.);c*=.94+.1*fbm(u*3.+vec2(0.,T*.04));gl_FragColor=vec4(c,1.);}`,
coast: `void main(){vec2 u=(gl_FragCoord.xy-.5*R)/min(R.x,R.y);float hz=.06;vec3 a=lit(A,1.),b=lit(B,.95),d=lit(C,.35);vec2 sp=vec2(.16,hz+.12);
vec3 warm=mix(a,vec3(1.,.72,.42),.45),c;if(u.y>hz){float y=u.y-hz;c=mix(warm,mix(b,d,.55),smoothstep(0.,.8,y));float cl=fbm(vec2(u.x*1.6+T*.012,y*6.));c=mix(c,vec3(1.,.9,.8),smoothstep(.5,.85,cl)*.45);
float r=length(u-sp);c+=vec3(1.,.8,.5)*.35*exp(-r*4.);c=mix(c,vec3(1.,.94,.78),smoothstep(.092,.088,r));}
else{float y=hz-u.y;float z=.12/(y+.012);vec2 p=vec2(u.x*z*4.,z*6.+T*.35);float w=fbm(p+vec2(T*.12,0.))+.5*fbm(p*2.3-vec2(T*.2,0.));
c=mix(warm*.75,mix(d,vec3(.03,.22,.28),.55),smoothstep(0.,.42,y));c+=(w-.7)*.35*b;float gl=smoothstep(.28,0.,abs(u.x-sp.x+(w-.7)*.5)-y*.12);c+=vec3(1.,.82,.55)*gl*smoothstep(.72,.95,w)*1.1;}
gl_FragColor=vec4(c,1.);}`,
smoke: `void main(){vec2 u=(gl_FragCoord.xy-.5*R)/min(R.x,R.y)*1.5;float t=T*.07;vec2 q=vec2(fbm(u+vec2(0.,-t)),fbm(u+vec2(5.2,1.3-t*.7)));vec2 r=vec2(fbm(u+3.*q+vec2(1.7,9.2-t*1.6)),fbm(u+3.*q+vec2(8.3,2.8+t)));
float f=fbm(u+3.2*r);vec3 c=mix(lit(C,.09),lit(A,.75),smoothstep(.25,.8,f));c=mix(c,lit(B,.95),smoothstep(.45,.95,length(q)*r.x*1.5));c+=vec3(1.,.9,.85)*pow(max(0.,f-.45),2.)*1.6;c*=1.25-.45*length(u)/1.5;gl_FragColor=vec4(c,1.);}`,
ember: `void main(){vec2 u=(gl_FragCoord.xy-.5*R)/min(R.x,R.y);float y=u.y+.5*R.y/min(R.x,R.y);vec3 hot=mix(lit(A,1.),vec3(1.,.36,.08),.6);float f=fbm(vec2(u.x*3.,y*2.-T*.9)+fbm(u*4.-vec2(0.,T*.7)));
float fl=smoothstep(.12,.75,f*1.15-y*.72+.16);vec3 c=lit(C,.07)+hot*.16*fbm(u*2.-vec2(T*.03,T*.12));c=mix(c,hot,fl);c=mix(c,vec3(1.,.82,.35),smoothstep(.5,1.,fl)*smoothstep(.6,0.,y));
for(int i=0;i<34;i++){float k=float(i),s=.09+.16*h1(k*2.3),life=fract(h1(k)+T*s);vec2 p=vec2((h1(k*7.7)-.5)*2.6+sin(T*.9+k)*.09*life,-.55*R.y/min(R.x,R.y)+life*1.35*R.y/min(R.x,R.y));float d=length(u-p);c+=mix(hot,vec3(1.,.75,.3),h1(k*3.))*(.0016/(d*d*9.+.0009))*.11*(1.-life)*(.5+.5*sin(T*7.+k*4.));}
gl_FragColor=vec4(c,1.);}`,
aurora: `void main(){vec2 u=(gl_FragCoord.xy-.5*R)/min(R.x,R.y);vec3 c=mix(lit(C,.16),vec3(.01,.02,.05),smoothstep(-.4,.7,u.y));vec2 g=gl_FragCoord.xy/max(2.,R.y/420.);float s=h(floor(g));c+=step(.9965,s)*(.45+.55*sin(T*1.3+s*900.));
for(int i=0;i<4;i++){float k=float(i);float x=u.x*1.1+k*2.3;float b=-.16+k*.11+.2*(fbm(vec2(x+T*.045,k*3.+T*.03))-.5)*2.;float y=u.y-b;float ray=.45+.75*n(vec2(x*16.+fbm(vec2(x*3.,T*.1))*5.,T*.25+k));
float v=smoothstep(-.02,.03,y)*exp(-y*4.6)*ray;c+=mix(mix(lit(A,.8),vec3(.25,1.,.7),.35),lit(B,.9),clamp(y*2.6+k*.13,0.,1.))*v*.62;}
float m=-.36+.12*fbm(vec2(u.x*2.4,3.))+.03*fbm(vec2(u.x*14.,8.));c=mix(c,lit(C,.05),smoothstep(m+.004,m,u.y));gl_FragColor=vec4(c,1.);}`,
disco: `void main(){vec2 u=(gl_FragCoord.xy-.5*R)/min(R.x,R.y);vec3 a=lit(A,.9),b=lit(B,1.);vec2 p=u-vec2(0.,.12);float r=length(p),an=atan(p.y,p.x);vec3 c=mix(a*.5,lit(C,.14),smoothstep(.1,1.,r));
float bm=pow(max(0.,sin(an*7.+T*.25)),6.)+pow(max(0.,sin(an*5.-T*.18)),8.);c+=mix(a,b,.5+.5*sin(an*2.+T*.1))*bm*.32*smoothstep(1.3,.15,r);
vec2 q=vec2(an*4.-T*.35,log(r+.02)*4.5);vec2 id=floor(q),f=fract(q)-.5;float k=h(id);c+=mix(b,vec3(1.),.4)*smoothstep(.2,.08,length(f))*step(.62,k)*(.35+.5*sin(T*1.1+k*40.))*smoothstep(.22,.4,r);
float br=.215;if(r<br){vec2 s=p/br;float z=sqrt(1.-dot(s,s));float la=asin(s.y),lo=atan(s.x,z)+T*.22;vec2 t=vec2(lo*7.,la*8.);vec2 ti=floor(t),e=abs(fract(t)-.5);float w=h(ti);float shine=pow(max(0.,.5+.5*sin(w*30.+T*(.6+w))),4.);
c=mix(mix(a,vec3(.75,.78,.85),.5)*(.25+.55*z),vec3(1.),shine*.8);c=mix(c,b,.25*w);c*=smoothstep(.5,.43,max(e.x,e.y))*.85+.15;}
c=mix(c,vec3(.7),smoothstep(.004,.002,abs(u.x))*step(.12+br,u.y));gl_FragColor=vec4(c,1.);}`,
meadow: `void main(){vec2 u=(gl_FragCoord.xy-.5*R)/min(R.x,R.y);vec3 a=lit(A,1.);vec3 sky=mix(vec3(1.,.84,.52),mix(lit(B,.8),vec3(.45,.68,.82),.55),smoothstep(-.1,.6,u.y));vec3 c=sky;vec2 s=u-vec2(-.17,.2);float r=length(s);c+=vec3(1.,.8,.45)*.45*exp(-r*3.);c=mix(c,vec3(1.,.96,.8),smoothstep(.085,.08,r));
c=mix(c,vec3(1.),smoothstep(.52,.85,fbm(vec2(u.x*1.8+T*.015,u.y*5.)))*.4*step(0.,u.y));
for(int i=0;i<5;i++){float k=float(i);float y=.05-k*.115+.11*(fbm(vec2(u.x*(1.1+k*.25)+k*7.,k))-.5);float w=sin(T*.9+u.x*4.+k)*.012*(1.+k*.4);float gr=.022*(1.+k*.6)*n(vec2((u.x+w*smoothstep(-.1,.1,u.y-y+.05))*(150.-k*22.),k*5.));
vec3 g=mix(mix(vec3(.93,.74,.3),a,.18),mix(vec3(.25,.33,.1),lit(C,.25),.35),k/4.6);g*=.82+.4*n(vec2(u.x*(90.-k*13.)+w*60.,(u.y-y)*16.));c=mix(c,g,smoothstep(y+gr+.002,y+gr-.002,u.y));}
for(int i=0;i<14;i++){float k=float(i);vec2 p=vec2(mod(h1(k)*3.+T*.02*(1.+h1(k*3.)),3.)-1.5,(h1(k*5.)-.55)*.9+.05*sin(T*.5+k*2.));c+=vec3(1.,.9,.6)*smoothstep(.011,0.,length(u-p))*.7;}gl_FragColor=vec4(c,1.);}`,
};
export function createVisuals(canvas) {
  const how = { antialias: false, alpha: false }, gl = canvas.getContext('webgl2', how) || canvas.getContext('webgl', how);
  const progs = {}, still = matchMedia('(prefers-reduced-motion: reduce)');
  let cur, cols = [[1, .4, .3], [1, .8, .4], [.2, .1, .3]], raf = 0, t = 30, prev = 0;
  // How much a slow phone gives up, step by step. The disc scene stays sharp and gives up shadows and mirroring first.
  const FULL = [{ dpr: 3, scale: 1 }, { dpr: 2.5, scale: .8 }, { dpr: 2, scale: .65 }, { dpr: 2, scale: .5 }],
    LITE = [{ dpr: 2, scale: .7 }, { dpr: 1.75, scale: .6 }, { dpr: 1.5, scale: .5 }, { dpr: 1.5, scale: .45 }];
  // Phones draw 30 pictures a second: these scenes move slowly, and it halves the work.
  const touch = matchMedia('(pointer: coarse)').matches;
  // The battery saver draws fewer dots, and 20 pictures a second once nobody has touched the screen for a while.
  let lite = touch, STEPS = lite ? LITE : FULL, touched = 0, tick = 16, last = 0;
  const gap = now => !touch ? 0 : lite && tick < 25 && now - touched > 20000 ? 46 : 30;
  for (const ev of ['pointerdown', 'pointermove']) addEventListener(ev, () => { touched = performance.now(); }, { passive: true });
  let pausedAt = 0, rate = 1, frozen = false, busy = false, freeT = 0;
  let step = 0, sum = 0, count = 0, calm = 0, wait = 6000, settle = 0;
  if (!gl) return { ok: false, show() {}, tell() {}, stop() {}, frame() {} };
  let tri, world, info = {};
  const setup = () => { world = null; tri = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, tri); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); };
  setup();
  function prog(name) {
    if (progs[name]) return progs[name];
    const p = gl.createProgram();
    for (const [type, src] of [[gl.VERTEX_SHADER, 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}'], [gl.FRAGMENT_SHADER, HEAD + S[name]]]) {
      const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS) && !gl.isContextLost()) console.error(name, gl.getShaderInfoLog(s));
      gl.attachShader(p, s);
    }
    gl.bindAttribLocation(p, 0, 'p'); gl.linkProgram(p);
    return progs[name] = { p, u: Object.fromEntries(['R', 'T', 'A', 'B', 'C'].map(k => [k, gl.getUniformLocation(p, k)])) };
  }
  function draw() {
    busy = false;
    const k = Math.min(devicePixelRatio || 1, PS2.includes(cur) ? STEPS[step].dpr : 1.5) * (PS2.includes(cur) ? 1 : STEPS[step].scale), w = Math.max(2, canvas.clientWidth * k | 0), hh = Math.max(2, canvas.clientHeight * k | 0);
    if (canvas.width !== w || canvas.height !== hh) { canvas.width = w; canvas.height = hh; }
    if (PS2.includes(cur)) info.head = 28 / (canvas.clientHeight || 1), info.foot = (info.bar || 0) / (canvas.clientHeight || 1);
    if (PS2.includes(cur)) return busy = !!(world ||= createPS2(gl)).draw(cur, t, cols, w, hh, still.matches ? { age: 9, spin: 0, step, lite, ...info } : { step, lite, ...info });
    const { p, u } = prog(cur);
    for (let i = 1; i < 5; i++) gl.disableVertexAttribArray(i);
    gl.disable(gl.DEPTH_TEST); gl.bindBuffer(gl.ARRAY_BUFFER, tri); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    gl.viewport(0, 0, w, hh); gl.useProgram(p);
    gl.uniform2f(u.R, w, hh); gl.uniform1f(u.T, t);
    ['A', 'B', 'C'].forEach((c, i) => gl.uniform3fv(u[c], cols[i]));
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  // Judge the speed over a second or so, never while a song is still loading, and step back up when there is room.
  function pace(now, dt, g) {
    const SLOW = touch ? g + 12 : 36, FAST = touch ? g + 5.5 : 21;
    if (now < settle || dt > 500) { sum = count = calm = 0; return; }
    sum += dt; if (++count < 45) return;
    const mean = sum / count; sum = count = 0;
    if (mean > SLOW && step < STEPS.length - 1) { step++; calm = 0; wait = Math.min(wait * 2, 120000); settle = now + 800; }
    else if (mean < FAST && step) { calm += mean * 45; if (calm > wait) { step--; calm = 0; settle = now + 800; } } else calm = 0;
  }
  function loop(now) {
    raf = requestAnimationFrame(loop);
    if (now - last < 200) tick += (now - last - tick) * .05; last = now;
    const g = gap(now), dt = now - prev; if (dt < g) return; prev = now;
    // A few seconds after a pause the scene glides to a stop and nothing is drawn until something changes.
    const rest = pausedAt && now - pausedAt > (busy ? 20000 : 3000); rate = Math.max(0, Math.min(1, rate + (rest ? -dt : dt) / 1500));
    if (rest && !rate) { cancelAnimationFrame(raf); raf = 0; frozen = true; return; }
    if (dt < 500) t += dt / 1000 * rate;
    pace(now, dt, g);
    draw(); delete info.thaw;
  }
  function thaw() { if (!frozen) return; frozen = false; rate = 0; prev = performance.now(); if (pausedAt) pausedAt = prev; info.thaw = true; raf = requestAnimationFrame(loop); }
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); cancelAnimationFrame(raf); raf = 0; });
  canvas.addEventListener('webglcontextrestored', () => {
    for (const k in progs) delete progs[k];
    setup();
    if (cur) api.show(cur);
  });
  addEventListener('resize', () => { if (cur && (still.matches || frozen) && !canvas.hidden) draw(); });
  const api = {
    ok: true,
    show(name, rgb) {
      cur = S[name] || PS2.includes(name) ? name : 'aurora';
      if (rgb) cols = rgb.map(c => c.map(v => v / 255));
      cancelAnimationFrame(raf); raf = 0; clearTimeout(freeT); if (frozen) info.thaw = true; frozen = false; rate = 1; if (pausedAt) pausedAt = performance.now();
      if (still.matches) draw(); else { prev = performance.now(); settle = prev + 4000; raf = requestAnimationFrame(loop); }
    },
    // What the figure on the disc needs to know: artist, medium, label, mood, playing, key.
    tell(o) { if (o.key != null && o.key !== info.key) settle = performance.now() + 4000; const news = Object.keys(o).some(k => k !== 'left' && o[k] !== info[k]);
      info = { ...info, ...o }; if ('playing' in o) { if (o.playing) pausedAt = 0; else pausedAt ||= performance.now(); } if (news) thaw(); },
    // Out of sight: stop at once, and soon after hand the memory back to the phone.
    stop() { cancelAnimationFrame(raf); raf = 0; frozen = false; clearTimeout(freeT); freeT = setTimeout(() => { if (raf || gl.isContextLost()) return; world?.free(); canvas.width = canvas.height = 2; }, 5000); },
    // The battery saver, on for phones unless it's switched off in Settings.
    saver(on) { if (on === lite) return; lite = on; STEPS = on ? LITE : FULL; step = 0; world?.free(); if (frozen) draw(); },
    state: () => ({ drawing: !!raf, frozen, step, lite, size: [canvas.width, canvas.height] }),
    frame(name, rgb, time) { this.stop(); clearTimeout(freeT); cur = name; cols = rgb.map(c => c.map(v => v / 255)); t = time; draw(); },
  };
  return api;
}
