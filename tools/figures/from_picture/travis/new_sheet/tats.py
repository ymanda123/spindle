"""The tattoos: his own drawings, lifted off a photo and rolled round the arms and over the front; the back's swirls redrawn as clean lines from the sheet."""
import numpy as np,cv2; from PIL import Image; from scipy.interpolate import RBFInterpolator as RB; from scipy import ndimage as nd; from scipy.spatial import cKDTree
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); K=2.813; g=lambda P:np.array(P,float); G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
def load(p): return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)/255
def samp(im,x,y): return np.concatenate([cv2.remap(im,a[None,:,0],a[None,:,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)[0] for a in np.array_split(np.c_[x,y].astype(np.float32),len(x)//30000+1)])
body=load('ref/body.jpg'); f2=lambda q:np.c_[60+q[:,0]/K,q[:,1]/K]
ARM={-1:(g([(332,480),(312,600),(283,800),(245,1000),(190,1180),(163,1330),(165,1500),(180,1670)]),g([88,124,108,93,81,75,66,57])),1:(g([(948,580),(988,700),(978,860),(1000,1030),(1030,1200),(1064,1370),(1095,1520),(1116,1670)]),g([86,80,78,62,66,63,57,48]))}
def clean(r): r=r.clip(.08,1.06).copy(); r[...,1]=np.minimum(r[...,1],r[...,0]*1.12); r[...,2]=np.minimum(r[...,2],np.maximum(r[...,1]*1.02,.0)); r[...,2]=np.minimum(r[...,2],r[...,0]*1.15); a=ss(.09,.26,1-r.min(2,keepdims=True)); return 1+(r-1)*a
def flat(side,nt=1120,nu=300):
    """the arm in the photo rolled out, outer to inner edge, its own light taken off"""
    C,h=ARM[side]; t=np.linspace(0,7,nt); cx,cy,hw=[np.interp(t,np.arange(8),q) for q in(C[:,0],C[:,1],h)]; u=np.linspace(-1,1,nu); X=cx[:,None]+hw[:,None]*u*(1 if side<0 else -1); Y=np.repeat(cy[:,None],nu,1); q=f2(np.c_[X.ravel(),Y.ravel()]); im=samp(body,q[:,0],q[:,1]).reshape(nt,nu,3).astype(np.float32); im=G(im,1.2); im=im+.5*(im-G(im,4.))
    lo=cv2.resize(im,(150,560),interpolation=cv2.INTER_AREA); base=np.stack([G(nd.percentile_filter(lo[...,k],80,size=(130,35)).astype(np.float32),12) for k in range(3)],2); r=lo/np.maximum(base,.05); m=((lo[...,1]>lo[...,0]*.93)&(lo[...,0]<.75)&(lo[...,1]>1.15*lo[...,2])).astype(np.float32); e=np.abs(np.linspace(-1,1,150))[None]; m=m*(e>.72); t2=np.linspace(0,7,560)
    tt=t2[:,None]*185.7; px=(np.linspace(0,1,150)*500)[None]; y_=[0,60,100,150,200,250,300,340]; m=np.where(tt<330,0,m)
    if side<0: m=np.maximum(m,(px<np.interp(tt,y_,[215,165,135,112,100,92,70,0]))|((px>445)&(tt>300)&(tt<560))|((px>410)&(tt>545)&(tt<725))|((px>250)&(tt>625)&(tt<720)))
    else: m=np.maximum(m,(px<np.interp(tt,y_,[195,125,85,72,50,20,0,0]))|((tt>288)&(tt<418))|((px>205)&(tt>205)&(tt<420))|((px>355)&(tt>=418)&(tt<725))|((px>205)&(tt<230))|((px>60)&(tt>655)&(tt<685)))
    m=m.astype(np.float32); b2=np.maximum(np.stack([G(nd.percentile_filter(r[...,c],75,size=(34,34)).astype(np.float32),6) for c in range(3)],2),.3)**.6; up=lambda a:cv2.resize(a,(nu,nt),interpolation=cv2.INTER_LINEAR); r=im/np.maximum(up(base)*up(b2),.05); m=up(G(cv2.dilate(m,np.ones((9,7))),3))[...,None]; r=clean(r)**np.interp(np.linspace(0,7,nt),[0,1.5,1.9],[1.7,1.7,1.])[:,None,None]; return 1+(r-1)*(1-m)
# the stage picture: his other arm, the bird, the portrait
JK=756/619; jump=load('ref/jump.jpg'); OU=g([(392,272),(420,281),(440,305),(462,326),(482,347),(500,368),(510,395),(516,425),(524,452)]); IN=g([(380,300),(395,325),(411,338),(430,352),(450,368),(468,382),(476,402),(490,430),(502,455)]); JC=np.r_[0,np.cumsum(np.linalg.norm(np.diff((OU+IN)/2,axis=0),axis=1))]
def even(r,k,w,p):      # shadows are wide, ink is thin: what stays dark over a wide patch comes up
    lo=cv2.resize(r.mean(2),None,fx=1/k,fy=1/k,interpolation=cv2.INTER_AREA); b=G(nd.percentile_filter(lo,85,size=(w*2+1,w*2+1)).astype(np.float32),w*.35); return r/np.maximum(cv2.resize(b,(r.shape[1],r.shape[0])),.12)[...,None]**p
def flatj(nt=1120,nu=300):
    t=np.linspace(0,JC[-1],nt); o,i=[np.c_[np.interp(t,JC,E[:,0]),np.interp(t,JC,E[:,1])] for E in(OU,IN)]; u=np.linspace(.04,.96,nu); q=o[:,None]*(1-u[None,:,None])+i[:,None]*u[None,:,None]; im=samp(jump,q[...,0].ravel()*JK,q[...,1].ravel()*JK).reshape(nt,nu,3).astype(np.float32); im=G(im,1.5); im=im+.5*(im-G(im,5.)); lo=cv2.resize(im,(150,560),interpolation=cv2.INTER_AREA); base=cv2.resize(np.stack([G(nd.percentile_filter(lo[...,k],78,size=(60,36)).astype(np.float32),8) for k in range(3)],2),(nu,nt)); r=im/np.maximum(base,.05); r=even(r,2.,13,.92); r=clean(r); l=r.mean(2,keepdims=True); return (l+(r-l)*.5)**1.45
JTP=[((.135,.455),(353,359)),((-.12,.455),(267,357)),((0,.218),(315,443)),((-.165,.17),(278,450)),((.165,.17),(390,452)),((0,.42),(309,367)),((.187,.48),(398,335)),((.160,.32),(395,400)),((-.165,.34),(275,385)),((.150,.598),(376,296)),((.11,.68),(357,262)),((0,.55),(312,322))]
JPOLY=[[(294,338),(327,338),(336,375),(320,400),(298,400),(294,370)],[(345,380),(384,380),(386,440),(374,453),(346,447),(343,400)],[(330,298),(368,298),(368,342),(335,342)],[(364,280),(386,280),(402,300),(399,311),(385,316),(366,300)]]
def torsoj():
    x0,y0,x1,y1=260,250,420,470; im=samp(jump,*[a.ravel() for a in np.meshgrid(np.arange(x0,x1,.2)*JK,np.arange(y0,y1,.2)*JK)]).reshape(1100,800,3).astype(np.float32); im=G(im,1.5); im=im+.5*(im-G(im,5.)); m=np.zeros(im.shape[:2],np.float32); [cv2.fillPoly(m,[np.int32((g(p)-[x0,y0])*5)],1) for p in JPOLY]; lo=cv2.resize(im,(200,275),interpolation=cv2.INTER_AREA); base=cv2.resize(np.stack([G(nd.percentile_filter(lo[...,k],80,size=(21,21)).astype(np.float32),5) for k in range(3)],2),(800,1100)); r=even(im/np.maximum(base,.05),4.,13,.92); bz=np.zeros(r.shape[:2],np.float32); cv2.rectangle(bz,(215,440),(330,600),1,-1); bz=G(bz,10)[...,None]; r=r*(1-bz)+even(r,4.,5,1.)*bz; r=clean(r); r=1-(1-r)*(1-.45*bz); l=r.mean(2,keepdims=True); r=(l+(r-l)*.5)**1.6; return 1+(r-1)*G(m,7)[...,None],lambda q:((q[:,0]-x0)*5,(q[:,1]-y0)*5)
# the arm's middle line on this figure (his left; the other is its mirror): shoulder to wrist
AX=g([(.205,.645,-.06),(.225,.56,-.06),(.228,.48,-.065),(.242,.36,-.07),(.254,.28,-.061),(.260,.24,-.047),(.254,.20,-.021),(.247,.16,.003),(.240,.12,.025),(.230,.075,.052)]); AL=np.r_[0,np.cumsum(np.linalg.norm(np.diff(AX,axis=0),axis=1))]; EL=AL[5]-.015
QY=([0,EL,EL+.004,AL[-1]],[480,1075,1170,1535]); QJ=([0,EL,AL[-1]],[0,135,217])
def arms(X,N):
    P=np.c_[np.abs(X[:,0]),X[:,1:]]; Nn=np.c_[N[:,0]*np.sign(X[:,0]+1e-9),N[:,1:]]; best=np.full(len(X),9.); s=np.zeros(len(X)); th=np.zeros(len(X))
    for i in range(len(AX)-1):
        a,b=AX[i],AX[i+1]; v=b-a; t=np.clip(((P-a)@v)/(v@v),0,1); c=a+t[:,None]*v; d=np.linalg.norm(P-c,axis=1); k=d<best; ax=v/np.linalg.norm(v); f=np.array([0,0,1.]); f=f-(f@ax)*ax; f/=np.linalg.norm(f); e=np.cross(ax,f); e=e*np.sign(e[0]); w=.65*(P-c)/np.maximum(d,.01)[:,None]+.35*Nn; an=np.degrees(np.arctan2(w@e,w@f)); best[k]=d[k]; s[k]=(AL[i]+t*np.linalg.norm(v))[k]; th[k]=an[k]
    return best,s,th   # th: 0 front, 90 outer side
def armmask(X,best,s): b=np.interp(X[:,1],[.1,.36,.48,.56,.62,.66],[.19,.183,.183,.182,.165,.14]); return ss(b-.004,b+.012,np.abs(X[:,0]))*(1-ss(.10,.115,best))*(1-ss(AL[-1]-.02,AL[-1],s))*(1-ss(.655,.675,X[:,1]))
q_=lambda x,y:(x*.789+56,y*.789+422)
TP=[((-.12,.455),q_(617,565)),((.135,.455),q_(1055,618)),((0,.218),q_(785,1085)),((-.165,.175),q_(352,1080)),((.165,.175),q_(1000,1110)),((-.185,.47),q_(385,480)),((.187,.47),q_(1120,560)),((-.165,.30),q_(335,850)),((.160,.30),q_(1020,850)),((0,.42),q_(830,640)),((0,.152),q_(760,1172)),((-.158,.600),q_(565,195)),((-.158,.645),q_(565,130)),((-.12,.600),q_(622,195)),((.172,.595),q_(1155,330)),((.172,.64),q_(1140,250)),((.20,.595),q_(1200,330)),((0,.55),q_(830,330))]
D_=lambda P:[q_(*p) for p in P]
POLY=[D_([(560,570),(500,560),(400,690),(335,800),(340,1010),(370,1110),(500,1130),(610,1040),(600,960),(540,890),(530,760),(565,600)]),D_([(480,120),(640,125),(690,200),(690,270),(560,290),(480,400),(445,370),(450,250)]),D_([(615,1130),(860,1125),(860,1190),(740,1195),(615,1165)])]
def torso():
    im=cv2.resize(body[:,60:540],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC).clip(0,1); im=im+.7*(im-G(im,3.5)); H,W=im.shape[:2]; m=np.zeros((H,W),np.float32); s=4/K; [cv2.fillPoly(m,[np.int32(g(p)*s)],1) for p in POLY]; lo=cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA); base=cv2.resize(np.stack([G(nd.percentile_filter(lo[...,k],80,size=(31,31)).astype(np.float32),7) for k in range(3)],2),(W,H)); r=clean(even(im/np.maximum(base,.05),4.,14,.7)); return 1+(r-1)*G(m,6)[...,None],s
def lines(I,M):
    """soft ink in a picture -> clean strokes: how much each spot is a dark ridge, run along the stroke's own direction"""
    L=np.log(I+.03); R=0
    for sg in(5.,7.):
        b=G(L,sg); xx,yy,xy=cv2.Sobel(b,-1,2,0,ksize=5),cv2.Sobel(b,-1,0,2,ksize=5),cv2.Sobel(b,-1,1,1,ksize=5); e=.5*(xx+yy)+np.sqrt((.5*(xx-yy))**2+xy**2); R=np.maximum(R,(e*sg*sg).clip(0))
    b=G(L,5.); gx,gy=cv2.Sobel(b,-1,1,0),cv2.Sobel(b,-1,0,1); a,c,d=[G(q,14.) for q in(gx*gx,gy*gy,gx*gy)]; an=.5*np.arctan2(2*d,a-c)+np.pi/2; vx,vy=np.cos(an).astype(np.float32),np.sin(an).astype(np.float32); H,W=I.shape; yy,xx=np.mgrid[:H,:W].astype(np.float32); O=R.copy(); n=1.
    for sgn in(1,-1):
        px,py=xx.copy(),yy.copy(); ox,oy=vx*sgn,vy*sgn
        for k in range(26): px+=ox*1.5; py+=oy*1.5; ux,uy=[cv2.remap(q,px,py,1) for q in(vx,vy)]; f=np.sign(ux*ox+uy*oy); ox,oy=ux*f,uy*f; w=np.exp(-(k/15)**2); O+=w*cv2.remap(R.astype(np.float32),px,py,1); n+=w
    O/=n; O*=M; s=np.percentile(O[M>.9],92); return O/s
def lay(res,X,N,HW,wide,strength=1.25,back=1.):
    L=lambda q:q.mean(-1); sel=np.nonzero((HW<.4)&(X[:,1]>.07)&(X[:,1]<.70)&(res[:,0]>1.15*res[:,2])&(L(res)>.04))[0]; x,n=X[sel],N[sel]; best,s,th=arms(x,n); am=armmask(x,best,s); wd=wide[sel]; ok=wd[:,0]>0; ink=np.ones((len(sel),3)); r0=res[sel].copy()
    # front of the body
    r,k=torso(); f=RB(g([a for a,_ in TP]),g([b for _,b in TP]),kernel='thin_plate_spline',smoothing=1e-5); q=f(x[:,:2]); tv=samp(r.astype(np.float32),q[:,0]*k,q[:,1]*k); tw=ss(.0,.28,n[:,2])*(1-am)*ss(.135,.15,x[:,1])*(1-ss(.655,.675,x[:,1]))*(np.abs(x[:,0])>0); rj,fj=torsoj(); f2_=RB(g([a for a,_ in JTP]),g([b for _,b in JTP]),kernel='thin_plate_spline',smoothing=1e-5); jx,jy=fj(f2_(x[:,:2])); tj=samp(rj.astype(np.float32),jx,jy); ink*=1+(tv-1)*tw[:,None]; ink*=1+(tj-1)*tw[:,None]; artj=G(np.any(np.abs(rj-1)>.05,2).astype(np.float32),25); art=G(np.any(np.abs(r-1)>.05,2).astype(np.float32),30); aw=np.maximum(samp(art,q[:,0]*k,q[:,1]*k),samp(artj,jx,jy))*tw
    # arms: the photo's art faces front and out, the other arm's art fills the far side
    F_={-1:flat(-1).astype(np.float32),1:flatj().astype(np.float32)}
    for side in(-1,1):
        on=am*(np.sign(x[:,0])==side); c0=np.interp(s,[0,.12,EL,AL[-1]],[58,54,42,50] if side<0 else [22,38,42,50])
        for a,cc,wdg in((side,0,None),(-side,172,None)):
            W_={-1:np.interp(s,[0,.2,EL,AL[-1]],[50,54,56,58]),1:np.interp(s,[0,.2,EL,AL[-1]],[70,70,60,54])}; wdg=W_[a]; cc=0 if a==side else W_[1]+W_[-1]-3; u=((th-c0-cc+180)%360-180)/wdg; w=(1-ss(.86,1.05,np.abs(u)))*on; ty=np.interp(np.interp(s,*QY),ARM[-1][0][:,1],np.arange(8))/7 if a<0 else np.interp(s,*QJ)/JC[-1]; v=samp(F_[a],(1-u.clip(-1,1))/2*299,ty*1119); ink*=1+(v-1)*w[:,None]
    # the sheet's own soft ink gives way under the drawings
    l=L(r0); lw=np.maximum(L(wd),.02); k_=np.where(ok&(l<lw),(lw/np.maximum(l,.02)),1); e=np.maximum(am*.8,aw*.6); r0=r0*(1+(k_.clip(1,3)**e-1))[:,None]; hue=wd*(L(r0)/lw)[:,None]; m=(ok*e*.7)[:,None]; r0=r0*(1-m)+hue*m
    li=ink.mean(1,keepdims=True); ink=(li+(ink-li)*1.25).clip(.05,1.05); r0=r0*ink**strength
    # the back
    B=np.nonzero((n[:,2]<.0)&(am<.3)&(x[:,1]>.15))[0]; S=1500; w_=.42; pxx=((-x[B,0]/w_)+.5)*S; pyy=((.69-x[B,1])/.56)*S*.56/w_; H=int(S*.56/w_)+1; I=np.zeros((H,S),np.float32); C=np.zeros((H,S),np.float32); iy,ix=pyy.astype(int).clip(0,H-1),pxx.astype(int).clip(0,S-1); np.add.at(I,(iy,ix),(L(res[sel][B])/lw[B]).clip(.2,1.3)); np.add.at(C,(iy,ix),1); I=G(I,2.)/np.maximum(G(C,2.),1e-4); M=(G(C,6.)>.02).astype(np.float32); I=np.where(M>0,I,1); M=G(cv2.erode(M,np.ones((25,25))),8.); O=lines(I,M).astype(np.float32); v=samp(np.dstack([O,O]),pxx,pyy)[:,0]; k_=ss(.36,1.15,v)*ss(0,.25,-n[B,2])*(1-am[B]*3).clip(0,1); sm=(1-ss(.2,.6,v))*ss(0,.25,-n[B,2]); r0[B]*=(1+sm*.15*((lw[B]/np.maximum(L(r0[B]),.02)).clip(1,2)-1))[:,None]; r0[B]*=1-back*.50*k_[:,None]*np.array([.94,1.,1.02]); res[sel]=r0; return res
if __name__=='__main__': r,_=torso(); a=np.hstack([flat(-1),flatj()]); r=cv2.resize(r,None,fx=.5,fy=.5); h=max(len(a),len(r)); o=np.zeros((h,a.shape[1]+r.shape[1],3)); o[:len(a),:a.shape[1]]=a; o[:len(r),a.shape[1]:]=r; Image.fromarray((o*220).clip(0,255).astype(np.uint8)).save('/tmp/ref/ink.jpg',quality=92)
