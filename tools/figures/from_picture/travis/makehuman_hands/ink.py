"""The real tattoos, lifted off the garden photo and laid on the arms and the front of the body, and the real skin of the nose, cheeks and forehead from the front photo."""
import numpy as np,cv2; from PIL import Image; from scipy.interpolate import RBFInterpolator as RB; from scipy import ndimage as nd; from field import S,ss
K=2.813; g=lambda P:np.array(P,float)
def load(p,k=1): im=np.asarray(Image.open(p).convert('RGB')).astype(np.float32)/255; return cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC).clip(0,1) if k!=1 else im
def samp(im,x,y): return np.concatenate([cv2.remap(im,a[None,:,0],a[None,:,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[0] for a in np.array_split(np.c_[x,y].astype(np.float32),len(x)//30000+1)])
body=load('ref/body.jpg'); f2=lambda q:np.c_[60+q[:,0]/K,q[:,1]/K]
ARM={-1:(g([(332,480),(312,600),(283,800),(245,1000),(190,1180),(163,1330),(165,1500),(180,1670)]),g([88,124,108,93,81,75,66,57])),1:(g([(948,580),(988,700),(978,860),(1000,1030),(1030,1200),(1064,1370),(1095,1520),(1116,1670)]),g([86,80,78,62,66,63,57,48]))}
S8=np.r_[[[.250,.665,.0]],S]; S8[6]=[.170,.004,.110]; S8[7]=[.128,-.070,.200]; FR=g([(-.45,.35,.85),(-.5,.1,.86),(-.5,.05,.86),(-.5,.05,.86),(-.6,.2,.75),(-.75,.40,.45),(-.78,.45,.35),(-.75,.5,.3)])
def clean(r): r=r.clip(.10,1.06); a=ss(.07,.24,1-r.min(2,keepdims=True)); return 1+(r-1)*a
def flat(side,nt=560,nu=150):
    """the arm in the photo rolled out: down along the arm, across from the outer to the inner edge; then the skin's own light is taken off"""
    C,h=ARM[side]; t=np.linspace(0,7,nt); cx,cy,hw=[np.interp(t,np.arange(8),q) for q in(C[:,0],C[:,1],h)]; u=np.linspace(-1,1,nu); X=cx[:,None]+hw[:,None]*u*(1 if side<0 else -1); Y=np.repeat(cy[:,None],nu,1); q=f2(np.c_[X.ravel(),Y.ravel()]); im=samp(body,q[:,0],q[:,1]).reshape(nt,nu,3)
    L=im.mean(2); base=np.stack([cv2.GaussianBlur(nd.percentile_filter(im[...,k],80,size=(130,35)).astype(np.float32),(0,0),12) for k in range(3)],2); r=im/np.maximum(base,.05); m=((im[...,1]>im[...,0]*.93)&(im[...,0]<.75)&(im[...,1]>1.15*im[...,2])).astype(np.float32); e=np.abs(np.linspace(-1,1,nu))[None]; m=m*(e>.72)
    # what is not arm in the photo: garden above the shoulder, the shadow of the armpit
    tt=t[:,None]*185.7; px=(np.linspace(0,1,nu)*500)[None]; y_=[0,60,100,150,200,250,300,340]; m=np.where(tt<330,0,m)
    if side<0: m=np.maximum(m,(px<np.interp(tt,y_,[215,165,135,112,100,92,70,0]))|((px>445)&(tt>300)&(tt<560))|((px>410)&(tt>545)&(tt<725))|((px>250)&(tt>625)&(tt<720)))
    else: m=np.maximum(m,(px<np.interp(tt,y_,[195,125,85,72,50,20,0,0]))|((tt>288)&(tt<418))|((px>205)&(tt>205)&(tt<420))|((px>355)&(tt>=418)&(tt<725))|((px>205)&(tt<230))|((px>60)&(tt>655)&(tt<685)))
    m=m.astype(np.float32); r=r/np.maximum(np.stack([cv2.GaussianBlur(nd.percentile_filter(r[...,c],75,size=(34,34)).astype(np.float32),(0,0),6) for c in range(3)],2),.3)**.6
    m=cv2.GaussianBlur(cv2.dilate(m,np.ones((9,7))),(0,0),3)[...,None]; r=clean(r); return 1+(r-1)*(1-m),im
def arm(X,N):
    """where every spot of the body lies on the rolled out arms"""
    out=[]
    for side in(-1,1):
        P=X*[-side,1,1]; P=X*np.array([1 if side<0 else -1,1,1]); Nn=N*np.array([1 if side<0 else -1,1,1]); A=S8*[-1,1,1]; best=np.full(len(X),9.); t_=np.zeros(len(X)); th=np.zeros(len(X))
        for i in range(7):
            a,b=A[i],A[i+1]; v=b-a; t=np.clip(((P-a)@v)/(v@v),0,1); q=a+t[:,None]*v; d=np.linalg.norm(P-q,axis=1); k=d<best; ax=v/np.linalg.norm(v); f=FR[i]+(FR[i+1]-FR[i])*t[:,None]; f=f-(f@ax)[:,None]*ax; f/=np.linalg.norm(f,axis=1,keepdims=True); e=np.cross(f,ax); w=.5*(P-q)/np.maximum(d,.01)[:,None]+.5*Nn; an=np.arctan2((w*e).sum(1),(w*f).sum(1)); best[k]=d[k]; t_[k]=(i+t)[k]; th[k]=an[k]
        out.append((best,t_,th))
    return out
TP=[((-.105,.378),(530,872)),((.105,.378),(893,915)),((0,.178),(676,1277)),((-.180,.150),(330,1290)),((.215,.165),(850,1300)),((-.185,.37),(420,890)),((.205,.36),(930,905)),((-.140,.634),(500,515)),((-.140,.537),(500,650)),((-.215,.587),(415,580)),((-.065,.587),(590,580)),((.165,.562),(955,615)),((.190,.455),(990,765)),((0,.33),(715,960)),((0,.544),(700,640)),((-.185,.25),(325,1080)),((.21,.26),(870,1100)),((-.185,.11),(325,1345)),((.21,.125),(850,1350)),((0,.125),(676,1350))]
POLY=dict(ribs=[(505,868),(440,872),(345,960),(322,1100),(345,1275),(450,1300),(535,1255),(500,1130),(480,1010)],heart=[(405,515),(600,515),(600,650),(500,660),(440,730),(405,700)],lamp=[(918,600),(1000,600),(1035,760),(980,775)],bird=[(645,870),(700,830),(712,1000),(645,1030)],belly=[(545,1322),(740,1322),(740,1342),(545,1352)])
def torso():
    im=cv2.resize(body[:,int(60):540],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC).clip(0,1); H,W=im.shape[:2]; m=np.zeros((H,W),np.float32); s=2/K
    for n_,p in POLY.items(): n_=='bird' or cv2.fillPoly(m,[np.int32(g(p)*s)],1)
    base=np.stack([cv2.GaussianBlur(nd.percentile_filter(im[...,k],78,size=(61,61)).astype(np.float32),(0,0),14) for k in range(3)],2); r=clean(im/np.maximum(base,.05)); m=cv2.GaussianBlur(m,(0,0),3); r=1+(r-1)*m[...,None]
    return r,s
def lay(res,X,N,sel,strength=1.3):
    """res: plain skin on the chosen spots; the ink goes over it"""
    i=np.nonzero(sel)[0]; A=arm(X[i],N[i]); ink=np.ones((len(i),3)); 
    F_={q:flat(q)[0].astype(np.float32) for q in(-1,1)}; wa=np.zeros(len(i))
    for (d,t,th),side in zip(A,(-1,1)):
        g_=(1-ss(0,.02,d-np.interp(t,[0,1,2,3],[.200,.165,.115,.108])))*np.where(t<2.4,ss(.205,.235,np.abs(X[i,0])),ss(.155,.19,np.abs(X[i,0])))*ss(.02,.2,t)*(1-ss(6.5,6.8,t))*(np.sign(X[i,0])==side); wa=np.maximum(wa,g_)
        t=np.interp(t,[0,1,2,3,4,7],[0,2.2,3.0,3.5,4,7]) # same lengths as in the photo, shoulder to elbow
        # the photo's side of the arm; behind it, where no photo shows it, art from the other arm
        for q,c,dt in((side,0,0),(-side,-138,.35)):
            u=(np.degrees(th)-c+(18*(1-ss(1.3,2.2,t)) if side<0 and c==0 else 0)+180)%360-180; u=u/64; w=(1-ss(.93,1.08,np.abs(u)))*g_; r=F_[q]; r=r if c==0 else r[:,::-1]; v=samp(r,(u.clip(-1,1)+1)/2*(r.shape[1]-1),((t+dt).clip(0,7))/7*(r.shape[0]-1)); ink*=1+(v-1)*w[:,None]
    r,s=torso(); f=RB(g([a for a,_ in TP]),g([b for _,b in TP]),kernel='thin_plate_spline',smoothing=1e-4); x=X[i]; near=np.minimum(A[0][0],A[1][0]); w=ss(.02,.25,N[i,2])*(X[i,2]>-.24)*ss(.105,.125,x[:,1])*(1-ss(.68,.71,x[:,1]))*(1-wa)*np.where((x[:,1]<.36)&(np.abs(x[:,0])>.17),ss(.085,.105,near),1); q=f(x[:,:2]); v=samp(r.astype(np.float32),q[:,0]*s,q[:,1]*s); ink*=1+(v-1)*w[:,None]
    l=ink.mean(1,keepdims=True); col=l+(ink-l)*1.1; res[i]=(res[i]*np.maximum(col,.05)**strength).clip(0,1); return res
# ---- face
FP=[((-.01,.655),(310,118)),((-.30,.55),(160,175)),((.28,.55),(460,175)),((-.085,.274),(275,295)),((-.30,.312),(160,312)),((.075,.274),(360,295)),((.30,.312),(470,312)),((-.185,.225),(222,373)),((.17,.225),(412,373)),((-.01,.215),(316,372)),((-.01,.052),(318,455)),((-.147,.030),(247,480)),((.127,.030),(386,480)),((-.01,-.004),(318,510)),((-.10,-.010),(268,506)),((.08,-.010),(368,506)),((-.37,.12),(122,420)),((.355,.12),(500,420)),((-.36,-.06),(125,510)),((.35,-.06),(500,510)),((-.01,-.060),(313,545)),((-.01,.45),(310,215))]
def skin(res,Hn,Nh,sel,gain=None):
    im=load('ref/front.jpg'); i=np.nonzero(sel&(Hn[:,2]>.25)&(Hn[:,1]>-.10)&(Hn[:,1]<.75)&(np.abs(Hn[:,0])<.38)&(Nh[:,2]>.05))[0]; f=RB(g([a for a,_ in FP]),g([b for _,b in FP]),kernel='thin_plate_spline',smoothing=1e-5); x,y=Hn[i,0],Hn[i,1]; q=f(np.c_[x,y]); v=samp(im,180+1.1235*q[:,0],60+1.1235*q[:,1])
    k2=ss(.265,.295,x)[:,None]; q2=f(np.c_[-.008-x,y]); v=v*(1-k2)+samp(im,180+1.1235*q2[:,0],60+1.1235*q2[:,1])*k2   # a braid covers the outer end of one eye: the other eye's skin stands in
    hi=np.interp(y,[.05,.1,.15,.30,.36,.6],[.31,.33,.345,.34,.29,.20]); lo=np.interp(y,[.05,.1,.15,.30,.36,.6],[-.33,-.345,-.355,-.35,-.32,-.26]); so=np.interp(y,[.1,.15,.30,.36],[.10,.065,.065,.10]); w=ss(lo-.0,lo+so,x)*(1-ss(hi-so,hi,x))*(1-ss(.635,.69,y))*np.where(np.abs(x+.01)<.17,ss(-.040,-.018,y),ss(-.09,.03,y+.0))*ss(.08,.30,Nh[i,2])
    # tone: the photo was lit by a flash, so its broad light gives way to the model's, its pores and features stay
    from scipy.spatial import cKDTree
    P=Hn[i]; r=np.random.default_rng(0); o=np.nonzero(w>.03)[0]; sm=r.choice(o,min(24000,len(o)),False); t=cKDTree(P[sm]); d,j=t.query(P[sm],k=220,workers=4,distance_upper_bound=.07); ok=j<len(sm); j=np.minimum(j,len(sm)-1); med=lambda c:np.exp(np.nanmedian(np.where(ok[...,None],np.log(c[sm][j]+.02),np.nan),1))
    rich=np.array([1.0,.90,.86]); mo,ph=med(res[i]*rich),med(v); d,j=t.query(P,k=8,workers=4); q=1/(d+.004); q/=q.sum(1,keepdims=True); mo,ph=(mo[j]*q[...,None]).sum(1),(ph[j]*q[...,None]).sum(1); ns=(1-ss(.13,.19,np.abs(x+.01)))*(1-ss(.17,.25,y)); aim=np.median(mo[(w>.5)&(ns<.1)],0); ref=np.median(ph[(w>.5)&(ns<.1)],0); al=(.95-.72*ns)[:,None]
    gn=(mo/ph)**al*(aim/ref)**(1-al); v0=v.copy(); v=v*gn; mm=mo**al*0+np.exp((np.log(ph*gn+.02))); v=mm*(v/np.maximum(mm,.02))**(.62+.38*np.maximum(ns,1-ss(.31,.35,y)*1.))[:,None]; m=aim.mean(); l=v.mean(1); hot=l>1.18*m; l2=np.where(hot,1.18*m+.40*(l-1.18*m),l); c=v/np.maximum(l,.02)[:,None]; mix=ss(1.05*m,1.6*m,l)[:,None]*.75; c=c*(1-mix)+aim/m*mix; v=c*l2[:,None]; ew=np.exp(-(np.abs((np.abs(x+.003)-.187)/.115)**4+np.abs((y-.228)/.048)**4))[:,None]*.75; gd=v0*(aim/ref)*.98; gl_=gd.mean(1,keepdims=True); gd=(gl_+(gd-gl_)*np.array([1.05,1,.95])); gd=np.where(gl_>.30,gd*(.30+.35*(gl_-.30))/gl_,gd); v=v*(1-ew)+gd*ew; l=v.mean(1,keepdims=True); hue=aim/m; ch=v/np.maximum(l,.01); kc=(ss(.17,.22,y)*(1-ss(.36,.42,y)))[:,None]; ch=ch*(1-.62*kc)+hue*.62*kc; v=l*ch; print('photo skin',ref.round(2),'to',aim.round(2)); res[i]=res[i]*(1-w[:,None])+v*w[:,None]; return res,i,w
if __name__=='__main__':
    a=[(np.hstack(flat(s))*255).clip(0,255).astype(np.uint8) for s in(-1,1)]; r,_=torso(); t=(r*200).clip(0,255).astype(np.uint8); h=max(t.shape[0],560); o=np.zeros((h,t.shape[1]+600,3),np.uint8); o[:560,:300]=a[0]; o[:560,300:600]=a[1]; o[:t.shape[0],600:]=t; Image.fromarray(o).save('/tmp/ref/ink.jpg',quality=92)
