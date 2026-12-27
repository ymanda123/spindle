# small modelled daisies and leaves over the blurred painted ones, with the rest of the band across the crown
c_=V[F].mean(1); Pw,Nw,Uw=dots(F[(c_[:,1]>.79)&(c_[:,1]<.885)&(c_[:,2]>-.12)&(c_[:,2]<.06)],300000); Pc=lab(samp(S3,Uw)); wh=(Pc[:,0]>50)&(np.hypot(Pc[:,1],Pc[:,2])<17)&(np.abs(Pw[:,0]-.003)>.052); print('white',wh.sum(),Pw[wh].min(0) if wh.any() else 0,Pw[wh].max(0) if wh.any() else 0)
def put(p,q): sheet[p:p+40,Z+12:Z+92]=q
put(1160,np.float32([238,232,222])); put(1220,np.float32([205,160,62])); put(1280,np.float32([104,120,72])); put(1340,np.float32([214,200,190])); vv_=lambda r:(r+20)/W
def add(vx,nx,f,r):
    global nb; Vs.append(vx); Ns.append(nx); Us.append(np.tile([(Z+50)/W,vv_(r)],(len(vx),1))); Ss.append(np.full(len(vx),-.6)); Fs.append(f+nb); nb+=len(vx)
nb=len(V2)+len(sv)
def flower(c,m,r,seed):
    g=np.random.default_rng(seed); u=nz(np.cross(m,[.2,1,.3])); v=np.cross(m,u); a0=g.uniform(0,6)
    for ring,(k,sc,up) in enumerate(((6,1,.12),(5,.66,.34))):
        for j in range(k):
            a=a0+ring*.5+j*2*np.pi/k+g.normal(0,.07); d=u*np.cos(a)+v*np.sin(a); e=-u*np.sin(a)+v*np.cos(a); vs=[];
            for t,w in((.1,.12),(.45,.34),(.78,.36),(1,.12)):
                for s_ in(-1,0,1): vs.append(c+d*r*sc*t+e*r*sc*w*s_+m*r*(up+.45*t*t*(.6+.5*ring)-.13*(s_==0))+m*.001)
            vs=np.array(vs); f=[]
            for q_ in range(3):
                for s_ in(0,1): o_=q_*3+s_; f+=[[o_,o_+1,o_+3],[o_+1,o_+4,o_+3]]
            nx=nz(m*1.0+d*.35+np.repeat(np.tile([-1,0,1],4)[:,None],3,1)*e*.4); add(vs,nx,np.array(f),1160 if (j+ring)%3 else 1340)
    k=10; an=np.linspace(0,2*np.pi,k,endpoint=False); rg=c+m*r*.42+(u*np.cos(an)[:,None]+v*np.sin(an)[:,None])*r*.24; vs=np.vstack([rg,c+m*r*.62]); add(vs,nz(np.vstack([nz(rg-c-m*r*.35),m])),np.array([[j,(j+1)%k,k] for j in range(k)]),1220)
def leaf(c,m,d,r):
    e=np.cross(m,d); vs=np.array([c,c+d*r*.5+e*r*.24+m*r*.2,c+d*r*.5-e*r*.24+m*r*.2,c+d*r+m*r*.1]); add(vs,np.tile(m,(4,1)),np.array([[0,1,2],[1,3,2]]),1280)
# the band: a plane through both groups of flowers
if wh.sum()>50:
    Wp=Pw[wh]; cx=np.median(P[P[:,1]>.8][:,0]); sidesets=[Wp[Wp[:,0]<cx],Wp[Wp[:,0]>=cx]]; ctr=[s_.mean(0) for s_ in sidesets if len(s_)>10]; print('groups',[len(s_) for s_ in sidesets],[c_.round(3) for c_ in ctr])
    pts=[]
    for s_ in sidesets:
        if len(s_)<10: continue
        order=R.permutation(len(s_))[:4000]
        for j in order:
            if all(np.linalg.norm(s_[j]-q_)>.0145 for q_ in pts): pts.append(s_[j])
    print('flowers',len(pts))
    for j,c in enumerate(pts):
        i=kd.query(c,k=60)[1]; m=nz(NN[i].mean(0)); r=.0095+.004*R.random(); flower(c+m*.0035,m,r,j)
        for _ in range(2): a_=R.uniform(0,6.28); u=nz(np.cross(m,[.2,1,.3])); leaf(c+m*.004,m,u*np.cos(a_)+np.cross(m,u)*np.sin(a_),r*1.55)
