"""The standing figure bends into the stance: legs wide, knees bent, leaning in, fists together, mouth wide open. Runs inside ship.py on V, N, F (or alone through pose_try.py)."""
import numpy as np; from scipy.spatial.transform import Rotation as Ro; from scipy.optimize import least_squares
S_=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); r_=lambda *d:np.radians(np.array(d,float)); nv=len(V); P0=V.copy(); x,y,z=P0.T; MX=.015
hd=np.r_[np.clip(rg[:nb],0,1),np.ones(nv-nb)]
def cap(a,b,p=P0): a,b=np.array(a),np.array(b); t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1); return np.linalg.norm(p-a-t[:,None]*(b-a),axis=1),t
sh={-1:[-.185,.62,-.07],1:[.225,.62,-.07]}; el={-1:[-.235,.30,-.06],1:[.275,.30,-.06]}; wr={-1:[-.15,.045,.085],1:[.19,.045,.085]}; ti={-1:[-.02,-.10,.16],1:[.065,-.10,.16]}
hp={-1:[-.10,-.12,-.03],1:[.13,-.12,-.03]}; kn={-1:[-.18,-.52,.0],1:[.20,-.52,.0]}; an={-1:[-.22,-.93,-.05],1:[.245,-.93,-.05]}
im_=np.asarray(Image.open('sheet.png').convert('RGB'))/255.; col=im_[(uv[:,1]*2047).astype(int),(uv[:,0]*2047).astype(int)]; skin=(col[:,0]>1.28*col[:,2])&(col.mean(1)>.10)
# which part belongs to an arm
arm={}
for s in(-1,1):
    du,tu=cap(sh[s],el[s]); df,tf=cap(el[s],wr[s]); dh,th=cap(wr[s],ti[s]); up=1-S_(.062,.085,du); ins=(P0[:,0]-MX)*s
    w=np.where(y>.32,S_(.135,.175,ins-.02*S_(.5,.62,y))*(du<.13),0); lo=((df<.10)|(du<.085))&(y<.42)&(ins>np.interp(y,[.12,.2,.3],[.182,.172,.175])); w=np.where(y<=.36,np.maximum(w*S_(.30,.36,y),lo),w)
    hand=((dh<.085)&skin|(dh<.045)&(col[:,0]>1.2*col[:,2])&(z>.10))&(y<.09)&(z>.05); front_=(z>.142)&(y<.09)&(y>-.128)&(ins>0)&(dh<.09); shiny=(col.mean(1)>.30)&(np.linalg.norm(P0-np.array(wr[s])-[s*.02,0,.02],axis=1)<.075)&(z>.05)&(ins>.10); band=(np.linalg.norm(P0-np.array(wr[s]),axis=1)<.066)&(y<.10)&(ins>.075)&(z>(.03 if s>0 else .048)); w=np.where(y<.13,(hand|band|front_|shiny|((df<.046)&(y>.05)&(skin|(ins>.17)))|((df<.10)&(ins>.182)&(y>.09)&(df<.055)))*1.,w); w*=1-hd; w[nb:]=0; arm[s]=w

# loose specks join whatever surrounds them
import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc_
from scipy.spatial import cKDTree
_,wi=np.unique(np.round(P0[:nb]*1e5).astype(int),axis=0,return_inverse=True); wi=wi.ravel(); Fb=wi[F[(F<nb).all(1)]]; nw=wi.max()+1; E_=np.r_[Fb[:,[0,1]],Fb[:,[1,2]],Fb[:,[2,0]]]
Ad=sp.coo_matrix((np.ones(len(E_)),(E_[:,0],E_[:,1])),(nw,nw)).tocsr(); Ad=((Ad+Ad.T)>0).astype(float); dg=np.maximum(np.asarray(Ad.sum(1)).ravel(),1); first=np.zeros(nw,int); first[wi]=np.arange(nb)
def tidy(w):
    a=np.zeros(nw); np.maximum.at(a,wi,w[:nb])
    for val in(True,False):
        for _ in range(2):
            m=(a>.5)==val; k=np.nonzero(m)[0]; n_,l=cc_(Ad[k][:,k]); c=np.bincount(l); small=c[l]<c.max()*.25; a[k[small]]=0. if val else 1.
    return a
for s in(-1,1):
    a=tidy(arm[s]); yw=y[:nb][first]; xw=np.abs(x[:nb][first]-MX)
    for _ in range(12): a=np.where((yw<.13),.4*a+.6*(Ad@a)/dg,a)
    a=np.where(yw<.13,(a>.5)*1.,a); q=arm[s].copy(); q[:nb]=a[wi]; arm[s]=q

# the pants and the hips go on behind the hands and forearms; the arms get an inside where they were cut
import json; from scipy.interpolate import RBFInterpolator
ax=np.array([MX,-.03]); th=np.arctan2(x-ax[0],z-ax[1]); R0=np.hypot(x-ax[0],z-ax[1]); wa=np.maximum(arm[-1],arm[1]); near_a=cKDTree(P0[(wa>.5)&(y<.33)]).query(P0,workers=4)[0]; BX=np.array(json.load(open('patch.json')),float); add_=[]; SR=[]; from scipy.interpolate import RegularGridInterpolator
def patch(yt,yb,tm,k,nt,ny,off):
    f=(wa<.5)&(np.arange(nv)<nb)&(np.abs(th)<tm+.2)&(y>yb-.03)&(y<yt+.03)&(near_a>.012)&(z<.138); gt_,gy=np.meshgrid(np.linspace(-tm,tm,nt),np.linspace(yt,yb,ny)); g1,g2=gt_.ravel(),gy.ravel(); i=np.nonzero(f)[0]; tr=cKDTree(np.c_[th[i]*.15,y[i]]); L_=tr.query_ball_point(np.c_[g1*.15,g2],.011); ok=np.array([len(l)>2 for l in L_]); Rk=np.array([np.quantile(R0[i[l]],.3) if len(l)>2 else 0. for l in L_]); kq=np.c_[g1*.15,g2]
    Rg=RBFInterpolator(kq[ok],Rk[ok],smoothing=1e-2,kernel='linear')(kq); Rg=np.where(ok,np.minimum(Rg,Rk),Rg)-off; SR.append((th,RegularGridInterpolator((np.linspace(-yt,-yb,ny),np.linspace(-tm,tm,nt)),(Rg+off).reshape(ny,nt),bounds_error=False,fill_value=9.)(np.c_[-y,th]))); add_.append((np.stack([ax[0]+Rg*np.sin(g1),g2,ax[1]+Rg*np.cos(g1)],1).reshape(ny,nt,3),k,0,False))
patch(.118,-.21,1.65,3,51,28,.006); patch(.25,.105,2.1,4,51,14,.006)
def tube(a,b,r0,r1,k,s,n=10,m=9):
    a,b=np.array(a),np.array(b); d=(b-a)/np.linalg.norm(b-a); u=np.cross(d,[0,0,1.]); u/=np.linalg.norm(u); v=np.cross(d,u); t=np.linspace(0,1,m); an_=np.linspace(0,2*np.pi,n+1); r=(r0+(r1-r0)*t)*np.sqrt(np.clip(1-(2*t-1)**8,0,1)); add_.append((a+(b-a)*t[:,None,None]+r[:,None,None]*(np.cos(an_)[None,:,None]*u+np.sin(an_)[None,:,None]*v),k,s,True))
for s in(-1,1): tube(np.array(el[s])*.95+np.array(wr[s])*.05,np.array(wr[s]),.036,.021,4,s); tube(wr[s],np.array(ti[s])+[s*.02,.012,-.002],.024,.026,4,s)
arm[-1]=arm[-1]*(x<MX+.0075); arm[1]=arm[1]*(x>=MX+.0075)
# scraps go: bits of pants on the hands, flaps of arm on the hips
dw=np.minimum(*[np.linalg.norm(P0-np.array(wr[s])-[s*.01,0,.01],axis=1) for s in(-1,1)]); neu=(col[:,0]<1.17*col[:,2])&(col.mean(1)<.30); bad1=(wa>.5)&(y<.10)&(np.arange(nv)<nb)&neu&((dw>.042)|(z<.075)&(dw>.034))
Rs=np.minimum(SR[0][1],SR[1][1]); bad2=(wa<.5)&(np.arange(nv)<nb)&(R0>Rs+.014)&(near_a<.05)&(y>-.13)&(y<.25)
kill=(bad1[F].sum(1)>=2)|(bad2[F].any(1)&(wa[F].max(1)<.5)); print('scraps',kill.sum()); F=F[~kill]
both=(arm[-1][F].max(1)>.5)&(arm[1][F].max(1)>.5); F=F[~both]
aa={s:[arm[s]] for s in arm}; HV=[hd]; LV=[lv]
for X_p,k,s_,flip in add_:
    n1,n2=X_p.shape[:2]; PV=X_p.reshape(-1,3); i_=np.arange(n1*n2).reshape(n1,n2); PF=np.r_[np.c_[i_[:-1,:-1].ravel(),i_[1:,:-1].ravel(),i_[1:,1:].ravel()],np.c_[i_[:-1,:-1].ravel(),i_[1:,1:].ravel(),i_[:-1,1:].ravel()]]
    fn=np.cross(PV[PF[:,1]]-PV[PF[:,0]],PV[PF[:,2]]-PV[PF[:,0]]); PN=np.zeros_like(PV); [np.add.at(PN,PF[:,j],fn) for j in range(3)]; PN/=np.linalg.norm(PN,axis=1,keepdims=True)+1e-9
    out_=((PV-(PV.mean(0) if s_ else np.array([ax[0],0,ax[1]])))*PN*[1,0 if not s_ else 1,1]).sum(1).mean()
    if out_<0: PF=PF[:,::-1]; PN=-PN
    uu,vv=np.meshgrid(np.linspace(.05,.95,n2),np.linspace(.05,.95,n1)); m_=len(V); F=np.r_[F,PF+m_]; V=np.r_[V,PV]; N=np.r_[N,PN]; uv=np.r_[uv,(BX[k][:2]+np.c_[uu.ravel(),vv.ravel()]*BX[k][2:])/2048]; o=np.zeros(len(PV)); HV.append(o); LV.append(o+(k==3))
    for s in aa: aa[s].append(o+(s==s_))
hd=np.concatenate(HV); lv=lv_=np.concatenate(LV); arm={s:np.concatenate(aa[s]) for s in aa}; P0=V.copy(); x,y,z=P0.T; nv=len(V)
# arms and pants touch in the pictures: cut them apart, the pants get a patch where the hands were
aw=np.maximum(arm[-1],arm[1]); fa=aw[F]; low=(y[F]<.31).all(1); split=low&(fa.max(1)>.5)&(fa.min(1)<=.5); F=F[~split]; print('cut faces',split.sum())
# ---- the joints, outermost first; each turn fades in over the joint so nothing kinks
JAW=r_(15)[0]; lean,neck,spine=r_(27)[0],r_(-21)[0],np.array([MX,.08,-.05]); nk=np.array([MX,.70,-.06]); hip_rv={s:r_(-40,0,0) for s in(-1,1)}
sp_w=S_(-.05,.30,y); nk_w=np.maximum(S_(.66,.80,y)*(np.abs(x-MX)<.12),hd)
def turn(P,rv,pv,w): R=Ro.from_rotvec(np.asarray(rv)*np.asarray(w)[...,None] if np.ndim(w) else rv); return R.apply(P-pv)+pv,R
def spine_(P): # where the bent back carries a point that hangs on the shoulders
    q,_=turn(np.atleast_2d(P),[lean,0,0],spine,1.); return q[0]
goal={-1:np.array([MX-.105,-.005,.30]),1:np.array([MX+.105,-.005,.30])}; elb={-1:-1.,1:1.}; pose={}
for s in(-1,1):
    A,B,W,T_=[np.array(d[s]) for d in(sh,el,wr,ti)]; gt=np.array([MX+s*.035,-.13,.335])
    def fk(q):
        R1=Ro.from_rotvec(q[:3]); R2=Ro.from_rotvec(q[3:6]); f=lambda p:R1.apply(R2.apply(p-B)+B-A)+A
        return spine_(R1.apply(B-A)+A),spine_(f(W)),spine_(f(T_))
    def er(q): b,w_,t=fk(q); return np.r_[(w_-goal[s])*10,(t-gt)*4,(b[0]-(MX+s*.27))*3,q*.12]
    r=least_squares(er,np.zeros(6)); pose[s]=r.x; print('arm',s,'miss',np.linalg.norm(fk(r.x)[1]-goal[s]).round(3),'turns',np.degrees(r.x).round())
def ap(rv,pv,w):
    global V,N
    V,R=turn(V,rv,np.asarray(pv),w); N=R.apply(N)
for s in(-1,1):
    ew=np.where(arm[s]>.5,S_(.36,.24,y),0); ap(pose[s][3:],el[s],ew); ap(pose[s][:3],sh[s],arm[s])
an_w=S_(-.80,-.92,y); kn_w=S_(-.42,-.62,y); body=1-aw
for s in(-1,1):
    sd=S_(-.035,.035,(x-MX)*s) ; hw=S_(-.02,-.24,y)*sd*body; side=((x-MX)*s>0)*body
    thigh=Ro.from_euler('xz',[-38,s*11],degrees=True)*Ro.identity(); shin=52; tw=Ro.from_euler('y',s*16,degrees=True)
    foot=(tw*thigh*Ro.from_euler('x',shin,degrees=True)).inv()*Ro.from_euler('y',s*24,degrees=True)
    ap(foot.as_rotvec(),an[s],an_w*side); ap(r_(shin,0,0),kn[s],kn_w*side); ap((tw*thigh).as_rotvec(),hp[s],hw)
# the scream: jaw down, corners in, upper lip and nostrils up, brows pressed down
rim=P0[nb:nb+72]; c=rim.mean(0); W=np.ptp(rim[:,0]); print('mouth',c.round(3),W.round(3)); H_=np.ptp(rim[:,1]); fc=hd*(z>c[2]-.17)*(np.abs(x-c[0])<.11); ln=c[1]+np.clip(c[2]-.02-z,0,.2)*.45
jwt=S_(.004,-.022,y-ln)*fc*S_(c[2]-.16,c[2]-.05,z)*S_(c[1]-.135,c[1]-.085,y); ex=np.arange(nv)>=nb; pid_=np.r_[np.zeros(nb),pid+1,np.zeros(nv-nb-len(pid))]; jwt=np.where(pid_==1,(y<c[1])*1.,jwt); jwt=np.where(pid_==3,0,jwt)
lip=np.exp(-((np.abs(x-c[0])/(W*.62))**2+((y-c[1])/(H_*.9))**2)**1.5)*(z>c[2]-.06)*hd*(pid_!=3)*(pid_!=1); V[:,0]-=(x-c[0])*.13*lip
upl=np.exp(-((x-c[0])/(W*.45))**2-((y-c[1]-H_*.75)/(H_*.55))**2)*(z>c[2]-.05)*hd*(pid_<1); V[:,1]+=.006*upl
br=np.exp(-((np.abs(x-c[0])-.012)/.022)**2-((y-(c[1]+.150))/.012)**2)*(z>c[2]-.08)*hd*(pid_<1); V[:,1]-=.007*br; V[:,2]+=.003*br
ap([JAW,0,0],[c[0],c[1]+.045,c[2]-.125],jwt)
ap([neck,0,0],nk,nk_w); up=np.where(aw>.5,1.,sp_w); up=np.maximum(up,hd); ap([lean,0,0],spine,up)
