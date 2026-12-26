// Space, energy and winter-light scenes. Same uniforms and helpers as visuals.js.
// Nothing here strobes: bright parts drift and fade, they never flash the whole screen.
const U = 'vec2 u=(gl_FragCoord.xy-.5*R)/min(R.x,R.y);';
const STARS = 'float star(vec2 g,float th){vec2 i=floor(g),f=fract(g)-.5;float s=h(i);vec2 o=vec2(h(i+3.1),h(i+7.7))-.5;return step(th,s)*smoothstep(.22,0.,length(f-o*.6))*(.55+.45*sin(T*(.5+s)+s*600.));}\n';
export const MORE = {
warp: `void main(){${U}u-=.06*vec2(sin(T*.17),cos(T*.13));float r=length(u)+1e-4,a=atan(u.y,u.x)/6.28318+.5;vec2 dir=u/r;
float w=fbm(dir*1.6+vec2(log(r)*.9-T*.22,T*.03)),w2=fbm(dir*2.7+vec2(4.-T*.15,log(r)*1.3-T*.3));
vec3 c=mix(vec3(.004,.008,.03),lit(A,.55),smoothstep(.42,.85,w)*smoothstep(0.,.5,r));c+=lit(B,.6)*smoothstep(.5,.95,w2)*smoothstep(.03,.45,r)*.8;
for(int i=0;i<6;i++){float k=float(i),N=46.+k*23.,x=a*N+k*.37,id=mod(floor(x),N),s=h1(id*1.7+k*91.);float d=fract(s*13.+T*(.1+.16*h1(id+k*7.)));float p=.015+pow(d,2.6)*1.5,l=.01+p*.42*d;
float e=abs(fract(x)-.5)/N*6.28318*r;float b=smoothstep(.0011+.0035*d,0.,e)*smoothstep(p-l,p,r)*smoothstep(p+.004+.01*d,p,r)*smoothstep(0.,.12,d);
c+=b*mix(vec3(.75,.88,1.),mix(lit(A,1.),lit(B,1.),h1(id*3.)),.35)*1.7;}
c+=mix(vec3(.7,.85,1.),lit(A,1.),.3)*(.018/(r+.02)+.35*exp(-r*7.));gl_FragColor=vec4(1.-exp(-c*1.5),1.);}`,

plasma: `vec3 arc(vec2 v,float k){float an=(k+.5)/10.*3.1416+.22*sin(T*.23+k*2.1);vec2 d=vec2(cos(an),sin(an));float s=dot(v,d),q=v.x*d.y-v.y*d.x;if(s<0.)return vec3(0.);
float L=.2+.42*n(vec2(T*.35,k*9.));float o=(n(vec2(s*5.-T*.7,k*11.))-.5)*.75*s+(n(vec2(s*19.-T*1.7,k*5.))-.5)*.09*smoothstep(0.,.2,s);vec3 ch=vec3(-1.,0.,1.);vec3 e=abs(q-o-ch*s*s*.045);return (.003/(e+.0017)+.09*exp(-e*30.))*smoothstep(vec3(L)+ch*.05,vec3(L*.35),vec3(s))*(.35+.65*n(vec2(k*3.,T*.8)));}
void main(){${U}float hz=-.1;vec2 v=(u-vec2(0.,hz))*.62;float under=step(v.y,0.);v.y=abs(v.y);vec2 z=v;if(under>.5){v.y*=1.15;v.x+=(n(vec2(v.y*40.,T*.6))-.5)*.035;}
vec3 e=vec3(0.);for(int i=0;i<10;i++){float k=float(i);e+=arc(v,k);}
float r=length(v),an=atan(v.y,v.x);float ray=pow(n(vec2(an*17.,T*.45))*.6+n(vec2(an*43.,T*.7+9.))*.5,3.);float wv=fbm(vec2(an*5.,r*7.-T*.5));e+=ray*exp(-r*8.)*1.1+pow(max(0.,1.-abs(wv-.5)*9.),3.)*exp(-r*5.)*1.3+.7*exp(-r*8.)+.02/(r+.03)*exp(-r*3.);
vec3 tint=mix(vec3(.62,.84,1.),lit(A,1.),.32);vec3 c=e*tint;c+=mix(lit(B,.5),tint*.4,.5)*exp(-r*2.4)*pow(fbm(v*4.5+vec2(T*.05,-T*.08)),2.)*1.3;
c*=mix(1.,.3*exp(-z.y*2.6),under);c+=tint*.12*exp(-abs(u.y-hz)*160.)*exp(-abs(u.x)*4.);gl_FragColor=vec4(1.-exp(-c*1.35),1.);}`,

orb: `${STARS}void main(){${U}float br=.415+.006*sin(T*.4);vec2 p=(u-vec2(0.,.03))/br;p+=.018*(vec2(n(p*2.+T*.15),n(p*2.+7.-T*.13))-.5);float r=length(p);
vec3 a=mix(lit(A,1.),vec3(.12,.75,1.),.5),b=mix(lit(B,1.),vec3(.05,.2,1.),.55),g=lit(C,.7);float psi=abs(p.x)*(1.-r*r)*2.6;
float ph=psi*21.-T*.9+p.y*(1.1+.4*sin(T*.11));float w=.5+.5*cos(ph),x=.5+.5*cos(ph+1.25);
vec3 c=b*pow(x,1.6)*.85+a*pow(w,2.)*(.35+.75*smoothstep(.7,-.9,p.y))+g*pow(.5+.5*cos(ph-1.5),6.)*.28;c*=.75+.5*smoothstep(.55,1.,r);
float in_=smoothstep(1.,.985,r);vec3 o=vec3(.003,.005,.014)+b*.5*exp(-(r-1.)*7.)*step(1.,r)+a*.05/(abs(r-1.)*18.+.35)*.6;o+=star(u*46.,.975)*smoothstep(1.,1.5,r)*.7;
o+=b*.16*exp(-abs(u.y+.62)*9.)*smoothstep(.55,0.,abs(u.x));gl_FragColor=vec4(mix(o,c+a*.03,in_),1.);}`,

whirl: `vec3 air(vec2 p){float e=fbm(p*vec2(1.7,3.)+vec2(T*.03,2.));vec3 s=mix(mix(vec3(.5,.77,.98),lit(A,.95),.16),mix(vec3(.12,.38,.74),lit(C,.6),.22),smoothstep(-.05,.85,p.y+.12*e));
s=mix(s,vec3(.93,.95,.98),smoothstep(.56,.9,fbm(p*vec2(1.3,4.5)+vec2(T*.02,9.)))*.5);vec3 g=mix(mix(vec3(.96,.95,.94),lit(B,1.),.1),vec3(.62,.72,.84),smoothstep(.05,-.75,p.y+(e-.5)*.55));return mix(g,s,smoothstep(-.05,.09,p.y+.02+(e-.5)*.16));}
void main(){${U}vec2 o=vec2(.09*sin(T*.21),-.04+.12*sin(T*.16));vec2 d=u-o;float r=length(d);float w=(7.2+1.1*sin(T*.19))*exp(-r*3.1);float s=sin(w),k=cos(w);vec2 q=mat2(k,-s,s,k)*d*(1.+.3*exp(-r*5.))+o*.4;
vec3 c=air(q);float t=.012;vec2 q2=q+normalize(d+1e-4).yx*vec2(-t,t)*1.6;vec3 c2=air(q2);c+=(c-c2)*2.2*exp(-r*1.6);
float an=atan(d.y,d.x);float ln=.5+.5*sin(an*2.+w*2.+log(r+.03)*5.);c*=1.-.2*ln*exp(-r*4.)*smoothstep(0.,.05,r);c=mix(c,vec3(.8,.87,.94)*(.75+.35*n(d*26.+T*.2)),smoothstep(.06,.015,r)*.75);
c+=pow(max(0.,1.-abs(r-.2)*14.),3.)*pow(max(0.,sin(an-.9)),14.)*.7;
for(int i=0;i<9;i++){float f=float(i);float g=.12+.5*h1(f*3.);float b=h1(f*7.)*6.28+T*(.1+.05/g);vec2 p=o+g*vec2(cos(b),sin(b)*.9);float l=length(u-p);c+=(.00002/(l*l+.00003))*(.5+.5*sin(T*1.1+f*2.4));}gl_FragColor=vec4(c,1.);}`,

tunnel: `float hw(float a,float b){return abs(mod(a-b+3.14159,6.28318)-3.14159);}
void main(){${U}vec2 bend=vec2(.075*sin(T*.16)+.05,.035*cos(T*.12)+.012);vec2 q=u;float z=1.;for(int i=0;i<9;i++){q=u-bend*z*.55;z=mix(z,clamp(.5/max(length(q),.02),.1,11.),.55);}
float a=atan(q.y,q.x),r=length(q),s=z*1.35+T*1.5;vec3 a0=mix(lit(A,1.),vec3(.12,.42,1.),.55),wall=mix(vec3(.035,.1,.2),lit(C,.2),.35);
float fog=exp(-z*.19);float rib=smoothstep(.12,.05,abs(fract(s*.42)-.5));float pan=smoothstep(.02,.0,abs(fract(a*3.8197)-.5)*.3);vec3 c=wall*(.55+.8*n(vec2(a*7.,s*1.1)))*(1.-.55*rib)*(1.-.35*pan);
float fl=smoothstep(.02,-.02,sin(a)+.52);c=mix(c,wall*.38+a0*.05*n(vec2(q.x*z*8.,s*3.)),fl);
vec3 gl=vec3(0.);for(int i=0;i<4;i++){float k=float(i);float t=k<.5?1.02:k<1.5?2.45:k<2.5?.08:3.3;float dsh=k<.5?1.:step(.38,fract(s*.23+k*.31));float e=hw(a,t);float on=k<.5?smoothstep(0.,.03,abs(fract(s*.35)-.5)-.012):dsh;
float th=k<1.5?.052:.028;gl+=on*(vec3(1.)*smoothstep(th,th*.6,e)*1.5+a0*.55*exp(-e*(k<1.5?8.:13.)));}
float md=abs(q.x*z*2.+.12),ds=smoothstep(.42,.46,fract(s*.3))*smoothstep(1.,.96,fract(s*.3));gl+=fl*ds*(vec3(1.)*smoothstep(.1,.07,md)+a0*.3*exp(-md*6.));
c+=gl*mix(.45,1.,fog);c=mix(mix(a0,vec3(.6,.8,1.),.3)*.32,c,clamp(fog*1.25,0.,1.));float em=0.;for(int i=0;i<10;i++){float k=float(i);vec2 p=vec2(h1(k*3.)-.5,(h1(k*7.)-.5)*1.7)+.05*vec2(sin(T*.4+k),cos(T*.3+k*2.));em+=smoothstep(.0045,.001,length(u-p))*(.4+.6*sin(T*.8+k*3.));}
c+=mix(lit(B,1.),vec3(1.,.15,.12),.5)*max(0.,em)*.8;c+=(h(gl_FragCoord.xy+fract(T)*61.)-.5)*.045;gl_FragColor=vec4(c,1.);}`,

lens: `${STARS}float rim(vec2 p,float o){float br=.06*sin(T*.31);float r=length(p*vec2(1.+br+.12*smoothstep(0.,1.,abs(p.y)),1.-br));return r-1.-o;}
void main(){${U}vec2 p=(u-vec2(0.,.02))/.33;float r=length(p),an=atan(p.y,p.x);float pull=1.+.9/(r*r+.2);vec3 hot=mix(lit(A,1.),vec3(1.,.2,.04),.5),gold=mix(lit(B,1.),vec3(1.,.72,.12),.5);
vec3 c=vec3(.008,.004,.008);c+=star(u*42./pull+T*.05,.972)*.8*smoothstep(1.05,1.5,r);c+=hot*.8*pow(fbm(p*.7+vec2(T*.03,0.)),2.)*smoothstep(3.6,1.,r);
vec3 e=vec3(rim(p,.05),rim(p,.0),rim(p,-.05));float sw=.55+.45*sin(an*2.+T*.35);c+=(.02/(abs(e)+.014))*mix(vec3(1.),vec3(.7,.9,1.2),sw)*(.4+.75*n(vec2(cos(an)*2.+T*.2,sin(an)*2.)));c+=hot*.8*exp(-max(0.,e.g)*3.2)*step(0.,e.g)*(.35+.65*sw);
float dy=p.y+.05*sin(T*.21);float x=abs(p.x);float warp_=dy*(1.+.35*x)*3.6;vec2 dq=vec2(p.x,warp_);float dr=length(dq);float st=fbm(vec2(dr*5.-T*.12,atan(dq.y,abs(dq.x))*2.+T*.35));float dk=smoothstep(1.02,1.5,dr)*smoothstep(4.6,1.4,dr);
vec3 sp=vec3(exp(-pow(warp_*.8+.75,2.)*1.3),exp(-pow(warp_*.9-.1,2.)*1.6),exp(-pow(warp_*.9-.85,2.)*1.7));float out_=smoothstep(-.02,.05,e.g);c+=(sp*vec3(1.3,.95,1.)*mix(vec3(1.),gold,.4)+hot*.25)*dk*(.35+1.6*st)*exp(-abs(dy)*1.5)*mix(.12,1.,out_);
float ins=1.-out_;float rg=.5+.5*cos(length(p*vec2(1.,.8)-vec2(0.,.1))*15.-T*.6);c=mix(c,c*.55+hot*.13*rg*r*r+vec3(.02,.1,.07)*pow(1.-abs(p.x),3.)*smoothstep(.5,0.,abs(p.y)),ins*.9);
float cd=length(p*vec2(1.,.75));c+=ins*(gold*.012/(cd*cd+.012)+lit(B,.4)*.012/(abs(p.x)+.03)*exp(-abs(p.y)*4.));gl_FragColor=vec4(1.-exp(-c*1.45),1.);}`,

worlds: `float dots(vec2 p,float s,float k){vec2 g=p*s,i=floor(g);vec2 j=vec2(h(i+k),h(i+k+4.))-.5;vec2 q=(i+.5)/s;float v=n(q*2.3+k*7.)*.75+n(q*5.1+k*3.)*.25;float l=abs(fract(v*7.)-.5);float tw=.35+.65*pow(.5+.5*sin(v*60.-T*.9),2.);return step(.445,l)*smoothstep(.27,.08,length(fract(g)-.5-j*.3))*tw+step(.992,h(i+9.))*smoothstep(.4,.15,length(fract(g)-.5))*.8;}
vec3 world(vec2 p,vec2 c,float rd,vec3 col,vec3 acc,float k,inout float m){vec2 d=p-c;float r=length(d);if(r>rd+.03||m>.5){return vec3(0.);}float in_=smoothstep(rd+.001,rd-.001,r);float an=T*.012*(k>1.?-1.:1.);vec2 q=mat2(cos(an),-sin(an),sin(an),cos(an))*d;
vec3 o=col*(.05+.3*smoothstep(rd*.72,rd,r))*in_*.6;o+=col*dots(q,112.,k)*in_*1.25+acc*dots(q+2.,78.,k+3.)*in_*.9;float e=abs(r-rd);float bead=n(vec2(atan(d.y,d.x)*24.,k*5.+T*.1));o+=col*(smoothstep(.0028+.004*smoothstep(.8,.95,bead),.0005,e)*1.1+.14*exp(-e*45.));m=max(m,in_);return o;}
vec3 sky(vec2 p){vec3 a=mix(lit(A,1.),vec3(.25,.42,1.),.6),b=mix(lit(B,1.),vec3(1.,.3,.12),.6);float s=T*.03,m=0.;vec3 c=vec3(0.);
c+=world(p,vec2(-.62+.03*sin(s),-.1),.6,a,vec3(1.,.72,.25),1.,m);c+=world(p,vec2(-.5,.62+.02*sin(s*1.3)),.62,a*vec3(.45,.4,1.),a,5.,m);c+=world(p,vec2(-.38,-.18),.8,b*.75,b,2.,m);c+=world(p,vec2(.05,.35),1.02,b*vec3(1.,.6,.5)*.7,vec3(1.,.5,.3),8.,m);
c+=(1.-m)*(b*.22*smoothstep(.2,1.1,length(p))+dots(p,96.,4.)*b*.55);return c;}
float cap(vec2 p,vec2 a,vec2 b,float r){vec2 d=b-a;return length(p-a-d*clamp(dot(p-a,d)/dot(d,d),0.,1.))-r;}
void main(){${U}float hz=-.3;vec2 v=u-vec2(0.,hz);vec2 q=v;q.y=abs(q.y);float un=step(v.y,0.);if(un>.5)q.x+=(n(vec2(q.y*30.,T*.4))-.5)*.012;vec3 c=sky(q)*mix(1.,.38*exp(-q.y*1.1),un);
vec3 gl=mix(vec3(1.,.72,.66),lit(B,1.),.3);c+=gl*(smoothstep(.0022,0.,abs(v.y))*(.45+.55*smoothstep(-.35,.15,v.x))+.22*exp(-abs(v.y)*16.)*exp(-pow((v.x-.1)*3.,2.))*(1.-.5*un));
vec2 f=(q-vec2(.02,0.))/.16;float br=.006*sin(T*.9);float d=min(min(cap(f,vec2(-.09,.05),vec2(-.055,.46),.045),cap(f,vec2(.09,.05),vec2(.055,.46),.045)),min(cap(f,vec2(0.,.52),vec2(0.,.8+br),.095),cap(f,vec2(-.02,.76),vec2(.15,.62),.036)));d=min(d,length(f-vec2(.01,1.05+br))-.105);
float bd=smoothstep(.012,-.012,d);float li=smoothstep(-.09,.06,f.x+d*.8);vec3 fc=mix(mix(vec3(.1,.13,.4),lit(A,.5),.3),mix(vec3(1.,.72,.62),gl,.4),li);fc=mix(fc,vec3(.03,.04,.12),smoothstep(.02,-.01,length((f-vec2(.045,1.06+br))*vec2(1.,1.3))-.055));c=mix(c,fc*mix(1.,.22,un),bd);c+=gl*.02/(length(f-vec2(.17,.6))*3.+.1)*.35*(1.-un);
gl_FragColor=vec4(c,1.);}`,

frost: `${STARS}float cap(vec2 p,vec2 a,vec2 b,float r,float s){vec2 d=b-a;float t=clamp(dot(p-a,d)/dot(d,d),0.,1.);return length(p-a-d*t)-mix(r,s,t);}float sm(float a,float b,float k){float g=clamp(.5+.5*(b-a)/k,0.,1.);return mix(b,a,g)-k*g*(1.-g);}
float tree(vec2 p,float x,float y,float s,float b){p=(p-vec2(x,y))/s;if(abs(p.x)>.62||p.y>1.3)return 1.;p+=.05*(vec2(n(p*7.+x*9.),n(p*7.+x*9.+5.))-.5)+.02*(n(p*19.)-.5);float d=cap(p,vec2(0.,-.1),vec2(-.02*b,.55),.23,.17);d=sm(d,cap(p,vec2(-.02*b,.55),vec2(.03*b,.92),.17,.13),.05);d=sm(d,cap(p,vec2(.03*b,.92),vec2(.27*b,.95),.13,.105),.05);d=sm(d,cap(p,vec2(.27*b,.95),vec2(.36*b,.8),.1,.07),.05);return d*s;}
float grd(float x){return -.27+.05*sin(x*3.+1.)+.05*(n(vec2(x*4.,3.))-.5);}
float map(vec2 p){float d=tree(p,.24,-.31,.5,-1.);d=min(d,tree(p,-.27,-.29,.36,-1.));d=min(d,tree(p,.04,-.27,.2,1.));d=min(d,tree(p,-.05,-.29,.25,-1.));d=min(d,tree(p,-.44,-.28,.24,1.));d=min(d,tree(p,.46,-.28,.21,1.));d=min(d,tree(p,.72,-.3,.42,-1.));d=min(d,tree(p,-.78,-.3,.46,1.));return sm(d,(p.y-grd(p.x))*.8,.05);}
void main(){${U}vec3 vi=mix(vec3(.34,.2,.5),lit(A,.45),.25);float y=u.y;vec3 c=mix(vec3(.03,.1,.36),vi,smoothstep(-.3,.3,y));c=mix(c,mix(vec3(.13,.12,.36),lit(C,.25),.25),smoothstep(.25,1.,y));c+=star(u*44.,.982)*smoothstep(.1,.7,y)*.8;
vec2 mp=vec2(-.02,.33);float r=length(u-mp);c+=vec3(1.,.72,.45)*(.16*exp(-r*7.)+.1*exp(-r*22.));vec3 mo=mix(vec3(1.,.86,.6),vec3(.9,.66,.42),smoothstep(.4,.75,fbm((u-mp)*34.+3.)));c=mix(c,mo,smoothstep(.046,.0435,r));
float cu=0.;for(int i=0;i<3;i++){float k=float(i);cu+=pow(max(0.,1.-abs(y-.62-k*.12-.16*(fbm(vec2(u.x*1.5+T*.03+k*3.,k))-.5))*6.),2.)*n(vec2(u.x*14.+T*.2,k*4.));}c+=mix(vec3(.2,.9,.75),lit(B,.8),.4)*cu*.17;
float d=map(u);if(d<.004){vec2 e=vec2(.006,0.);vec2 g=vec2(map(u+e.xy)-d,map(u+e.yx)-d)/e.x;float dp=clamp(-d*13.,0.,1.);vec3 no=normalize(vec3(g*(1.-dp*.85),.35+dp));float li=dot(no,normalize(vec3(mp-u,.45)));vec3 s=mix(vec3(.1,.17,.46),mix(vec3(.56,.66,.98),lit(A,.9),.12),smoothstep(-.45,1.,li));s+=vec3(1.,.72,.5)*pow(max(0.,li),7.)*.2;s*=.86+.2*fbm(u*17.);
s=mix(s,mix(vec3(.17,.25,.58),vec3(.36,.46,.8),n(vec2(u.x*3.,u.y*9.))),smoothstep(-.33,-.5,u.y)*.8);s+=step(.996,h(floor(gl_FragCoord.xy/2.)))*(.5+.5*sin(T*1.5+u.x*70.))*.45;c=mix(c,s,smoothstep(.004,-.001,d));}
for(int i=0;i<3;i++){float k=float(i),s=9.+k*7.;vec2 g=u*s+vec2(T*(.12+.05*k)+sin(T*.2+u.y*3.),T*(.5+.12*k));vec2 id=floor(g);float q=h(id+k*17.);c+=smoothstep(.09,.02,length(fract(g)-.5-.5*(vec2(q,h(id+3.))-.5)))*step(.72,q)*.5;}gl_FragColor=vec4(c,1.);}`,

halo: `float pine(vec2 p,float s,float k){p/=s;if(p.y<0.||p.y>1.)return 0.;float t=fract(p.y*8.+k);float w=(1.-p.y)*.2*(.62+.5*(1.-t))+.012*(n(vec2(p.x*60.,p.y*50.+k))-.5);return smoothstep(.012,-.006,abs(p.x)-w);}
void main(){${U}vec2 s=vec2(0.,.13);vec2 d=u-s;float r=length(d);float br=1.+.06*sin(T*.4);vec3 sk=mix(mix(vec3(.5,.68,.88),lit(A,.9),.15),mix(vec3(.05,.17,.44),lit(C,.35),.2),smoothstep(-.12,.75,u.y));vec3 c=sk;
vec3 w=vec3(1.,.93,.82);float R0=.315;vec3 q=vec3(r-R0,r-R0-.007,r-R0-.014);vec3 ring=exp(-q*q*vec3(9000.,7000.,4200.));float side=pow(abs(d.x)/(r+1e-3),14.);c+=ring*(.17+.8*side)*br+w*.09*smoothstep(R0,R0+.03,r)*exp(-(r-R0)*7.);c-=.05*smoothstep(R0,R0-.05,r)*smoothstep(.04,.2,r);
vec2 g=vec2(abs(d.x)-R0-.012,d.y);c+=w*.75*exp(-g.x*g.x*900.-g.y*g.y*900.)*br;c+=w*.42*exp(-abs(d.y)*75.)*exp(-abs(abs(d.x)-R0)*6.);c+=w*.5*exp(-abs(d.x)*60.)*exp(-abs(d.y)*3.4)*br;float up=length(d-vec2(0.,.43))-.12;c+=vec3(1.,.9,.8)*.12*exp(-up*up*5000.)*smoothstep(.43,.33,d.y);
c+=w*(.0028/(r*r+.0016)+.3*exp(-r*8.));
float m=-.1+.13*fbm(vec2(u.x*1.6+3.,1.))-.05;float m2=-.17+.09*fbm(vec2(u.x*2.6+8.,4.));c=mix(c,mix(vec3(.27,.38,.55),sk,.35)+w*.25*exp(-abs(d.x)*9.),smoothstep(m+.003,m-.003,u.y));c=mix(c,vec3(.15,.23,.36)+.1*n(u*vec2(60.,90.))+w*.22*exp(-abs(d.x)*12.),smoothstep(m2+.003,m2-.003,u.y));
float gy=-.29-.05*u.x*u.x+.012*sin(u.x*5.);
for(int j=0;j<3;j++){float k=float(j),sp=.058+.036*k;float x=u.x/sp+k*.4;for(int i=-1;i<2;i++){float id=floor(x)+float(i);float q0=h1(id*3.7+k*41.);float cx=(id+.5+.5*(q0-.5)-k*.4)*sp;float away=smoothstep(.06+.1*k,.42,abs(cx));float ht=(.05+.085*k)*(.6+.7*q0)*(.35+1.35*away)*step(.1+.08*k,abs(cx));vec2 b=vec2(u.x-cx,u.y-gy+.018+.03*k);
if(ht>0.){float p=pine(b,ht*1.7,q0*5.);float tf=fract(b.y/ht/1.7*8.+q0*5.);float sn=smoothstep(.42,.72,fbm(vec2(b.x*62.,b.y*38.+id*3.))*.75+.42*(1.-tf)-.05);vec3 t=mix(vec3(.045,.09,.14),mix(vec3(.62,.74,.9),w,.35*exp(-abs(d.x)*4.)),sn*.85);c=mix(c,t,p);}}}
if(u.y<gy){float z=gy-u.y;float tr=.55*fbm(vec2(u.x*2.+z*2.5,z*5.)+4.)+.45*n(vec2(u.x*26./(z+.35)+4.*fbm(u*3.),z*9.));vec3 sn=mix(vec3(.55,.67,.86),vec3(.95,.97,1.),smoothstep(.05,.7,tr));sn*=.82+.18*smoothstep(.6,0.,z);sn+=w*.45*exp(-abs(d.x)*11./(1.+z*2.))*exp(-z*1.8);sn+=step(.9945,h(floor(gl_FragCoord.xy/2.)))*pow(.5+.5*sin(T*1.3+h(floor(gl_FragCoord.xy/2.)+9.)*60.),6.)*.8;c=mix(c,sn,smoothstep(0.,.004,z));}
for(int i=0;i<22;i++){float k=float(i);vec2 p=vec2(mod(h1(k*3.3)*1.4+T*.012*(1.+h1(k)),1.4)-.7,mod(h1(k*5.1)*1.9-T*.018*(1.+h1(k*2.)),1.9)-.75);float l=length(u-p);c+=w*(.000012/(l*l+.00002))*pow(.5+.5*sin(T*(.9+h1(k*8.))+k*5.),4.);}gl_FragColor=vec4(c,1.);}`,
};
