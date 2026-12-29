"""Lips' inner side, throat, tongue and the silver grills behind the opened mouth; braids that are really braided. All as extra pieces beside the head shape, in its own space."""
import sys; sys.path.insert(0,'/tmp/tr/body'); from fit import *; import see
Z_=np.load('mouth.npz'); P=Z_['nV'][Z_['loop']]; c=P.mean(0); print('mouth',c.round(3),np.ptp(P,axis=0).round(3)); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
Vs,Fs,Us,Is,Ms=[],[],[],[],[]; n0=0
def add(v,f,u,pid,mat):
    global n0; Vs.append(np.asarray(v,float)); Fs.append(np.asarray(f)+n0); Us.append(np.asarray(u,float)); Is.append(np.full(len(v),pid)); Ms.append(np.full(len(v),mat)); n0+=len(v)
def grid(X,u,pid,mat,wrap=False,flip=False):
    a,b=X.shape[:2]; i=np.arange(a*b).reshape(a,b); j=np.roll(i,-1,1) if wrap else None
    q=[(i[r,k],i[r+1,k],i[r+1,(k+1)%b],i[r,(k+1)%b]) for r in range(a-1) for k in range(b if wrap else b-1)]; f=np.array([t for A,B,C_,D in q for t in((A,B,C_),(A,C_,D))]); add(X.reshape(-1,3),f[:,::-1] if flip else f,u.reshape(-1,2),pid,mat)
# inner lips -> throat: the rim runs inwards, turns dark
n=72; t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[P,P[:1]],axis=0),axis=1))]; g=np.linspace(0,t[-1],n,endpoint=False); R_=np.stack([np.interp(g,t,np.r_[P,P[:1]][:,i]) for i in range(3)],1); d=R_-c
rings=[(1.,0.,0.),(.985,.018,.10),(1.0,.05,.30),(1.08,.11,.55),(1.12,.20,.8),(.95,.32,.95),(.5,.42,1.),(.02,.45,1.)]
zf=lambda q,k:q+(c[2]-.02-q)*k
X=np.stack([np.c_[c[0]+d[:,0]*s,c[1]+d[:,1]*s,zf(R_[:,2],min(1,b*3))-b] for s,b,_ in rings]); u=np.stack([np.c_[np.linspace(.1,.9,n),np.full(n,v)] for _,_,v in rings]); grid(X,u,1,-.6,wrap=True)
W=np.ptp(P[:,0]); xc=(P[:,0].max()+P[:,0].min())/2; mid=np.abs(P[:,0]-xc)<W*.12; yu=P[mid&(P[:,1]>c[1]),1].mean(); yl=P[mid&(P[:,1]<c[1]),1].mean(); zu=P[mid&(P[:,1]>c[1]),2].mean(); zl=P[mid&(P[:,1]<c[1]),2].mean(); print('upper lip',yu.round(3),zu.round(3),'lower',yl.round(3),zl.round(3),'width',W.round(3))
# teeth: rounded little blocks along two arches
def arch(y0,h,z0,wd,cnt,up,sizes):
    s=np.array(sizes,float); s=np.r_[s[::-1],s]; e=np.r_[0,np.cumsum(s)]; e=(e/e[-1]-.5)*2; th=np.linspace(-1,1,400); ax=wd*np.sin(th*1.25)/np.sin(1.25); az=-(1-np.cos(th*1.25))*wd*1.25; L=np.r_[0,np.cumsum(np.hypot(np.diff(ax),np.diff(az)))]; L=(L/L[-1]-.5)*2
    for i in range(len(s)):
        m=(e[i]+e[i+1])/2; hw=(e[i+1]-e[i])/2*.995; a,b=7,7; uu,vv=np.meshgrid(np.linspace(-1,1,a),np.linspace(-1,1,b)); sx=np.sign(uu)*np.abs(uu)**.75; sy=np.sign(vv)*np.abs(vv)**.75; bulge=(1-np.abs(uu)**3.5)*(1-np.abs(vv)**4); lp=m+hw*sx*(1-.10*np.clip(sy*(1 if up else -1),-1,1)*-1*.5); X0=np.interp(lp,L,ax); Z0=np.interp(lp,L,az); tx=np.interp(m,L,np.gradient(ax,L)); tz=np.interp(m,L,np.gradient(az,L)); nl=np.hypot(tx,tz); nrm=np.array([-tz/nl,tx/nl]); nrm=nrm if nrm[1]>0 else -nrm; hh=h*(1.06 if min(i,len(s)-1-i)==len(s)//2-1 else 1 if min(i,len(s)-1-i)!=len(s)//2-3 else 1.05); 
        Y=y0+(-1 if up else 1)*hh*(sy*.5+.5); th_=.030*bulge; X=np.stack([xc+X0+nrm[0]*th_,Y,z0+Z0+nrm[1]*th_],-1); grid(X[:, :] ,np.stack([(uu+1)/2*.96+.02,(vv+1)/2*.96+.02],-1),0,-.6,flip=not up)
wd=W*.40; hU=.105; hL=.088
arch(yu+.020,hU,zu-.055,wd,10,True,[1.15,.9,1.0,.9,.9,.9]); arch(yl-.015,hL,zl-.040,wd*.95,10,False,[.72,.78,.92,.95,.95,.95])
# tongue
a,b=np.meshgrid(np.linspace(0,np.pi,9),np.linspace(0,2*np.pi,14,endpoint=False),indexing='ij'); T=np.stack([xc+W*.27*np.sin(a)*np.cos(b),yl+.035+.055*np.sin(a)*np.sin(b),zl-.21+.15*np.cos(a)],-1); grid(T,np.stack([b/7+.05,np.full(a.shape,.22)],-1),1,-.6,wrap=True)
# ---- braids
O=trimesh.load('out/hd_old.ply',process=False); q,_=trimesh.sample.sample_surface(O,900000,seed=0); hx=np.median(q[(q[:,1]>.1),0]); hz=(np.quantile(q[q[:,1]>.45,2],.02)+np.quantile(q[q[:,1]>.45,2],.98))/2; az=np.arctan2(q[:,0]-hx,q[:,2]-hz); rr=np.hypot(q[:,0]-hx,q[:,2]-hz); top=q[:,1].max(); print('head axis',hx.round(3),hz.round(3),'top',top.round(3)); BR=.034
def braid(phi,y0,y1,rad=BR,sway=0,hang=0,seed=0,out=0.):
    r=np.random.default_rng(seed); ys=np.arange(y0,y1,-.02); A=np.abs((az-phi+np.pi)%(2*np.pi)-np.pi)<.085; R=[]
    for y in ys: s=A&(np.abs(q[:,1]-y)<.025); R.append(np.quantile(rr[s],.96) if s.sum()>20 else np.nan)
    R=np.array(R); bad=np.isnan(R); R[bad]=np.interp(np.nonzero(bad)[0],np.nonzero(~bad)[0],R[~bad]); mx=R[0]
    # it lies on the hair, then hangs free from the widest point and never cuts back in under the jaw
    E_=R.copy()
    for i in range(1,len(R)):
        E_[i]=max(R[i],E_[i-1]-.0035) if ys[i]>-.42 else E_[i-1]-.001
    E_=np.convolve(np.pad(E_,4,'edge'),np.ones(9)/9,'valid')+out; k_=np.clip((y0-ys)/(y0-y1),0,1); ph=phi+sway*k_**2+.05*np.sin(k_*5+seed)*k_; C_=np.stack([hx+E_*np.sin(ph),ys,hz+E_*np.cos(ph)],1); C_+=hang*np.c_[np.sin(ph),0*ph,np.cos(ph)]*(k_**4)[:,None]
    weave(C_,np.array([np.sin(phi),0,np.cos(phi)]),rad)
def weave(C_,O0,rad,tips=(.6,.95,1,.62,.18)):
    t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C_,axis=0),axis=1))]; per=rad*3.5; m=max(12,int(t[-1]/per*6)); g=np.linspace(0,t[-1],m); K=np.stack([np.interp(g,t,C_[:,i]) for i in range(3)],1); T_=np.gradient(K,axis=0); T_/=np.linalg.norm(T_,axis=1,keepdims=True); O_=np.repeat(O0[None],m,0); O_-=T_*(O_*T_).sum(1,keepdims=True); O_/=np.linalg.norm(O_,axis=1,keepdims=True); S_=np.cross(T_,O_); tp=np.interp(g/t[-1],[0,.06,.55,.93,1],tips)
    for s in range(3):
        a=2*np.pi*(g/per)+2*np.pi*s/3; cen=K+(S_*(np.sin(a)*rad*.52*tp)[:,None])+(O_*(np.sin(2*a)*rad*.30*tp)[:,None]); w=5; an=np.linspace(0,2*np.pi,w,endpoint=False); X=cen[:,None]+(S_[:,None]*np.cos(an)[None,:,None]*.52+O_[:,None]*np.sin(an)[None,:,None]*.46)*rad*tp[:,None,None]
        u=np.stack(np.broadcast_arrays((np.abs(((an/np.pi/2)*2)%2-1))[None,:]*.9+.05,(np.abs((g/per*1.5+s*.3)%2-1))[:,None]*.9+.05),-1); grid(X,u,2,-.6,wrap=True,flip=False)
D=np.pi/180
# thrown by the head bang: every braid leaves the scalp, flies out and droops at the end. angle round the head, root height, length, lift at the root, lift at the tip, swing
B_=[(-24,.80,1.35,40,-28,-1.1),(26,.82,1.75,66,26,.75),(-52,.70,1.45,24,-20,-.45),(47,.74,1.60,38,16,.6),(-78,.62,1.40,14,-52,-.25),(74,.64,1.55,20,-30,.35),(-100,.66,1.60,30,-10,.4),(98,.56,1.35,2,-62,-.25),(-124,.55,1.35,4,-56,.3),(122,.64,1.45,30,-16,-.4),(-148,.66,1.45,34,-22,.35),(146,.55,1.35,8,-56,-.3),(-170,.55,1.3,2,-60,.3),(168,.70,1.5,40,-8,-.4),(-66,.80,1.45,48,10,.55),(110,.80,1.4,54,-4,.5)]
def fly(phi,y0,L,e0,e1,sw,seed):
    A=np.abs((az-phi+np.pi)%(2*np.pi)-np.pi)<.12; s=A&(np.abs(q[:,1]-y0)<.04); R0=np.quantile(rr[s],.9) if s.sum()>20 else .12; m=90; k_=np.linspace(0,1,m); r=np.random.default_rng(seed)
    e=np.radians(e0+(e1-e0)*k_**1.2+16*np.sin(k_*7+seed*1.7)*k_); ph=phi+sw*k_+.22*np.sin(k_*6+seed*2)*k_; d=np.stack([np.cos(e)*np.sin(ph),np.sin(e),np.cos(e)*np.cos(ph)],1); C_=np.array([hx+(R0-.05)*np.sin(phi),y0,hz+(R0-.05)*np.cos(phi)])+np.r_[np.zeros((1,3)),np.cumsum((d[1:]+d[:-1])/2,0)]*L/(m-1); weave(C_,np.array([0,1.,.12]),BR*1.12,(1.,1.,1,.7,.2))
if len(sys.argv)<2:
    for i,(p_,a_,L,e0,e1,sw) in enumerate(B_): fly(p_*D,a_,L,e0,e1,sw,i)
V=np.concatenate(Vs);F=np.concatenate(Fs); m=trimesh.Trimesh(V,F,process=False); N=np.asarray(m.vertex_normals); np.savez('extras.npz',V=V,F=F,N=N,uv=np.concatenate(Us),pid=np.concatenate(Is),mat=np.concatenate(Ms)); print('extra triangles',len(F))
H=trimesh.load('out/hd_1.ply',process=False); a,i=trimesh.sample.sample_surface(H,4000000,seed=0); b,j=trimesh.sample.sample_surface(m,3500000,seed=0); Q=np.r_[a,b]; NN=np.r_[np.asarray(H.face_normals)[i],np.asarray(m.face_normals)[j]]
fl=np.r_[np.zeros(len(a),bool),np.concatenate(Is)[F[j][:,0]]<2]; NN[fl&(NN[:,2]<0)]*=-1
Image.fromarray((np.hstack([see.rend(np.array([y,.1,0,.15,.46,0,0]),Q,NN,1000) for y in(0,.7,np.pi/2,np.pi)])*255).astype(np.uint8)).resize((2400,600),1).save('/tmp/ref/hv.jpg')
Image.fromarray((np.hstack([see.rend(np.array([y,.1,0,.15,1.1,0,-.25]),Q,NN,1000) for y in(0,.6)])*255).astype(np.uint8)).save('/tmp/ref/hm.jpg')
