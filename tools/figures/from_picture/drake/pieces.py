"""Real pieces on the joined shape: six woven braids along the cornrows of the pictures, rimless glasses, ear studs, watch, bead and silver bracelets, microphone. Writes chains.npz (V F N uv kind).
Kinds: 0 pave 1 stone 2 braid 3 silver 4 black 5 grille 6 lens edge 7 watch face 8-11 beads"""
import sys,os,json; sys.path.insert(0,'/tmp/dr/head'); os.chdir('/tmp/dr/head'); from fit import axes,proj; import numpy as np,trimesh; from scipy.interpolate import PchipInterpolator as PC; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI; os.chdir('/tmp/dr')
J=dict(np.load('join.npz')); m=trimesh.load('out/full.ply',process=False); BV,F=np.asarray(m.vertices),np.asarray(m.faces); R,s,t0=J['R'],float(J['s']),J['t']; toH=lambda X:(X-t0)@R/s; toW=lambda X:X*s@R.T+t0; HM=trimesh.Trimesh(toH(BV),F,process=False); ry=RI(HM); rw=RI(m); C=json.load(open('head/cams.json')); FL=np.load('head/flow.npz'); SC=json.load(open('head/scale.json')); r=np.random.default_rng(2); O=[[],[],[],[],[]]; n0=0
nrm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def add(V,F,N,uv,kind,world=True):
    global n0
    if not world: V=toW(V); N=N@R.T
    fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); f=(fn*N[F[:,0]]).sum(1)<0; F=F.copy(); F[f]=F[f][:,::-1]
    for q,x in zip(O,(V,F+n0,N,np.broadcast_to(uv,(len(V),2)).clip(0,1),np.full(len(V),kind) if np.isscalar(kind) else kind)): q.append(x)
    n0+=len(V)
def cast(k,P):
    """points of a picture -> spots on the head (head space), with the surface direction there"""
    P=np.array(P,float); p=np.array(C[k]); fl=FL[k].astype(float); q=P.copy()
    for _ in range(12): q=P-fl[q[:,1].astype(int).clip(0,959),q[:,0].astype(int).clip(0,959)]
    A=axes(p); eye=np.array([0,0,1/p[3]])@A; u=np.c_[(q[:,0]/960-.5-p[5])/p[4],(.5+p[6]-q[:,1]/960)/p[4],np.zeros(len(q))]@A; d=nrm(u-eye); loc,ri,ti=ry.intersects_location(np.tile(eye,(len(d),1)),d,multiple_hits=False); X=np.full((len(q),3),np.nan); N=X.copy(); X[ri]=loc; N[ri]=HM.face_normals[ti]; return X,N
def top(x,z): o=np.c_[x,np.full(len(x),2.),z]; loc,ri,ti=ry.intersects_location(o,np.tile([0,-1.,0],(len(o),1)),multiple_hits=False); X=np.full((len(o),3),np.nan); X[ri]=loc; return X
def path(P,n=70):
    P=P[~np.isnan(P[:,0])]; t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; k=np.r_[True,np.diff(t)>1e-4]; K=PC(t[k],P[k])(np.linspace(0,t[-1],n)); 
    for _ in range(4): K[1:-1]=(K[:-2]+2*K[1:-1]+K[2:])/4
    return K
def weave(K0,rad,prof,fuzz=.25):
    t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K0,axis=0),axis=1))]; per=rad*4.1; m_=int(t[-1]/per*8); g=np.linspace(0,t[-1],m_); K=PC(t,K0)(g); T_=nrm(np.gradient(K,axis=0)); near,_,ti=trimesh.proximity.closest_point(sk,K); O_=sk.face_normals[ti]
    for _ in range(12): O_[1:-1]=(O_[:-2]+2*O_[1:-1]+O_[2:])/4
    O_=nrm(O_-T_*(O_*T_).sum(1,keepdims=True)); S_=np.cross(T_,O_); tp=np.interp(g/t[-1],prof[0],prof[1]); ph=r.random()*6; w=7
    for k in range(3):
        a=2*np.pi*(g/per)+2*np.pi*k/3+ph; cen=K+S_*(np.sin(a)*rad*.55*tp)[:,None]+O_*(np.sin(2*a)*rad*.32*tp)[:,None]; an=np.linspace(0,2*np.pi,w,endpoint=False); q=S_[:,None]*np.cos(an)[None,:,None]*.66+O_[:,None]*np.sin(an)[None,:,None]*.56; X=cen[:,None]+q*rad*tp[:,None,None]; i=np.arange(m_*w).reshape(m_,w); j=np.roll(i,-1,1); f=np.r_[np.c_[i[:-1].ravel(),j[:-1].ravel(),j[1:].ravel()],np.c_[i[:-1].ravel(),j[1:].ravel(),i[1:].ravel()]]; h=np.linalg.norm(X-K[:,None],axis=2)/(rad*tp[:,None]); add(X.reshape(-1,3),f,nrm(q).reshape(-1,3),np.c_[h.ravel(),np.repeat((g/rad*.35+k/3)%1,w)],2,False)
# a light copy of the head and collar to lean on
import fast_simplification as fs; h=toH(BV); sel=(h[:,1]>-1.6); F2=F[sel[F].all(1)]; u=np.unique(F2); mp=np.full(len(BV),-1); mp[u]=np.arange(len(u)); v2,f2=fs.simplify(h[u].astype(np.float32),mp[F2],.95); sk=trimesh.Trimesh(v2,f2,process=False)
back=dict(A=[[(243,100),(240,180),(255,260),(262,330),(272,430),(272,520),(264,590),(250,650)],[(415,100),(408,180),(403,260),(398,330),(388,430),(383,520),(393,590),(410,650)]],
 B=[[(158,360),(180,440),(195,530),(196,600),(180,655)],[(508,360),(487,440),(470,530),(470,600),(486,655)]],
 C=[[(95,410),(118,470),(130,540),(133,600),(125,645)],[(575,410),(550,470),(532,540),(528,600),(538,645)]])
side=dict(B=[[(205,130),(270,118),(340,108),(420,100),(490,108),(560,132),(620,172),(668,228),(695,295)],[(660,122),(560,99),(480,100),(410,103),(340,118),(280,150),(230,195),(195,250),(176,310)]],
 C=[[(300,212),(380,236),(460,250),(530,275),(585,315),(615,370)],[(565,214),(490,235),(420,246),(350,265),(295,300),(262,350)]])
A_f=[[(250,100),(228,48)],[(384,98),(408,46)]]
for sd in(0,1):   # 0 = left in the front picture is his right side; the back picture's left is his left
    k='right' if sd==0 else 'left'; bi=1 if sd==0 else 0; sg=-1 if sd==0 else 1
    def hang(P):  # past the hair the braids fall and rest on the collar
        X,N=cast('back',P); 
        for i in range(1,len(X)):
            if np.isnan(X[i,0]) : X[i]=X[i-1]+[0,-.12,0]
        return X
    X0,_=cast('front',A_f[sd]); b=hang(back['A'][bi]); z=np.linspace(X0[-1,2]-.06,-.42,12); x=np.linspace(X0[-1,0],b[0,0],12); T=top(x,z); T=T[T[:,1]>b[0,1]+.05]; A=np.r_[X0[~np.isnan(X0[:,0])],T,b]; 
    for nme,P,rd in(('A',A,.050),('B',None,.053),('C',None,.045)):
        if P is None: 
            X,_=cast(k,side[nme][1-sd]); P=np.r_[X,hang(back[nme][bi])]
        K=path(P); lo=K[:,1]<-.45; K[lo,2]=np.minimum(K[lo,2],np.minimum.accumulate(K[:,2])[lo]*1.0); q,_,ti=trimesh.proximity.closest_point(sk,K); nn=sk.face_normals[ti]; d=((K-q)*nn).sum(1); K=K+nn*np.maximum(rd*(.10+.32*np.clip(np.linspace(0,1,len(K))/(.6 if nme=='A' else .35),0,1))-d,0)[:,None]
        for _ in range(3): K[1:-1]=(K[:-2]+2*K[1:-1]+K[2:])/4
        o_=K[:,2].argmin() if nme!='C' else len(K)//2; o_=min(o_,int(.8*len(K))); j_=o_+K[o_:,2].argmax(); c_=np.nonzero(K[j_:,2]<K[j_,2]-.13)[0]; K=path(K[:j_+c_[0]+1]) if len(c_) else K
        print(nme,sd,K[0].round(2),K[35].round(2),K[-1].round(2)); weave(K,rd,([0,.05,.18,.38,.75,.95,1],[.25,.42,.74,1,.96,.62,.3]))
def tube(P,rad,kind,closed=False,w=7,uv=(.5,.5),world=False,ell=None):
    P=np.array(P,float); rad=np.broadcast_to(rad,(len(P),)).astype(float); T=nrm(np.roll(P,-1,0)-np.roll(P,1,0)) if closed else nrm(np.gradient(P,axis=0)); up=np.array([0,1.,0]) if ell is None else ell; S_=nrm(np.cross(T,up)+1e-6); U_=np.cross(S_,T); a=np.linspace(0,2*np.pi,w,endpoint=False); q=S_[:,None]*np.cos(a)[None,:,None]+U_[:,None]*np.sin(a)[None,:,None]; X=P[:,None]+q*rad[:,None,None]; n=len(P); i=np.arange(n*w).reshape(n,w); ii=np.roll(i,-1,0) if closed else i[1:]; i0=i if closed else i[:-1]; f=np.r_[np.c_[i0.ravel(),np.roll(i0,-1,1).ravel(),np.roll(ii,-1,1).ravel()],np.c_[i0.ravel(),np.roll(ii,-1,1).ravel(),ii.ravel()]]; add(X.reshape(-1,3),f,q.reshape(-1,3),uv,kind,world)
def ball(c,rad,kind,world=True,n=8,uv=False,ax=np.array([1.,1,1])):
    b=trimesh.creation.uv_sphere(radius=1,count=[n,n+2]); V=np.asarray(b.vertices); add(c+V*rad*ax,np.asarray(b.faces),V,(np.c_[.5+V[:,0]*.45,.5+V[:,1]*.45] if uv else (.5,.5)),kind,world)
# ---- glasses: lens outlines read off the front picture (full-size pixels)
f_=SC['front']; Lr=[(168,578),(180,569),(200,564),(240,561),(300,556),(340,554),(375,555),(400,559),(420,567),(434,580),(441,598),(448,618),(446,635),(438,652),(428,668),(414,688),(400,704),(382,718),(340,730),(300,734),(250,732),(215,726),(192,716),(176,695),(167,665),(163,630),(163,600)]; Ll=[(538,566),(550,563),(582,561),(630,555),(700,551),(740,556),(770,561),(796,567),(812,585),(818,615),(817,650),(812,690),(800,716),(775,730),(730,731),(680,729),(630,723),(595,714),(572,704),(556,690),(545,668),(535,645),(531,620),(533,590)]
p=np.array(C['front']); A_=axes(p); eye=np.array([0,0,1/p[3]])@A_
def plane(P,zf):   # where a picture's spot lies at depth z(x)
    P=np.array(P,float)/f_; q=P.copy(); fl=FL['front'].astype(float)
    for _ in range(12): q=P-fl[q[:,1].astype(int).clip(0,959),q[:,0].astype(int).clip(0,959)]
    u=np.c_[(q[:,0]/960-.5-p[5])/p[4],(.5+p[6]-q[:,1]/960)/p[4],np.zeros(len(q))]@A_; d=u-eye; z=np.full(len(d),.75); 
    for _ in range(12): X=eye+d*((z-eye[2])/d[:,2])[:,None]; z=zf(X[:,0])
    return eye+d*((z-eye[2])/d[:,2])[:,None]
xg=np.linspace(-.5,.5,41); yy=[.04,.10,.16,.20]; zs=np.max([np.nan_to_num((lambda o:(lambda l,i,_:np.bincount(i,l[:,2],minlength=len(o)))(*ry.intersects_location(o,np.tile([0,0,-1.],(len(o),1)),multiple_hits=False)))(np.c_[xg,np.full(41,y),np.full(41,3.)])) for y in yy],0); print('face depth',dict(zip(xg[::5].round(2),zs[::5].round(2))))
out=np.abs(xg)>.13; need=lambda c0,c1:(zs-(c0-c1*xg**2))[out].max(); c1=.55; c0=max(zs[out]+c1*xg[out]**2)+.012; zf=lambda x:c0-c1*x**2; print('lens',round(c0,3))
smooth=lambda P,n:(lambda Q,t:np.c_[tuple(np.interp(np.linspace(0,t[-1],n,endpoint=False),t,Q[:,i]) for i in range(3))])(np.r_[P,P[:1]],np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[P,P[:1]],axis=0),axis=1))])
def round_(P,n=64):
    Q=smooth(P,n)
    for _ in range(3): Q=(np.roll(Q,1,0)+2*Q+np.roll(Q,-1,0))/4
    return Q
WR=.0070
for Lq in(Lr,Ll): tube(round_(plane(Lq,zf)),.0034,6,True,5)
br=plane([(424,596),(446,594),(490,587),(530,591),(552,597)],zf); br[1:-1,2]+=.01; q=zs[np.abs(xg)<.1].max(); br[:,2]=np.maximum(br[:,2],.0); brz=np.interp(br[:,0],xg,zs)+.015; br[:,2]=np.maximum(br[:,2],brz); tube(PC(np.arange(5),br)(np.linspace(0,4,17)),WR,3)
for a_ in((424,597),(552,598),(170,603),(810,603)): X=plane([a_],zf)[0]+[0,0,.008]; ball(X,.015,3,False,7,ax=np.array([1.5,.6,.5]))
for a_,b_ in(((437,605),(426,650)),((537,605),(549,650))): X=plane([a_,b_],zf); X[1]+=[0,0,-.05]; tube(np.linspace(X[0],X[1],6),.004,3); ball(X[1],.018,6,False,6,ax=np.array([.5,1.2,.7]))
for sg,a_ in((-1,(163,603)),(1,(818,603))):
    h0=plane([a_],zf)[0]; y1=.20; pts=[h0,h0+[sg*.045,.006,-.02]]
    for z in np.linspace(h0[2]-.10,-.02,12):
        y=np.interp(z,[-.02,h0[2]],[y1,h0[1]+.006]); l,ri,_=ry.intersects_location(np.array([[sg*2.,y,z]]),np.array([[-sg*1.,0,0]]),multiple_hits=False); pts.append([sg*max((abs(l[0,0]) if len(l) else 0)+.012,abs(h0[0])+.03 if z>.25 else 0),y,z])
    pts=np.array(pts); pts=PC(np.arange(len(pts)),pts)(np.linspace(0,len(pts)-1,40)); 
    for _ in range(3): pts[1:-1]=(pts[:-2]+2*pts[1:-1]+pts[2:])/4
    l_=len(pts); tube(pts[:26],.0070,3); tube(pts[25:],.0115,4)
# ---- studs
for k,uv in(('left',(458,552)),('right',(413,552))):
    X,N=cast(k,[uv]); X,N=X[0],nrm(N[0]*[1,0,1]+[0,0,.45]); e1=nrm(np.cross([0,1.,0],N)); e2=np.cross(N,e1); print('stud',X.round(2)); W_=lambda a,b,c:X+e1*a+e2*b+N*c
    for a,b,rr in [(0,0,.022)]+[(.030*np.cos(q),.030*np.sin(q),.0115) for q in np.arange(9)*2*np.pi/9]: g=trimesh.creation.icosphere(subdivisions=1); V=np.asarray(g.vertices); f=np.asarray(g.faces); V3=(X+N*.010+e1*a+e2*b+V*rr)[f].reshape(-1,3); n_=np.repeat(g.face_normals,3,0); add(V3,np.arange(len(V3)).reshape(-1,3),n_,np.tile([[.2,.2],[.8,.3],[.5,.9]],(len(f),1)),1,False)
# ---- wrists: how far the arm reaches around its axis
def ringr(c,ax,n=56,off=0.):
    ax=nrm(np.array(ax,float)); f0=np.array([0,0,1.]); f0=nrm(f0-ax*(f0@ax)); e=np.cross(ax,f0); a=np.linspace(0,2*np.pi,n,endpoint=False); d=np.cos(a)[:,None]*f0+np.sin(a)[:,None]*e; l,ri,_=rw.intersects_location(np.tile(c,(n,1)),d,multiple_hits=False); rr=np.full(n,np.nan); rr[ri]=np.linalg.norm(l-c,axis=1); rr[rr>1.6*np.nanmedian(rr)]=np.nan; i=np.arange(n); g=~np.isnan(rr); rr=np.interp(i,i[g],rr[g]); rr=np.fft.irfft(np.fft.rfft(rr)*(np.arange(n//2+1)<4),n); return ax,f0,e,a,d,rr+off
def band(c,ax,w,th,kind,off=.0,n=56,links=0):
    ax,f0,e,a,d,rr=ringr(c,ax,n,off); q=[(-w/2,0),(-w/2,th),(-w*.3,th*1.25),(w*.3,th*1.25),(w/2,th),(w/2,0)]; X=np.concatenate([c+d*(rr+t_)[:,None]+ax*h_ for h_,t_ in q]); N=np.concatenate([nrm(d*(1 if t_>0 else .2)+ax*np.sign(h_)*(.8 if abs(h_)>=w/2 else .1)) for h_,t_ in q]); i=np.arange(len(q)*n).reshape(len(q),n); f=np.r_[np.c_[i[:-1].ravel(),np.roll(i,-1,1)[:-1].ravel(),np.roll(i,-1,1)[1:].ravel()],np.c_[i[:-1].ravel(),np.roll(i,-1,1)[1:].ravel(),i[1:].ravel()]]; U=np.concatenate([np.c_[(np.arange(n)/n*3.99)%1,np.full(n,.1+.8*k/(len(q)-1))] for k in range(len(q))]); add(X,f,N,U,kind); return ax,f0,e,rr
def disc(c,n,rad,h,kind,face,up):
    n=nrm(n); e1=nrm(up-n*(up@n)); e2=np.cross(n,e1); a=np.linspace(0,2*np.pi,29); d=np.cos(a)[:,None]*e1+np.sin(a)[:,None]*e2
    pr=[(rad,0),(rad,h*.7),(rad*.93,h),(rad*.86,h),(rad*.85,h*.8)]; X=np.concatenate([c+d*r_+n*z_ for r_,z_ in pr]); N=np.concatenate([nrm(d*b_+n*c_) for b_,c_ in((1,0),(1,.3),(.4,1),(0,1),(-.5,1))]); i=np.arange(len(pr)*29).reshape(len(pr),29); f=np.r_[np.c_[i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel()],np.c_[i[:-1,:-1].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel()]]; add(X,f,N,(.5,.5),kind); X=np.r_[[c+n*h*.8],c+d*rad*.86+n*h*.8]; add(X,np.array([[0,k,k+1] for k in range(1,29)]),np.tile(n,(30,1)),np.r_[[[.5,.5]],np.c_[.5-.47*np.sin(a),.5-.47*np.cos(a)]],face)
# watch on the right wrist, face on the back of the wrist (outward)
c=np.array([-.318,-.013,-.081]); ax=np.array([.02,-1,.33]); a_=ringr(c,ax); c=c+(a_[4]*a_[5][:,None]).mean(0); ax,f0,e,rr=band(c,ax,.026,.004,0,.001); o=nrm(np.array([-1.,.0,.12])-ax*(np.array([-1.,0,.12])@ax)); l,_,_=rw.intersects_location([c],[o],multiple_hits=False); disc(c+o*(np.linalg.norm(l[0]-c)+.003),o,.0235,.009,3,7,-ax); print('watch',c.round(3),rr.round(3)[::8])
# beads and a silver band on the raised wrist
c=np.array([.278,.478,.195]); ax=np.array([-.10,.72,.62]); a_=ringr(c,ax); c=c+(a_[4]*a_[5][:,None]).mean(0); ax,f0,e,a,d,rr=ringr(c,ax,22,.004); print('beads',c.round(3),rr.round(3)[::4])
for i in range(22): ball(c+d[i]*rr[i]-ax*.004,.0088,8+[0,1,2,0,3,1,2,0,0,1,3][i%11],n=8)
band(c-ax*.021,ax,.013,.0035,0,.001)
# ---- the glass of juice through the fist: 12 juice, 13 ice, 14 glass. Their uv and light value steer the app: angle, how much the spot moves, distance from the middle
GX=np.array([.197,0,.264]); by=.600; RB=.066; BH=.158; LV=.60
prof=np.array([(0,.004),(.006,.017),(.016,.031),(.032,.047),(.054,.0595),(.078,.0655),(.098,.066),(.120,.0635),(.142,.0585),(.158,.0545)]); rp=PC(prof[:,0],prof[:,1])
def lathe(pr,kind,n=36,light=None,mv=None,outside=1):
    pr=np.array(pr,float); a=np.linspace(0,2*np.pi,n+1); d=np.c_[np.sin(a),np.zeros(n+1),np.cos(a)]; g_=nrm(np.gradient(pr,axis=0)); V=GX+pr[:,1][:,None,None]*d+pr[:,0][:,None,None]*np.array([0,1.,0]); N=(g_[:,0][:,None,None]*d-g_[:,1][:,None,None]*np.array([0,1.,0]))*outside; i=np.arange(len(pr)*(n+1)).reshape(len(pr),n+1); q,r_,t,u=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel(); mv=np.zeros(len(pr)) if mv is None else np.array(mv); add(V.reshape(-1,3),np.r_[np.c_[q,r_,t],np.c_[q,t,u]],N.reshape(-1,3),np.stack([np.repeat(np.linspace(0,1,n+1)[None],len(pr),0),np.repeat(mv[:,None],n+1,1)],2).reshape(-1,2),kind); LT.append((n0-len(pr)*(n+1),np.repeat(np.array(light if light is not None else np.ones(len(pr))),n+1)))
LT=[]; h=np.linspace(0,BH*LV,14); top_=BH*LV; lathe(np.c_[by+h,rp(h)-.0025],12,light=np.full(14,1.),mv=ss_(h/top_) if 0 else (h/top_)**2)
rr=np.linspace(rp(top_)-.0025,.0004,7); lathe(np.c_[np.full(7,by+top_)+np.linspace(0,1e-5,7),rr],12,light=rr/rr[0],mv=np.ones(7))
rg=np.random.default_rng(7)
for (x,z,y_,sz,an) in((.024,.012,.004,.0235,.4),(-.026,.018,-.001,.0225,1.2),(-.002,-.028,.003,.0240,2.2),(.012,.040,-.004,.0195,.9)):
    b=trimesh.creation.box(extents=[1,1,1]); b=b.subdivide().subdivide(); V=np.asarray(b.vertices)*2; V=V/np.maximum((np.abs(V)**7).sum(1,keepdims=True)**(1/7),1e-9)*.5; M=trimesh.transformations.euler_matrix(.35*rg.normal(),an,.35*rg.normal())[:3,:3]; tm=trimesh.Trimesh(V,b.faces,process=False); c=GX+[x,by+top_+y_,z]; th=np.arctan2(x,z)/(2*np.pi)%1; k0=n0; add(c+V*sz*1.25@M.T,np.asarray(b.faces),tm.vertex_normals@M.T,(th,1.),13); LT.append((k0,np.full(len(V),np.hypot(x,z)/rr[0])))
h=np.linspace(0,BH,20); lathe(np.c_[by+h,rp(h)],14,light=np.zeros(20)); a=np.linspace(-np.pi/2,1.5*np.pi,8); e_=rp(BH); lathe(np.c_[by+BH+.0016*np.sin(a),e_-.0008+.0016*np.cos(a)],14,light=np.ones(8))
lathe([(by+.002,.006),(by-.010,.0046),(by-.05,.0042),(by-.100,.0046),(by-.110,.008),(by-.115,.020),(by-.118,.040),(by-.1195,.0415),(by-.121,.040),(by-.121,.0004)],14,light=np.full(10,.55))
O=[np.concatenate(q) for q in O]; lt=np.full(len(O[0]),-1.)
for a_,q in LT: lt[a_:a_+len(q)]=q
print('glass inside the body',rw.contains_points(O[0][O[4]==14]).mean().round(3)); np.savez('chains.npz',light=lt,V=O[0],F=O[1],N=O[2],uv=O[3],kind=O[4]); KEEP=O; print('triangles',{int(k):int((O[4][O[1][:,0]]==k).sum()) for k in np.unique(O[4])})
np.savez('full.npz',V=BV,F=F); J['clean']=np.zeros(len(BV)); np.savez('join.npz',**J)
