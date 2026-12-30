import labs; lab=labs.label(X,HW); nrm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
# --- neck: slivers of collar, hair and shadow on the skin go
nk=(X[:,1]>.60)&(Xh[:,1]<-.35)&(Xh[:,1]>-1.6)&(np.hypot(Xh[:,0],Xh[:,2]+.06)<.62)&(NN[:,1]>-.75); skn=(rat(res)>1.45)&(L(res)>.13)&(L(res)<.45); beard=(Xh[:,2]>.05)&(Xh[:,1]>-.98)&(L(res)<.16)
src=np.nonzero(nk&skn)[0]; ni=np.nonzero(nk&~beard)[0]; 
if len(src)>500:
    wd=near(src,ni,res,160,.03,.02,True); d0=cKDTree(X[src[::3]]).query(X[ni],k=12,workers=4)[0][:,-1]; k=np.abs(np.log((L(res[ni])+.02)/(L(wd)+.02))); hue=np.abs(np.log(rat(res[ni])/rat(wd))); w=np.maximum(ss(.18,.35,k),ss(.18,.35,hue))*(1-ss(.012,.022,d0)); w*=~((rat(res[ni])<1.15)&(L(res[ni])<.30)&(d0>.006)); res[ni]=res[ni]*(1-w[:,None])+wd*w[:,None]*(1+.03*r.normal(size=len(ni)))[:,None]; print('neck',(w>.5).sum())
# --- forearm tattoos: lifted off the large arm pictures, rolled round the arms
G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
def flat(n,xs,top,bot,x0,x1,nt=1500,nu=520):
    im=np.asarray(Image.open(n+'_u.png').convert('RGB')).astype(np.float32)/255; t=np.linspace(x0,x1,nt); a,b=np.interp(t,xs,top),np.interp(t,xs,bot); u=np.linspace(.03,.97,nu); X_=np.repeat(t[None],nu,0); Y_=a[None]*(1-u[:,None])+b[None]*u[:,None]; q=cv2.remap(im,X_.astype(np.float32),Y_.astype(np.float32),cv2.INTER_CUBIC); q=q+.5*(q-G(q,4.)); lo=cv2.resize(q,(nt//4,nu//4),interpolation=cv2.INTER_AREA); base=np.stack([G(nd.percentile_filter(lo[...,c],85,size=(44,44)).astype(np.float32),9) for c in range(3)],2); rr=q/np.maximum(cv2.resize(base,(nt,nu)),.05); l=rr.mean(2); l=l.clip(.12,1.0); l=1-(1-l)*ss(.06,.22,1-l); return l.astype(np.float32)
INKR=flat('afr',[0,600,1360,1700],[41,272,357,401],[697,765,775,731],30,1690); INKL=flat('afl',[0,780,1250,1750],[131,282,282,304],[776,798,773,642],20,1740)
def roll(sel,P,C,ink,half,st):
    P=np.array(P,float); Lc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; x_=X[sel]; best=np.full(len(sel),9.); s_=np.zeros(len(sel)); th=np.zeros(len(sel))
    for i in range(len(P)-1):
        v=P[i+1]-P[i]; t_=np.clip((x_-P[i])@v/(v@v),0,1); c_=P[i]+t_[:,None]*v; d=np.linalg.norm(x_-c_,axis=1); A=nrm(v); c0=np.array(C,float); c0=nrm(c0-A*(c0@A)); U_=np.cross(c0,A); w=nrm(x_-c_)*.6+NN[sel]*.4; an=np.degrees(np.arctan2(w@U_,w@c0)); k=d<best; best[k]=d[k]; s_[k]=(Lc[i]+t_*np.linalg.norm(v))[k]; th[k]=an[k]
    f=s_/Lc[-1]; u=.5-th/(2*half); wv=(1-ss(.44,.5,np.abs(u-.5)))*ss(0,.015,f)*(1-ss(.97,1.,f)); h,w_=ink.shape; v=np.concatenate([cv2.remap(ink,a[None,:,0],a[None,:,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[0] for a in np.array_split(np.c_[f*(w_-1),u.clip(0,1)*(h-1)].astype(np.float32),len(f)//30000+1)])
    b=near(sel,sel,res,300,.05,.03,True); own=res[sel]; k=np.clip(L(own)/np.maximum(L(b),.02),.8,1.12)[:,None]; sk=b*k; dark=(1-v)*wv; ink_=(1-dark)**st; g=L(sk)[:,None]; m=sk*ink_[:,None]; m=m*(1-.5*dark[:,None])+.5*dark[:,None]*(g*ink_[:,None])*np.array([1.0,.98,1.0]); res[sel]=m; print('ink',(dark>.3).mean().round(3))
aR=(X[:,0]<-.262)&(X[:,1]<.36)&(X[:,1]>.012)&(X[:,1]>-.45-X[:,0]-.2)&(rat(res)>1.35)&(L(res)>.03); roll(np.nonzero(aR)[0],[(-.335,.345,-.175),(-.345,.23,-.150),(-.338,.12,-.115),(-.328,.02,-.085)],(-1,0,.45),INKR,88,1.25)
aL=(lab==1)&(X[:,2]<.185)&(rat(res)>1.3); roll(np.nonzero(aL)[0],[(.315,.40,-.07),(.325,.325,-.02),(.312,.385,.08),(.292,.455,.175)],(.75,-.35,.55),INKL,88,1.25)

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
