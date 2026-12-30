"""The owner's jewellery on the finished figure: thin gold chain with praying hands and a 6, thick silver rope with the owl, blue and diamond watch.
put(V,F,N,uv,kd,art) returns the same with the pieces added (kinds 20 gold, 21 silver, 22 pave, 23 blue stones, 24 dial). Pendant fronts are cut from the pictures in jw/ (private), the relief is made here."""
import numpy as np,cv2,trimesh; from scipy.interpolate import PchipInterpolator as PC; from scipy import ndimage as nd; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
nrm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12); ss=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1))
Z=2048; Y0=Z-102
TILE=dict(owl=(1704,Y0+4,160,94),hands=(1872,Y0+4,106,94),band=(1986,Y0+5,58,92),rope=(1053,Y0+5,72,92),gold=(1140,Y0+5,60,92),dial=(1290,Y0+5,92,92),silver=(912,Y0+10,50,80))
def sparkle(h,w,cell,seed,lo=.45,hi=1.25):
    """little round stones, side by side, each with its own brightness"""
    r=np.random.default_rng(seed); y,x=np.mgrid[:h,:w].astype(float); j=np.floor(y/(cell*.87)).astype(int); i=np.floor((x+cell/2*(j%2))/cell).astype(int); cx=(x+cell/2*(j%2))%cell-cell/2; cy=y%(cell*.87)-cell*.435; q=r.random((j.max()+1,i.max()+1))[j,i]; d=np.hypot(cx,cy)/(cell/2); return lo+(hi-lo)*(.35+.65*q)*(1-ss(.55,1.05,d))+.35*(q>.72)*(1-ss(.1,.5,d))
def owl():
    a=cv2.imread('jw/owl.jpg')[...,::-1].astype(np.float32)/255; X0,X1,Y0_,Y1=243,557,220,734; L=a.mean(2); m=np.zeros(L.shape,np.uint8)
    m[333:]=(cv2.GaussianBlur(L,(0,0),1.5)[333:]>.10); m[760:]=0; m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); lb,n=nd.label(m); k=np.bincount(lb.ravel()); k[0]=0; m=(lb==k.argmax()); o=np.zeros_like(m); o[330:640]=nd.binary_fill_holes(m[330:640]); m|=o
    b=np.zeros(L.shape,np.uint8); cv2.fillPoly(b,[np.array([(321,226),(392,226),(386,280),(378,334),(371,350),(338,350),(334,334),(326,280)])],1); m=m|(b>0)
    yy,xx=np.mgrid[:L.shape[0],:L.shape[1]]; D=nd.distance_transform_edt(m); h=np.sqrt(np.clip(D/34,0,1))*24
    head=np.zeros_like(b); cv2.fillPoly(head,[np.array([(272,336),(305,352),(350,346),(395,352),(430,338),(432,430),(415,480),(380,502),(340,506),(300,492),(268,455),(262,400)])],1); wing=np.zeros_like(b); cv2.fillPoly(wing,[np.array([(425,462),(470,485),(510,550),(552,660),(545,694),(500,670),(440,620),(390,575),(386,530),(400,490)])],1)
    for q,u in((head,16),(wing,10)): d=nd.distance_transform_edt(q); h+=u*np.sqrt(np.clip(d/16,0,1))
    for cx,cy in((305,402),(391,402)): r=np.hypot(xx-cx,yy-cy); h+=-9*(1-ss(17,27,r))+13*np.sqrt(np.clip(1-(r/17)**2,0,1))
    h+=10*ss(0,14,nd.distance_transform_edt(b>0)); h=cv2.GaussianBlur(h.astype(np.float32),(0,0),2.0)*m
    c=a*1.16+.07; c=np.where(m[...,None],c,.32); return c[Y0_:Y1,X0:X1].clip(0,1),m[Y0_:Y1,X0:X1],h[Y0_:Y1,X0:X1]/(Y1-Y0_)
def hands():
    a=cv2.imread('jw/hands.jpg')[45:215,95:205,::-1].astype(np.float32)/255; S=4.4; a=cv2.resize(a,(484,748),interpolation=cv2.INTER_CUBIC); P=np.array([(260,338),(290,370),(305,440),(318,455),(330,432),(335,470),(325,560),(312,588),(345,600),(392,632),(370,655),(300,685),(215,690),(205,680),(230,655),(225,640),(150,605),(130,585),(165,585),(172,500),(185,445),(205,430),(222,390),(245,355)]); m=np.zeros(a.shape[:2],np.uint8); cv2.fillPoly(m,[P],1); m=cv2.GaussianBlur(m.astype(np.float32),(0,0),4)>.5
    D=nd.distance_transform_edt(m); h=np.sqrt(np.clip(D/45,0,1))*46; f=np.zeros(a.shape[:2],np.uint8); cv2.fillPoly(f,[np.array([(222,655),(232,610),(290,592),(345,598),(396,632),(300,694),(210,694)])],1); h+=20*ss(0,16,nd.distance_transform_edt(f)); f[:]=0; cv2.fillPoly(f,[np.array([(262,330),(330,430),(340,560),(312,592),(232,612),(226,440)])],1); h+=16*ss(0,18,nd.distance_transform_edt(f))
    for q in([(236,372),(224,450),(224,520),(232,600)],[(262,350),(262,430),(258,500)],[(280,372),(286,440),(284,500)]): g=np.zeros(a.shape[:2],np.uint8); cv2.polylines(g,[np.array(q)],False,1,1); h-=11*np.exp(-(nd.distance_transform_edt(g==0)/6)**2)
    h=cv2.GaussianBlur(h.astype(np.float32),(0,0),3)*m; lu=cv2.GaussianBlur(a,(0,0),5); lu=lu/max(np.percentile(lu[m].mean(1),90),.01); k=sparkle(748,484,15,4,.55,1.2)[...,None]; gold=np.array([1.,.76,.34]); c=(.25+.80*lu.mean(2,keepdims=True))*k*np.array([1.06,.97,.78]); seam=np.zeros(a.shape[:2],np.uint8); cv2.polylines(seam,[np.array([(226,400),(220,470),(222,540),(232,610),(226,655)])],False,1,7); [cv2.polylines(seam,[np.array(q)],False,1,3) for q in ([(262,350),(262,430),(258,500)],[(282,372),(288,440),(286,510)],[(300,470),(306,540),(300,588)],[(232,614),(290,594),(340,600)])]; s=cv2.GaussianBlur(seam.astype(np.float32),(0,0),2.2)[...,None]*1.8; c=c*(1-s.clip(0,1))+gold*.85*s.clip(0,1); e=(D<7)[...,None]&m[...,None]; c=np.where(e,gold*.9,c); c=np.where(m[...,None],c,gold*.5)
    return c[326:700,120:406].clip(0,1),m[326:700,120:406],h[326:700,120:406]/374
def dial(n=92,S=8):
    w=n*S; y,x=np.mgrid[:w,:w]; x=(x+.5)/w*2-1; y=1-(y+.5)/w*2; r=np.hypot(x,y); a=np.arctan2(x,y); c=np.ones((w,w,3))*np.array([.80,.80,.78])*sparkle(w,w,17,8,.62,1.12)[...,None]; blue=np.array([.10,.20,.72]); b=(r>.80); t=(a/(2*np.pi)*44)%1; q=(ss(0,.10,t)*(1-ss(.90,1,t))*ss(.81,.845,r)*(1-ss(.955,.985,r)))[...,None]; sh=(.75+.75*np.random.default_rng(2).random(44)[(a/(2*np.pi)*44).astype(int)%44]*(t<.5)+.35*(r>.90))[...,None]; c=np.where(b[...,None],np.array([.62,.68,.85])*(1-q)+blue*sh*q,c); c[(r>.775)&(r<=.80)]=(.45,.47,.52)
    for cx,cy in((-.36,0),(.36,0),(0,-.38)): d=np.hypot(x-cx,y-cy); c[(d<.235)]=c[d<.235]*.35+.55; c[(d>.215)&(d<.245)]=(.30,.31,.36); c[d<.025]=(.1,.1,.12)
    for h in range(12):
        t=h*np.pi/6; u=x*np.sin(t)+y*np.cos(t); v=x*np.cos(t)-y*np.sin(t); c[(u>.60)&(u<.74)&(np.abs(v)<.042)]=blue*1.0
    for t,l,wd in((np.radians(63),.62,.030),(np.radians(-65),.40,.036),(0,.70,.012)): u=x*np.sin(t)+y*np.cos(t); v=x*np.cos(t)-y*np.sin(t); c[(u>-.1)&(u<l)&(np.abs(v)<wd)]=(.07,.07,.10)
    return cv2.resize(c.clip(0,1).astype(np.float32),(n,n),interpolation=cv2.INTER_AREA)
def band(w=58,h=92,S=6):
    """u along the arm band (two links), v across: pale stones outside, blue ones in the middle"""
    W,H=w*S,h*S; c=np.zeros((H,W,3),np.float32); c[:]=(.50,.53,.62); r=np.random.default_rng(5)
    for k,(y0,y1) in enumerate(((.03,.25),(.30,.70),(.75,.97))):
        n=4
        for i in range(n):
            x0,x1=(i+.07)/n,(i+.93)/n; col=np.array(((.13,.24,.78),(.40,.55,.95))[i%2]) if k==1 else np.array(((.80,.86,.98),(.20,.32,.85))[i%2]); g=np.linspace(1.25,.75,max(1,int((x1-x0)*W)))[None,:,None]; q=c[int(y0*H):int(y1*H),int(x0*W):int(x0*W)+g.shape[1]]; q[:]=col*g; q[:int(.2*len(q))]*=1.25
    return cv2.resize(c.clip(0,1),(w,h),interpolation=cv2.INTER_AREA)
def paint(art):
    def lay(k,im): x,y,w,h=TILE[k]; m=3; q=cv2.resize(np.asarray(im,np.float32),(w,h),interpolation=cv2.INTER_AREA); art[y-m:y+h+m,x-m:x+w+m]=np.pad(q,((m,m),(m,m),(0,0)),'edge')
    o,h=owl(),hands(); lay('owl',np.rot90(o[0])); lay('hands',np.rot90(h[0])); lay('dial',dial()); lay('band',band())
    y,x=np.mgrid[:368,:288]/4.; k=.5+.5*np.sin((x+y*.9)*1.35); k2=.5+.5*np.sin((x-y*.9)*1.35); q=(.42+.58*np.maximum(k,k2)**1.5)[...,None]*np.array([.90,.93,.98]); lay('rope',q); lay('gold',np.ones((92,60,3))*np.array([1.,.78,.36])*sparkle(92,60,30,3,.9,1.0)[...,None]); return o,h
def put(V,F,N,uv,kd,art):
    art=art.astype(np.float32).copy(); old=(V[:,0]<-.11)&np.isin(kd,(0,3,7)); bd=np.nonzero((V[:,0]<-.11)&(kd==0))[0]; WV,WN=V[bd],N[bd]; dc=V[old&(kd==7)]; O,HD=paint(art); ry=RI(trimesh.Trimesh(V,F[kd[F[:,0]]<0],process=False)); keep=~old[F].any(1); F=F[keep]; out=[[],[],[],[],[]]; n0=len(V)
    # the shape's own painted watch under the band becomes skin
    bdy=kd[F[:,0]]<0; c3=V[F].mean(1); cw=WV.mean(0); aw=nrm(WV.reshape(6,56,3)[5].mean(0)-WV.reshape(6,56,3)[0].mean(0)); q=c3-cw; al=np.abs(q@aw); near=bdy&(al<.030)&(np.linalg.norm(q-(q@aw)[:,None]*aw,axis=1)<.030); tr=np.round(uv[F[near]]*Z).astype(np.int32); m1=np.zeros((Z,Z),np.uint8); [cv2.fillConvexPoly(m1,t_,1) for t_ in tr]; px=art[m1>0]; g=(px[:,0]/np.maximum(px[:,2],.01)>1.3)&(px.mean(1)>.25)&(px.mean(1)<.62); sk=np.median(px[g],0); tn=np.nonzero(near)[0]; cc=np.array([art[np.clip(t_.mean(0)[1].astype(int),0,Z-1),np.clip(t_.mean(0)[0].astype(int),0,Z-1)] for t_ in tr]); ra=cc[:,0]/np.maximum(cc[:,2],.01); b_=(al[tn]<.0165)&((ra<1.22)|(cc.mean(1)<.18)); gd=(ra>1.3)&(cc.mean(1)>.36)
    from scipy.spatial import cKDTree; d_,j_=cKDTree(c3[tn[gd]]).query(c3[tn[b_]],k=60); w_=np.exp(-(d_/.008)**2)+1e-6; w_/=w_.sum(1,keepdims=True); fc=(cc[gd][j_]*w_[...,None]).sum(1); lay_=art.copy(); m2=np.zeros((Z,Z),np.uint8)
    for t_,q_ in zip(tr[b_],fc): cv2.fillConvexPoly(lay_,t_,q_.tolist()); cv2.fillConvexPoly(m2,t_,1)
    bw=cv2.GaussianBlur(cv2.dilate(m2,np.ones((5,5),np.uint8)).astype(np.float32),(0,0),1.2)[...,None]*(cv2.dilate(m1,np.ones((3,3),np.uint8))>0)[...,None]; lay_=np.where(m2[...,None]>0,lay_,cv2.dilate(lay_*(m2>0)[...,None],np.ones((7,7),np.uint8))); art[:]=art*(1-bw)+lay_*bw; print('wrist',int(b_.sum()),fc.mean(0).round(2))
    def add(v,f,n,t,u,k,flat=False):
        nonlocal n0
        v,f,n=np.asarray(v,float),np.asarray(f),np.asarray(n,float); fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); b=(fn*n[f].sum(1)).sum(1)<0; f=f.copy(); f[b]=f[b][:,::-1]; u=np.broadcast_to(np.asarray(u,float),(len(v),2)).clip(0,1)
        if flat: fn[b]*=-1; v=v[f].reshape(-1,3); u=u[f].reshape(-1,2); n=np.repeat(nrm(fn),3,0); f=np.arange(len(v)).reshape(-1,3)
        x,y,w,h=TILE[t]
        for q,z in zip(out,(v,f+n0,nrm(n),np.c_[(x+u[:,0]*w)/Z,(y+u[:,1]*h)/Z],np.full(len(v),k))): q.append(z)
        n0+=len(v)
    def front(x,y):
        o=np.c_[x,y,np.full(len(x),.09)]; l,r,_=ry.intersects_location(o,np.tile([0,0,-1.],(len(o),1)),multiple_hits=False); z=np.full(len(x),np.nan); z[r]=l[:,2]; i=np.arange(len(x)); g=~np.isnan(z); return np.interp(i,i[g],z[g])
    def path(pts,rad,n=240):
        p=np.array(pts,float); t=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; q=PC(t,p)(np.linspace(0,t[-1],n))
        for _ in range(12): q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
        z=np.max([front(q[:,0]+a,q[:,1]+b) for a,b in((0,0),(rad,0),(-rad,0),(0,rad),(0,-rad))],0)
        for _ in range(4): z=np.maximum(nd.gaussian_filter1d(z,5,mode='nearest'),z-.0008)
        z=nd.gaussian_filter1d(z,2,mode='nearest'); K=np.c_[q,z+rad*.95]; e=np.minimum(np.arange(n),np.arange(n)[::-1])/14.; K[:,2]-=np.clip(1-e,0,1)**2*.016; t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K,axis=0),axis=1))]; return lambda s:PC(t,K)(s),t[-1]
    def frame(K):
        T=nrm(np.gradient(K,axis=0)); U=np.tile([0,0,1.],(len(K),1)); U=nrm(U-T*(U*T).sum(1,keepdims=True)); return T,U,np.cross(T,U)
    CX=-.0155; w_=6
    # thick rope: two fat strands around each other, so it swells and narrows like the picture's
    R=.0040; f,L=path([(-.0475,.692),(-.053,.668),(-.050,.625),(-.040,.575),(-.027,.543),(CX,.531),(-.004,.543),(.009,.575),(.018,.625),(.0225,.668),(.0195,.700)],R); per=.0215; m=int(L/per*22); s=np.linspace(0,L,m); K=f(s); T,U,S=frame(K)
    for k in range(2):
        a=2*np.pi*s/per+np.pi*k; c=K+(np.cos(a)[:,None]*U+np.sin(a)[:,None]*S)*R*.50; T2=nrm(np.gradient(c,axis=0)); U2=nrm(np.cos(a)[:,None]*U+np.sin(a)[:,None]*S); U2=nrm(U2-T2*(U2*T2).sum(1,keepdims=True)); S2=np.cross(T2,U2); an=np.arange(w_)*2*np.pi/w_; d=U2[:,None]*np.cos(an)[None,:,None]+S2[:,None]*np.sin(an)[None,:,None]; X=(c[:,None]+d*R*.58).reshape(-1,3)
        for i in range(m-1):
            q=(i%12); idx=np.r_[i*w_+np.arange(w_),(i+1)*w_+np.arange(w_)]; pass
        # four rings share a stretch of the picture tile
        vs,fs,us,ns=[],[],[],[]; b=0
        for i in range(0,m-1,11):
            e=min(i+11,m-1); r_=np.arange(i,e+1); g=X.reshape(m,w_,3)[r_]; g=np.concatenate([g,g[:,:1]],1); dn=d[r_]; dn=np.concatenate([dn,dn[:,:1]],1); a_,b_=len(r_),w_+1; ii=np.arange(a_*b_).reshape(a_,b_); q0,q1,q2,q3=ii[:-1,:-1].ravel(),ii[:-1,1:].ravel(),ii[1:,1:].ravel(),ii[1:,:-1].ravel(); vs.append(g.reshape(-1,3)); ns.append(dn.reshape(-1,3)); fs.append(np.r_[np.c_[q0,q1,q2],np.c_[q0,q2,q3]]+b); us.append(np.stack(np.meshgrid(np.linspace(0,1,b_),(r_-i)/11.),2).reshape(-1,2)); b+=a_*b_
        add(np.concatenate(vs),np.concatenate(fs),np.concatenate(ns),'rope',np.concatenate(us),21)
    low=f(L*np.linspace(.3,.7,400)); low=low[low[:,1].argmin()]
    # thin gold cable chain: small oval links, every second one turned
    r1=.0013; g,Lg=path([(-.0445,.697),(-.047,.680),(-.041,.650),(-.029,.618),(CX-.004,.598),(CX,.5945),(CX+.004,.598),(-.002,.618),(.010,.650),(.0165,.680),(.0165,.706)],r1); st=.0034; m=int(Lg/st); s=(np.arange(m)+.5)*Lg/m; K=g(s); T,U,S=frame(K); a=np.arange(10)*2*np.pi/10; b=np.arange(4)*2*np.pi/4; ca,sa=np.cos(a),np.sin(a)
    tv=[];tn=[]
    for i in range(m):
        q=S[i]*.9+U[i]*.45 if i%2 else -S[i]*.45+U[i]*.9; q=nrm(q); n_=np.cross(T[i],q); c=K[i]+ca[:,None]*T[i]*.0024+sa[:,None]*q*.00135; o=nrm(ca[:,None]*T[i]*.6+sa[:,None]*q); d=o[:,None]*np.cos(b)[None,:,None]+n_*np.sin(b)[None,:,None]; tv.append((c[:,None]+d*.00058).reshape(-1,3)); tn.append(d.reshape(-1,3))
    i=np.arange(40).reshape(10,4); j=np.roll(i,-1,0); f1=np.r_[np.c_[i.ravel(),np.roll(i,-1,1).ravel(),np.roll(j,-1,1).ravel()],np.c_[i.ravel(),np.roll(j,-1,1).ravel(),j.ravel()]]; add(np.concatenate(tv),np.concatenate([f1+40*k for k in range(m)]),np.concatenate(tn),'gold',(.5,.5),20); lowg=g(Lg*np.linspace(.3,.7,400)); lowg=lowg[lowg[:,1].argmin()]
    def plate(im,m,h,c,H,t,k,nx,edge):
        """a raised pendant: the picture on a relief, closed at the back. c = where its top middle hangs, H = height"""
        hh,ww=m.shape; ny=int(nx*hh/ww); gx,gy=(np.arange(nx+1)/nx*(ww-1)),(np.arange(ny+1)/ny*(hh-1)); mx,my=np.meshgrid(gx,gy); sm=lambda a_:nd.map_coordinates(a_,[my,mx],order=1); M=sm(cv2.GaussianBlur(m.astype(np.float32),(0,0),1.)); hg=sm(h); sc=H/hh
        # grid points just outside the outline move onto it
        sd=nd.distance_transform_edt(m)-nd.distance_transform_edt(~m); gyy,gxx=np.gradient(nd.gaussian_filter(sd,1.5)); D=sm(sd); near=np.abs(D)<ww/nx*.75; mx=np.where(near,mx-sm(gxx)*D,mx); my=np.where(near,my-sm(gyy)*D,my); hg=np.where(near,0,sm(h)); ins=(D>0)|near
        X=c[0]+(mx-c[3])*sc; Yv=c[1]-my*sc; zb=c[2]; Zf=zb+edge+hg*H; i=np.arange((nx+1)*(ny+1)).reshape(ny+1,nx+1); q=ins[:-1,:-1]&ins[1:,1:]&ins[:-1,1:]&ins[1:,:-1]&(sm(sd)[:-1,:-1]+sm(sd)[1:,1:]+sm(sd)[:-1,1:]+sm(sd)[1:,:-1]>0); a0,a1,a2,a3=i[:-1,:-1][q],i[:-1,1:][q],i[1:,1:][q],i[1:,:-1][q]; f_=np.r_[np.c_[a0,a1,a2],np.c_[a0,a2,a3]]; P=np.stack([X,Yv,Zf],2).reshape(-1,3); fn=np.cross(P[f_[:,1]]-P[f_[:,0]],P[f_[:,2]]-P[f_[:,0]]); fn*=np.sign(fn[:,2:]+1e-12); n_=np.zeros_like(P); [np.add.at(n_,f_[:,e],fn) for e in range(3)]; n_=nrm(n_+[0,0,1e-9]); u_=np.c_[my.ravel()/(hh-1),1-mx.ravel()/(ww-1)]; us=np.unique(f_); mp=np.full(len(P),-1); mp[us]=np.arange(len(us)); add(P[us],mp[f_],n_[us],t,u_[us],k)
        e=np.sort(np.r_[f_[:,:2],f_[:,1:],f_[:,[0,2]]],1); ue,ct=np.unique(e,axis=0,return_counts=True); e=ue[ct==1]; A,B=P[e[:,0]],P[e[:,1]]; A2,B2=A.copy(),B.copy(); A2[:,2]=B2[:,2]=zb; v4=np.stack([A,B,B2,A2],1).reshape(-1,3); me=P[us].mean(0); nn=np.c_[-(B-A)[:,1],(B-A)[:,0],np.zeros(len(A))]; cen=(A+B)/2; ga=np.c_[-nd.map_coordinates(gxx,[e_c(my)[e].mean(1),e_c(mx)[e].mean(1)],order=1),nd.map_coordinates(gyy,[e_c(my)[e].mean(1),e_c(mx)[e].mean(1)],order=1),np.zeros(len(A))]; nn*=np.sign((nn*ga).sum(1,keepdims=True)+1e-12); q=np.arange(len(v4)).reshape(-1,4); add(v4,np.r_[q[:,:3],q[:,[0,2,3]]],np.repeat(nrm(nn),4,0),'silver' if k!=20 else 'gold',(.5,.5),21 if k!=20 else 20)
    e_c=lambda a_:a_.reshape(-1)
    def rest(x0,x1,y0,y1): q=np.stack(np.meshgrid(np.linspace(x0,x1,9),np.linspace(y0,y1,12)),2).reshape(-1,2); return np.percentile(front(q[:,0],q[:,1]),92)
    Ho=.079; c=(low[0],low[1]+.0062,max(rest(low[0]-.022,low[0]+.028,low[1]-Ho,low[1]),low[2]-.0035)+.0006,113.); plate(*O,c,Ho,'owl',22,64,.0022); print('owl top',np.round(c[:3],3))
    Hh=.040; c=(lowg[0],lowg[1]+.0016,max(rest(lowg[0]-.014,lowg[0]+.014,lowg[1]-Hh,lowg[1]),lowg[2]-.0012)+.0005,140.); plate(*HD,c,Hh,'hands',25,46,.0016)
    # the 6 at the fingertips
    sc=Hh/374; q=np.array([(207,352),(188,350),(168,364),(156,388),(153,410),(163,428),(182,434),(200,424),(206,406),(198,390),(180,388),(165,398)],float)-[120,326]; q=PC(np.arange(12),q)(np.linspace(0,11,44)); K=np.c_[c[0]+(q[:,0]-c[3])*sc,c[1]-q[:,1]*sc,np.full(44,c[2]+.0016)]; T,U,S=frame(K); an=np.arange(6)*np.pi/3; d=U[:,None]*np.cos(an)[None,:,None]+S[:,None]*np.sin(an)[None,:,None]; i=np.arange(264).reshape(44,6); j=np.roll(i,-1,1); add((K[:,None]+d*.00095).reshape(-1,3),np.r_[np.c_[i[:-1].ravel(),j[:-1].ravel(),j[1:].ravel()],np.c_[i[:-1].ravel(),j[1:].ravel(),i[1:].ravel()]],d.reshape(-1,3),'gold',(.5,.5),20)
    a=np.linspace(0,2*np.pi,12,endpoint=False); b=np.arange(5)*2*np.pi/5; o=np.c_[np.zeros(12),np.cos(a),np.sin(a)]; d=o[:,None]*np.cos(b)[None,:,None]+np.array([1.,0,0])*np.sin(b)[None,:,None]; i=np.arange(60).reshape(12,5); j=np.roll(i,-1,0); add((lowg+[0,-.0004,0]+(o[:,None]*.0021+d*.0007)).reshape(-1,3),np.r_[np.c_[i.ravel(),np.roll(i,-1,1).ravel(),np.roll(j,-1,1).ravel()],np.c_[i.ravel(),np.roll(j,-1,1).ravel(),j.ravel()]],d.reshape(-1,3),'gold',(.5,.5),20)
    # watch: the old band's own rings, a touch thicker, and a larger face with a blue stone rim
    r_=WV.reshape(6,56,3); cen=r_.mean((0,1)); rn=WN.reshape(6,56,3); r_=r_+nrm(r_-r_.mean(1,keepdims=True))*.0009; vs,fs,us,ns=[],[],[],[]; b=0
    for k in range(56):
        g=r_[:,[k,(k+1)%56]]; vs.append(g.reshape(-1,3)); ns.append(rn[:,[k,(k+1)%56]].reshape(-1,3)); vv=np.array([0,.06,.2,.8,.94,1.]); us.append(np.stack([np.tile([(k%4)/4,(k%4+1)/4],(6,1)),np.repeat(vv[:,None],2,1)],2).reshape(-1,2)); i=np.arange(12).reshape(6,2)+b; fs.append(np.r_[np.c_[i[:-1,0],i[:-1,1],i[1:,1]],np.c_[i[:-1,0],i[1:,1],i[1:,0]]]); b+=12
    add(np.concatenate(vs),np.concatenate(fs),np.concatenate(ns),'band',np.concatenate(us),23)
    c=dc.mean(0); n_=nrm(np.linalg.svd(dc-c)[2][2]); n_*=np.sign(n_@(c-cen)); ax=nrm(r_[5].mean(0)-r_[0].mean(0)); up=nrm(ax-n_*(ax@n_)); up*=np.sign(-up[1])*-1; e2=np.cross(up,n_); c=c-n_*.0034; rd=.0122; a=np.linspace(0,2*np.pi,41); d=np.sin(a)[:,None]*e2+np.cos(a)[:,None]*up; uvp=lambda q:np.c_[.5+.5*q*np.sin(a),.5-.5*q*np.cos(a)]
    pr=[(1.03,0,.99),(1.03,.0036,.99),(.985,.0046,.985),(.83,.0056,.82),(.80,.0050,.785),(0,.0050,0)]; X=np.concatenate([c+d*rd*q+n_*z for q,z,_ in pr]); i=np.arange(len(pr)*41).reshape(len(pr),41); f_=np.r_[np.c_[i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel()],np.c_[i[:-1,:-1].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel()]]; nn=np.concatenate([nrm(d*p+n_*q) for p,q in((1,0),(1,.2),(.7,.7),(.1,1),(0,1),(0,1))]); u_=np.concatenate([uvp(q) for *_,q in pr]); s1=f_[:0]
    add(X[:82],np.r_[np.c_[i[0,:-1],i[0,1:],i[1,1:]],np.c_[i[0,:-1],i[1,1:],i[1,:-1]]],nn[:82],'silver',(.5,.5),21); w=f_[(f_>=41).all(1)]; add(X,w,nn,'dial',u_,24)
    for q in(-1,0,1): v0=c+n_*.0018+e2*(rd*1.07)+up*q*.0046; b=trimesh.creation.uv_sphere(radius=1,count=[6,8]); p=np.asarray(b.vertices); add(v0+(p[:,:1]*e2*1.3+p[:,1:2]*up+p[:,2:]*n_)*.0012,b.faces,p[:,:1]*e2+p[:,1:2]*up+p[:,2:]*n_,'silver',(.5,.5),21)
    nV=np.r_[V,np.concatenate(out[0])]; print('jewellery triangles',sum(map(len,out[1]))); return nV,np.r_[F,np.concatenate(out[1])],np.r_[N,np.concatenate(out[2])],np.r_[uv,np.concatenate(out[3])],np.r_[kd,np.concatenate(out[4]).astype(kd.dtype)],art.clip(0,1)
