import labs; lab=labs.label(X,HW); nrm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
# --- neck: slivers of collar, hair and shadow on the skin go
nk=(X[:,1]>.60)&(Xh[:,1]<-.35)&(Xh[:,1]>-1.6)&(np.hypot(Xh[:,0],Xh[:,2]+.06)<.62)&(NN[:,1]>-.75); skn=(rat(res)>1.35)&(L(res)>.27)&(L(res)<.56); beard=(Xh[:,1]+.35*np.maximum(Xh[:,2]-.25,0)>-.86)&(Xh[:,2]>.34)&(L(res)<.16)|(Xh[:,1]>-.72)&(Xh[:,2]>.05)&(L(res)<.16)
CLR=np.median(res[(HW>.9)&(rat(res)>1.35)&(L(res)>.40)&(Xh[:,2]>.2)],0); print('face',CLR.round(3)); src=np.nonzero(nk&skn)[0]; ni=np.nonzero(nk&~beard&~((rat(res)<1.12)&(HW<.55)))[0]
wd=near(src,ni,res,400,.06,.02,True); lw=L(wd)[:,None]; wd=wd/lw*(.55*lw+.45*np.median(lw)); wd=.5*wd+.5*CLR*(L(wd)/L(CLR))[:,None]; w=.93*(1-ss(-.62,-.44,Xh[ni,1])*(Xh[ni,2]>-.1)*(L(res[ni])<.2)); res[ni]=res[ni]*(1-w[:,None])+wd*w[:,None]*(1+.02*r.normal(size=len(ni)))[:,None]; print('neck',len(ni),np.median(L(wd)).round(2))
# --- beard: the sheet's is dark brown with single hairs showing, not black
bd=(HW>.5)&(Xh[:,2]>-.05)&(Xh[:,1]<-.12)&(Xh[:,1]>-1.05); k_=1-ss(.10,.24,L(res)); res=res*(1+.55*(bd*k_)[:,None])+(bd*k_)[:,None]*np.array([.022,.014,.010])
# --- forearm tattoos: lifted off the large arm pictures, rolled round the arms
G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
def flat(n,xs,top,bot,x0,x1,nt=1500,nu=520):
    im=np.asarray(Image.open(n+'_u.png').convert('RGB')).astype(np.float32)/255; t=np.linspace(x0,x1,nt); a,b=np.interp(t,xs,top),np.interp(t,xs,bot); u=np.linspace(.03,.97,nu); X_=np.repeat(t[None],nu,0); Y_=a[None]*(1-u[:,None])+b[None]*u[:,None]; q=cv2.remap(im,X_.astype(np.float32),Y_.astype(np.float32),cv2.INTER_CUBIC); q=q+.5*(q-G(q,4.)); lo=cv2.resize(q,(nt//4,nu//4),interpolation=cv2.INTER_AREA); base=np.stack([G(nd.percentile_filter(lo[...,c],85,size=(44,44)).astype(np.float32),9) for c in range(3)],2); rr=q/np.maximum(cv2.resize(base,(nt,nu)),.05); l=rr.mean(2); l=l.clip(.12,1.0); l=1-(1-l)*ss(.06,.22,1-l); return l.astype(np.float32)
def strip(P,HW_,fr,nt=1500,nu=520,off=()):   # an arm in a photo, bent or not, laid out straight: P its middle line, HW_ half its width, fr where along our arm each point goes
    P=np.array(P,float); im=np.asarray(Image.open('/tmp/dr2/ta.jpg').convert('RGB')).astype(np.float32)/255; from scipy.interpolate import PchipInterpolator as PC
    t=np.linspace(0,1,nt); c=PC(fr,P)(t); w=PC(fr,HW_)(t); T=np.gradient(c,axis=0); T=np.stack([G(T[:,i:i+1].astype(np.float32),40)[:,0] for i in(0,1)],1); T/=np.linalg.norm(T,axis=1,keepdims=True); S_=np.c_[T[:,1],-T[:,0]]; u=np.linspace(-1,1,nu)*-.95
    X_=c[None,:,0]+u[:,None]*w[None]*S_[None,:,0]; Y_=c[None,:,1]+u[:,None]*w[None]*S_[None,:,1]; q=cv2.remap(im,X_.astype(np.float32),Y_.astype(np.float32),cv2.INTER_LANCZOS4); q=G(q,2.); q=(q+1.1*(q-G(q,9.))).clip(0,1)
    lo=cv2.resize(q,(nt//4,nu//4),interpolation=cv2.INTER_AREA); base=np.stack([G(nd.percentile_filter(lo[...,c_],80,size=(60,70)).astype(np.float32),10) for c_ in range(3)],2); r_=(q/np.maximum(cv2.resize(base,(nt,nu)),.05))[...,:2].mean(2); d=1-r_.clip(.12,1.); d=(1.45*d*ss(.05,.17,d)).clip(0,.80); e=np.abs(u/.95)[:,None]; d=d*(1-ss(.74,.92,e)); y_,x_=np.mgrid[:nu,:nt]
    for x0,x1,y0,y1 in off: d*=1-(ss(x0-25,x0+10,x_)*(1-ss(x1-10,x1+25,x_))*ss(y0-25,y0+10,y_)*(1-ss(y1-10,y1+25,y_)))
    return (1-d).astype(np.float32)
def walkers(nt=1500,nu=520):   # the row of five walking figures on the left forearm, too small in the photo to lift: drawn where the photo has them, heads and feet the same way round
    m=np.zeros((nu*2,nt*2),np.uint8); q=lambda p:tuple(int(round(v*2)) for v in p); ln=lambda a,b,w,c=255:cv2.line(m,q(a),q(b),c,int(w*2),cv2.LINE_AA)
    for x,h0,h1,st,wv in((672,78,428,46,0),(792,72,424,50,0),(905,70,420,48,0),(1030,66,414,46,0),(1165,58,420,52,1)):
        H_=h1-h0; hd_=h0+.075*H_; sh=h0+.20*H_; hp=h0+.52*H_; kn=h0+.75*H_
        cv2.ellipse(m,q((x,hd_)),(int(.062*H_*2),int(.080*H_*2)),0,0,360,255,-1,cv2.LINE_AA); ln((x,hd_),(x-2,sh),.07*H_)
        cv2.fillPoly(m,[np.int32([q(p) for p in((x-.085*H_,sh),(x+.085*H_,sh),(x+.065*H_,hp+.05*H_),(x-.065*H_,hp+.05*H_))])],255,cv2.LINE_AA)
        ln((x-3,hp),(x+st*.55,kn),.10*H_); ln((x+st*.55,kn),(x+st,h1-8),.068*H_); ln((x+3,hp),(x-st*.45,kn),.10*H_); ln((x-st*.45,kn),(x-st*1.0,h1-14),.066*H_); ln((x+st,h1-6),(x+st+.07*H_,h1-5),.04*H_); ln((x-st,h1-12),(x-st+.06*H_,h1-6),.04*H_)
        ln((x+.09*H_,sh+8),(x+.17*H_,h0+.38*H_),.055*H_); ln((x+.17*H_,h0+.38*H_),(x+.13*H_,h0+.52*H_),.045*H_)
        if wv: ln((x-.09*H_,sh+8),(x-.20*H_,h0+.20*H_),.055*H_); ln((x-.20*H_,h0+.20*H_),(x-.19*H_,h0+.02*H_),.045*H_)
        else: ln((x-.09*H_,sh+8),(x-.15*H_,h0+.38*H_),.055*H_); ln((x-.15*H_,h0+.38*H_),(x-.19*H_,h0+.50*H_),.045*H_)
        ln((x,sh+6),(x,hp-10),3,120); ln((x-.05*H_,sh),(x,sh+.10*H_),2.5,120); ln((x+.05*H_,sh),(x,sh+.10*H_),2.5,120); cv2.ellipse(m,q((x+3,hd_+3)),(int(.034*H_*2),int(.045*H_*2)),0,0,360,110,-1,cv2.LINE_AA)
    m=cv2.warpAffine(m,np.float32([[.92,0,.08*930*2],[0,.74,150*2]]),(nt*2,nu*2)); m=cv2.resize(m,(nt,nu),interpolation=cv2.INTER_AREA).astype(np.float32)/255; g_=cv2.resize(np.random.default_rng(4).random((nu//13,nt//13)).astype(np.float32),(nt,nu),interpolation=cv2.INTER_CUBIC); return 1-G(m,1.6)*(.56+.26*g_)
INKR=strip([(345,610),(312,690),(264,775),(254,850),(258,910),(280,988)],[84,78,68,68,64,46],[0,.16,.30,.55,.78,1.],off=[(380,690,0,195)])
INKL=strip([(985,700),(1000,800),(1015,895),(935,938),(820,1005),(715,1066)],[92,86,78,70,62,52],[0,.18,.32,.48,.75,1.],off=[(190,1500,0,520)])
INKL=np.minimum(INKL,walkers())
def roll(sel,P,C,ink,half,st):
    P=np.array(P,float); Lc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; x_=X[sel]; best=np.full(len(sel),9.); s_=np.zeros(len(sel)); th=np.zeros(len(sel))
    for i in range(len(P)-1):
        v=P[i+1]-P[i]; t_=np.clip((x_-P[i])@v/(v@v),0,1); c_=P[i]+t_[:,None]*v; d=np.linalg.norm(x_-c_,axis=1); A=nrm(v); c0=np.array(C,float); c0=nrm(c0-A*(c0@A)); U_=np.cross(c0,A); w=nrm(x_-c_)*.6+NN[sel]*.4; an=np.degrees(np.arctan2(w@U_,w@c0)); k=d<best; best[k]=d[k]; s_[k]=(Lc[i]+t_*np.linalg.norm(v))[k]; th[k]=an[k]
    f=s_/Lc[-1]; u=.5-th/(2*half); wv=(1-ss(.44,.5,np.abs(u-.5)))*ss(0,.015,f)*(1-ss(.97,1.,f)); h,w_=ink.shape; v=np.concatenate([cv2.remap(ink,a[None,:,0],a[None,:,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[0] for a in np.array_split(np.c_[f*(w_-1),u.clip(0,1)*(h-1)].astype(np.float32),len(f)//30000+1)])
    b=near(sel,sel,res,300,.05,.03,True); own=res[sel]; k=np.clip(L(own)/np.maximum(L(b),.02),.8,1.12)[:,None]; sk=b*k; dark=(1-v)*wv; ink_=(1-dark)**st; g=L(sk)[:,None]; m=sk*ink_[:,None]; m=m*(1-.5*dark[:,None])+.5*dark[:,None]*(g*ink_[:,None])*np.array([1.0,.98,1.0]); res[sel]=m; print('ink',(dark>.3).mean().round(3))
for q_ in((lab==1)&(rat(res)>1.25),(X[:,0]<-.262)&(X[:,1]<.36)&(X[:,1]>-.2)&(rat(res)>1.25)&(HW<.3)):
    lt=q_&(L(res)>.22); g_=np.clip(CLR*.86/np.median(res[lt],0),.75,1.45); print('arm tone',np.median(res[lt],0).round(2)); w_=ss(1.25,1.4,rat(res[q_]))[:,None]; res[q_]*=1+(g_-1)*w_
aR=(X[:,0]<-.262)&(X[:,1]<.36)&(X[:,1]>.012)&(X[:,1]>-.45-X[:,0]-.2)&(rat(res)>1.22)&(L(res)>.03); roll(np.nonzero(aR)[0],[(-.335,.345,-.175),(-.345,.23,-.150),(-.338,.12,-.115),(-.328,.02,-.085)],(-1,0,.45),INKR,88,.85)
aL=(lab==1)&(X[:,2]<.185)&(rat(res)>1.22); roll(np.nonzero(aL)[0],[(.315,.40,-.07),(.325,.325,-.02),(.312,.385,.08),(.292,.455,.175)],(.75,-.35,.55),INKL,88,.95)

# --- beard: bald flecks where a picture saw between two tufts
bz=np.nonzero((HW>.4)&(Xh[:,2]>-.05)&(Xh[:,1]<-.30)&(Xh[:,1]>-1.0))[0]; m_=near(bz,bz,res,60,.012,.02,True); l_=L(m_); w=ss(2.8,4.6,L(res[bz])/np.maximum(l_,.02))*(1-ss(.10,.16,l_)); res[bz]=res[bz]*(1-w[:,None])+m_*w[:,None]*(1+.10*r.normal(size=len(bz)))[:,None]; print('beard',(w>.5).sum())
# --- raised arm's side: black and grey rags between sleeve, vest and shirt take the cloth they belong to
def vote(ds,src,k=60):
    c=np.where((rat(res[src])<1.02)&(L(res[src])<.34),0,1); t=cKDTree(np.c_[X[src],.05*NN[src]]); d,j=t.query(np.c_[X[ds],.05*NN[ds]],k=k,workers=4); return (c[j]*np.exp(-(d/(d[:,:1]+.01))**2)).sum(1)/np.exp(-(d/(d[:,:1]+.01))**2).sum(1)
rg=(X[:,0]>.13)&(X[:,1]>.0)&(X[:,1]<.68)&(HW<.3)&(lab!=1); lu=L(res); nv_=(rat(res)<1.02)&(lu<.34)&(lu>.045); cr_=(rat(res)>.98)&(rat(res)<1.5)&(lu>.42)
bad=np.nonzero(rg&(((lu<.045))|((lu<.40)&~nv_)))[0]; src=np.nonzero(rg&(nv_|cr_))[0]; src=r.choice(src,min(90000,len(src)),False)
v=vote(bad,src)>.5; nv_i=src[nv_[src]]; cr_i=src[cr_[src]]; print('rags',len(bad),'cream',v.sum())
for m_,s_i in((~v,nv_i),(v,cr_i)):
    q=bad[m_]
    if len(q)>50: res[q]=near(s_i,q,res,80,.03,.02,True)*(.92+.03*r.normal(size=len(q)))[:,None]
# --- jeans: the pale square at the hip melts into the denim round it
hp=np.nonzero((X[:,1]<.02)&(X[:,1]>-.36)&(HW<.3)&(rat(res)<.95)&(X[:,2]>-.12)&(X[:,0]>-.02))[0]
if len(hp)>3000:
    a_=near(hp,hp,res,60,.02,.03); b_=near(hp,hp,res,1500,.09,.03); g=np.clip(np.log((L(b_)+.02)/(L(a_)+.02)),-.5,.5)*ss(.0,.06,X[hp,0]+.02)*(1-ss(-.02,.02,X[hp,1]))*ss(-.36,-.28,X[hp,1]); res[hp]*=np.exp(.85*g)[:,None]; print('denim',len(hp),np.abs(g).mean().round(3))
for it in range(2):   # islands smaller than about 2 cm join the cloth round them
    rg_=np.nonzero(rg)[0]; lu=L(res); c=(lu>.36).astype(float); s_=r.choice(rg_,min(90000,len(rg_)),False); d,j=cKDTree(np.c_[X[s_],.05*NN[s_]]).query(np.c_[X[rg_],.05*NN[rg_]],k=140,workers=4); m=c[s_][j].mean(1)
    for q,val in((rg_[(c[rg_]<.5)&(m>.60)],1),(rg_[(c[rg_]>.5)&(m<.40)],0)):
        sr=s_[(c[s_]==val)]; 
        if len(q)>20: res[q]=near(sr,q,res,60,.03,.02,True); print('island',val,len(q))

# --- the app's light warms skin, so skin goes a little less orange than the sheet to land on the sheet's colour in the app
k_=(ss(1.25,1.5,rat(res))*ss(.16,.30,L(res)))[:,None]; res=res*(1+k_*(np.array([.95,1.035,1.10])-1))
# --- face: streaks left where the glasses and the studio's edge light were taken off are evened out on forehead and cheeks
fx,fy,fz=Xh[:,0],Xh[:,1],Xh[:,2]; ey_=np.minimum(np.hypot((fx-.265)/.21,(fy-.085)/.10),np.hypot((fx+.265)/.21,(fy-.085)/.10)); br_=np.minimum(np.hypot((fx-.29)/.27,(fy-.20)/.10),np.hypot((fx+.29)/.27,(fy-.20)/.10))
fk=np.nonzero((HW>.6)&(fz>.05)&(fy>-.38)&(fy<.60)&(np.abs(fx)<.62)&(rat(res)>1.15)&(L(res)>.26)&(ey_>1)&(br_>1)&~((np.hypot(fx,fy+.40)<.30)&(fy<-.30)))[0]
sm=near(fk,fk,res,140,.045,.02); ls=near(fk,fk,L(res)[:,None].repeat(3,1),40,.010,.02)[:,0]
zone=np.maximum(ss(.24,.32,fy[fk]),ss(.34,.44,np.abs(fx[fk]))*(fy[fk]<.24)); zone=np.maximum(zone,.45*(np.abs(fx[fk])>.17)); zone=zone*(1-ss(.50,.60,fy[fk]))*ss(-.38,-.28,fy[fk])*ss(1.,1.35,ey_[fk])*ss(1.,1.3,br_[fk])*ss(.26,.34,L(res[fk]))
lf=L(res[fk])-ls+ls*(1-zone)+L(sm)*zone; ch=sm/np.maximum(L(sm),.05)[:,None]; c0=res[fk]/np.maximum(L(res[fk]),.05)[:,None]; q_=.85*np.maximum(zone,.6*ss(1.,1.35,ey_[fk]))[:,None]; res[fk]=lf[:,None]*(c0*(1-q_)+ch*q_); print('face evened',len(fk))
# --- eyes: whites white again and a little brighter, so they read at the size the app shows
ei=(ey_<1)&(HW>.6)&(fz>.3); lu=L(res); wh=ei&(rat(res)<1.75); w_=(ss(.24,.42,lu)*(1-ss(1.45,1.85,rat(res)))*(1-ss(.6,.95,ey_))*ei)[:,None]; g_=lu[:,None]*np.array([1.03,1.,.97]); res=res*(1-.8*w_)+g_*1.35*.8*w_; print('eye whites',(w_>.3).sum())
so=(HW>.6)&(fz>.2)&(ey_<1.7)&(fy<.17); w_=(so*(1-ss(1.25,1.7,ey_))*ss(.10,.20,lu)*ss(1.30,1.7,rat(res)))[:,None]; l2=L(res)[:,None]; tgt=CLR/L(CLR)*np.array([.96,1.03,1.06]); res=res*(1-w_)+w_*(tgt*(l2+(.50-l2).clip(0)*.45)); print('sockets',(w_>.3).sum())
