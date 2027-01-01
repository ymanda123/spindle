"""Foam rollers wrapped in black hair, each with its elastic. Ends are read off the pictures and found on the rough shape."""
import sys,json,numpy as np,trimesh; sys.path.insert(0,'/tmp/rk/head'); from fit import proj,axes; from scipy.spatial import cKDTree
def where():
    m=trimesh.load('/tmp/rk/out/hd_2w.ply',process=False); C=json.load(open('/tmp/rk/head/cams.json')); FL=np.load('/tmp/rk/head/flow.npz'); q,i=trimesh.sample.sample_surface(m,900000,seed=0); N=np.asarray(m.face_normals)[i]
    def at(k,pts):
        p=np.array(C[k]); u=proj(p,q); n=(N@axes(p).T)[:,2]; x=(u[:,0]*960); y=u[:,1]*960; zb=np.full((960,960),-9.); xi,yi=x.astype(int).clip(0,959),y.astype(int).clip(0,959); np.maximum.at(zb,(yi,xi),u[:,2]); import cv2; zb=cv2.dilate(zb,np.ones((5,5))); ok=(u[:,2]>zb[yi,xi]-.04)&(n>0); f=FL[k].astype(float)[yi,xi]; t=cKDTree(np.c_[x+f[:,0],y+f[:,1]][ok]); d,j=t.query(np.array(pts,float),k=40); return np.median(q[ok][j],1)
    return at
SIDE=[('front',(455,178),(548,262)),('left',(283,208),(385,168)),('left',(285,295),(425,257)),('left',(320,370),(465,370)),('left',(408,108),(540,130)),('left',(428,172),(558,192)),('left',(500,265),(615,290)),('left',(523,370),(635,395)),('left',(507,470),(615,505)),('left',(500,550),(578,570))]
MID=[('front',(265,165),(397,158)),('front',(285,100),(425,100)),('back',(300,90),(430,90)),('back',(275,155),(430,155)),('back',(268,255),(430,255)),('back',(270,340),(430,340)),('back',(285,425),(420,425)),('back',(285,500),(420,500))]
CE=np.array([0,.25,-.10]); RF=.082
def layout():
    at=where(); L=[]
    for k,a,b in SIDE:
        P=at(k,[a,b]); L.append(P); L.append(P*[-1,1,1])
    Md=[]
    for k,a,b in MID:
        P=at(k,[a,b]); c=P.mean(0); w=.165; Md.append(np.array([[-w,c[1],c[2]],[w,c[1],c[2]]]))
    Md.insert(2,(Md[1]+Md[2])/2+[0,.0,0]); return [(P,0) for P in L]+[(P,1) for P in Md]
def roller(a,b,out,seed):
    """a,b: middles of the two foam ends. out: away from the head. -> list of (kind, V, F, N, uv)"""
    g=np.random.default_rng(seed); ax=b-a; ln=np.linalg.norm(ax); ax/=ln; out=out-ax*(out@ax); out/=np.linalg.norm(out); sd=np.cross(ax,out); O=[]
    def lathe(pr,n,k,uvf,sq=0.):
        pr=np.array(pr,float); th=np.linspace(0,2*np.pi,n+1); c,s=np.cos(th),np.sin(th); rr=1+sq*np.cos(2*th+g.random()*6); V=(pr[:,0,None,None]*ax+ (pr[:,1,None]*rr*c)[...,None]*out+(pr[:,1,None]*rr*s)[...,None]*sd); d=np.gradient(pr,axis=0); nn=np.c_[-d[:,1],d[:,0]]; nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9; N=nn[:,0,None,None]*ax+(nn[:,1,None]*c)[...,None]*out+(nn[:,1,None]*s)[...,None]*sd
        i=np.arange(len(pr)*(n+1)).reshape(len(pr),n+1); A,B,C,D=i[:-1,:-1],i[:-1,1:],i[1:,:-1],i[1:,1:]; F=np.r_[np.c_[A.ravel(),B.ravel(),C.ravel()],np.c_[B.ravel(),D.ravel(),C.ravel()]]; V=V.reshape(-1,3)+a; N=N.reshape(-1,3); t=V[F]; 
        if (np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])*N[F[:,0]]).sum()<0: F=F[:,::-1]
        u,v=np.meshgrid(th/(2*np.pi),(pr[:,0]-pr[0,0])/(pr[-1,0]-pr[0,0]+1e-9)); O.append((k,V,F,N,np.c_[u.ravel(),v.ravel()]))
    hl=.042+g.random()*.004; R=RF*(1+.05*(g.random()-.5))
    for e,s in((0,-1),(ln,1)): lathe([(e-s*hl*1.02,R*.80),(e-s*hl*.85,R*.97),(e-s*hl*.3,R*1.03),(e+s*hl*.35,R),(e+s*hl*.78,R*.90),(e+s*hl*1.0,R*.66),(e+s*hl*1.05,R*.30),(e+s*hl*1.055,0)],16,1,None,.03)
    z=np.linspace(hl*.55,ln-hl*.55,7); lathe([(q,R*(.93+.05*np.sin(np.pi*i/6))) for i,q in enumerate(z)],16,0,None,.015)
    # elastic: from foam end to foam end over the outside
    t=np.linspace(0,1,13); x=-hl*1.02+t*(ln+2*hl*1.02); y=np.interp(t,[0,.04,.10,.2,.5,.8,.90,.96,1],[.10,.82,1.05,1.07,1.04,1.07,1.05,.82,.10])*R+.006; of=(g.random()-.5)*.05*np.sin(np.pi*t); P=a+x[:,None]*ax+y[:,None]*out+of[:,None]*sd; T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); w=5; an=np.arange(w)*2*np.pi/w; n2=np.cross(T,sd); N=(np.cos(an)[None,:,None]*n2[:,None]+np.sin(an)[None,:,None]*sd); V=P[:,None]+.0052*N; i=np.arange(13*w).reshape(13,w); j=np.roll(i,-1,1); F=np.r_[np.c_[i[:-1].ravel(),j[:-1].ravel(),i[1:].ravel()],np.c_[j[:-1].ravel(),j[1:].ravel(),i[1:].ravel()]]; N=N.reshape(-1,3); V=V.reshape(-1,3); q=V[F]
    if (np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])*N[F[:,0]]).sum()<0: F=F[:,::-1]
    O.append((2,V,F,N,np.full((len(V),2),.5))); return O
def build():
    O=[]
    for i,(P,mid) in enumerate(layout()):
        c=P.mean(0); out=c-CE; out=out/np.linalg.norm(out); 
        if mid: out[0]=0
        Q=P-out*RF*.80; 
        if not mid:   # foam middles sit in from the spots that were read off
            e=(Q[1]-Q[0]); L=np.linalg.norm(e); want=max(L,.30); m=Q.mean(0); Q=np.array([m-e/L*want/2,m+e/L*want/2])
        O+=roller(Q[0],Q[1],out,i)
    return O
