"""Everything that is its own thing: cat ears on a velvet band, tail, drop earrings, three diamond chains. All in the finished figure's space.
kind: 0 ear front (own picture), 1 band and ear backs (velvet), 2 tail (leather), 3 diamonds, 4 silver"""
import sys; sys.path.insert(0,'/tmp/dc/head'); import json,numpy as np,cv2,trimesh; from scipy.spatial import cKDTree; from scipy.interpolate import splprep,splev,CubicSpline
from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
D=np.load('full.npz'); m=trimesh.Trimesh(D['V'],D['F'],process=False); J=np.load('join.npz'); R,s,t=J['R'],float(J['s']),J['t']; toB=lambda p:s*np.asarray(p,float)@R.T+t; toH=lambda p:(np.asarray(p)-t)@R/s
mh=trimesh.Trimesh(toH(m.vertices),m.faces,process=False); ry=RI(mh); A=json.load(open('anchors.json'))
Vs,Fs,Ns,Ks,Us,Gs=[],[],[],[],[],[]; n0=0; G=1
def put(V,F,k,uv=None,N=None,space='h'):
    global n0
    V=np.asarray(V,float); F=np.asarray(F,int); V=toB(V) if space=='h' else V
    if N is None: N=np.asarray(trimesh.Trimesh(V,F,process=False).vertex_normals)
    Vs.append(V);Fs.append(F+n0);Ns.append(N);Ks.append(np.full(len(V),k));Gs.append(np.full(len(V),G));Us.append(np.full((len(V),2),.5) if uv is None else uv); n0+=len(V)
def tube(P,r,n=12,k=2,space='h',vrep=1.,flat=None):
    P=np.asarray(P,float); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); r=np.broadcast_to(r,(len(P),)); u=np.cross(T[0],[.1,.9,.3]); u/=np.linalg.norm(u); O=[];
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; a=np.linspace(0,2*np.pi,n+1); UV=[]
    for i in range(len(P)):
        u=u-T[i]*(u@T[i]); u/=np.linalg.norm(u); w=np.cross(T[i],u)
        uu,ww=u,w
        if flat is not None: ww=flat[i]-T[i]*(flat[i]@T[i]); ww/=np.linalg.norm(ww); uu=np.cross(ww,T[i])*2.6
        O.append(P[i]+r[i]*(np.cos(a)[:,None]*uu+np.sin(a)[:,None]*ww)); UV.append(np.c_[a/(2*np.pi),np.full(n+1,(L[i]*vrep)%1. if 0 else L[i]/L[-1])])
    O=np.concatenate(O); f=[]; c=n+1
    for i in range(len(P)-1):
        for j in range(n): q=i*c+j; f+=[[q,q+1,q+c],[q+1,q+c+1,q+c]]
    f=np.array(f); mm=trimesh.Trimesh(O,f,process=False)
    if ((mm.triangles_center-P[np.minimum(np.arange(len(f))//(2*n),len(P)-1)])*mm.face_normals).sum()<0: f=f[:,::-1]
    N=O-np.repeat(P,c,0); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
    if space=='h': N=N@R.T
    put(O,f,k,np.concatenate(UV),N,space)
def gem(c,n,r,k=3,up=None):    # a brilliant: table, crown, girdle; flat facets
    n=n/np.linalg.norm(n); u=np.cross(n,[.2,.9,.1]) if up is None else up-n*(up@n); u/=np.linalg.norm(u); w=np.cross(n,u); a=np.arange(6)*np.pi/3; ring=lambda q,h:c+q*r*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*w)+h*r*n; a0=ring(.55,.75); a=a+np.pi/6; a1=ring(1.,.25); a2=ring(.85,-.35); T=[]
    for i in range(6): j=(i+1)%6; T+=[[a0[0],a0[i],a0[j]]] if 0<i<5 else []; T+=[[a0[i],a1[i],a0[j]],[a0[j],a1[i],a1[j]],[a1[i],a2[i],a1[j]],[a1[j],a2[i],a2[j]]]
    T=np.array(T); fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); fl=((T.mean(1)-c)*fn).sum(1)<0; T[fl]=T[fl][:,::-1]; g=np.random.default_rng(int(abs(c[0]*1e5))%9999).random(len(T)); put(T.reshape(-1,3),np.arange(len(T)*3).reshape(-1,3),k,np.repeat(np.c_[g,np.full(len(T),.5)],3,0))
cam=np.array(A['cam']); from fit import axes
Ax=axes(cam)
def ray(px):    # a spot of the close-up (raw pixels) -> line of sight in head space
    q=np.asarray(px,float); q=np.c_[(q[:,0]-152)/A['k'],(q[:,1]-5)/A['k']]/960; d=np.c_[(q[:,0]-.5-cam[5])/cam[4],(.5+cam[6]-q[:,1])/cam[4],-np.full(len(q),1/cam[3])]; return np.array([0,0,1/cam[3]])@Ax,(d/np.linalg.norm(d,axis=1,keepdims=True))@Ax
def at_depth(px,z): o,d=ray(px); return o+d*((np.broadcast_to(z,(len(d),))-o[2])/d[:,2])[:,None]
def hit(o,d): 
    o=np.broadcast_to(o,d.shape); l,i,f=ry.intersects_location(o,d,multiple_hits=False); P=np.full(d.shape,np.nan); N=P.copy(); P[i]=l; N[i]=mh.face_normals[f]; return P,N
# ---- band: a half ring over the head, resting on the hair
c0=np.array(A['band_c']); tilt=A['band_tilt']; a=np.linspace(np.radians(A['band_a']),np.pi-np.radians(A['band_a']),90); up=np.array([0,np.cos(tilt),np.sin(tilt)]); d=np.cos(a)[:,None]*np.array([1.,0,0])+np.sin(a)[:,None]*up
P,N=hit(c0+d*3,-d); rr=np.linalg.norm(P-c0,axis=1); ok=~np.isnan(rr); rr=np.interp(a,a[ok],rr[ok]); rr=np.maximum(rr,cv2.GaussianBlur(rr[None].astype(np.float32),(1,1),0)[0]); k_=np.ones(9)/9; r2=np.convolve(np.pad(rr,4,'edge'),k_,'valid'); BP=c0+d*(r2+.012)[:,None]; tube(BP,.013,12,1,flat=d)
# ---- ears: outline read off the close-up, hollow to the front, soft back
E0=[(338,352),(312,290),(296,215),(293,150),(296,95),(304,66),(330,50),(368,55),(425,78),(480,103),(520,130),(552,158),(520,176),(470,204),(425,240),(385,285),(355,330)]
def ear(px,z0):
    px=np.array(px,float); tck,_=splprep(np.r_[px,px[:1]].T,s=60,per=1); O=np.stack(splev(np.linspace(0,1,64,endpoint=False),tck),1); ce=O.mean(0); rings=np.linspace(0,1,9)[1:]
    pts=np.concatenate([ce[None]]+[ce+(O-ce)*q for q in rings]); rad=np.r_[0,np.repeat(rings,64)]
    base=np.clip((pts[:,1]-60)/290,0,1); 
    F=[[0,1+i,1+(i+1)%64] for i in range(64)]
    for r_ in range(7):
        for i in range(64): a_,b_=1+r_*64+i,1+r_*64+(i+1)%64; F+=[[a_,a_+64,b_],[b_,a_+64,b_+64]]
    F=np.array(F); lean=A['ear_lean']*(1-base)
    front=at_depth(pts,z0-lean-.055*(1-rad**2)+.0); back=at_depth(pts,z0-lean-.02-.085*(1-rad**2)**.6)
    if np.asarray(trimesh.Trimesh(front,F,process=False).face_normals)[:,2].mean()<0: F=F[:,::-1]
    x0,y0,x1,y1=A['ear_box']; mir=px[:,0].mean()>650; X_=(1304-pts[:,0]) if mir else pts[:,0]; put(front,F,0,np.c_[(X_-x0)/(x1-x0),(pts[:,1]-y0)/(y1-y0)]); put(back,F[:,::-1],1)
    rim=np.r_[np.arange(449,513),449]; tube((front[rim]+back[rim])/2,.0125,8,1)
E0=[(345+(x-345)*1.12,250+(y-250)*1.14) for x,y in E0]
ear(E0,A['ear_z']); ear([(1304-x,y) for x,y in E0],A['ear_z'])
# ---- earrings: stud, three strings of stones, a drop
for px in A['lobes']:
    o,d=ray([px]); L_=np.array(A['lobe_%s'%('l' if px[0]<650 else 'r')]); sx=np.sign(L_[0]); c=L_+[sx*.012,0,.012]; out=np.array([sx*.55,0,.83]); gem(c,out,.022)
    for q in(-1,0,1):
        for i in range(8 if q else 9): gem(c+[q*.021*.83,-.042-.0205*i,-q*sx*.021*.4],out,.0112)
    gem(c+[0,-.245,0],out,.017)
# ---- chains: rest on neck and chest, all the way round
def ring_path(front,side,back,off,n=400):
    ax=np.array(A['neck_c']); th=np.linspace(-np.pi,np.pi,n,endpoint=False); y=np.where(np.abs(th)<np.pi/2,side+(front-side)*np.cos(th).clip(0)**1.6,side+(back-side)*(-np.cos(th)).clip(0)**1.2); c=np.c_[np.zeros(n)+ax[0],y,ax[1]+ax[2]*(ax[3]-y)]; d=np.c_[np.sin(th),np.zeros(n),np.cos(th)]; P,N=hit(c,d); r_=np.linalg.norm(P-c,axis=1); lim=.33+(A['neck_r']-.33)*np.cos(th).clip(0)**.5; ok=np.isfinite(r_)&(r_<lim); r_=np.interp(th,th[ok],r_[ok],period=2*np.pi); r_=np.maximum(cv2.GaussianBlur(np.tile(r_,3)[None].astype(np.float32),(0,0),9)[0][n:2*n],r_-.004); return c+d*(r_+off)[:,None],d
def stones(P,d,r,gap):
    Q=np.r_[P,P[:1]]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; n=int(L[-1]/gap); u=np.arange(n)*L[-1]/n; C=np.stack([np.interp(u,L,Q[:,i]) for i in range(3)],1); dd=np.stack([np.interp(u,L,np.r_[d,d[:1]][:,i]) for i in range(3)],1)
    for c,e in zip(C,dd): gem(c,e+[0,.25,0],r)
    return n
nst=0; G=0
for (f,sd,bk,r,gap,pend) in A['chains']:
    P,d=ring_path(f,sd,bk,r*.7); nst+=stones(P,d,r,gap); i=np.argmin(np.abs(np.linspace(-np.pi,np.pi,400,endpoint=False))); c=P[i]; e=np.array([0,.2,1.])
    if pend=='cross':
        for q in[(0,-.035),(0,-.058),(0,-.081),(0,-.104),(0,-.127),(-.023,-.066),(.023,-.066)]: p=c+[q[0],q[1],0]; h,_=hit(np.array([p+[0,0,.5]]),np.array([[0,0,-1.]])); gem(np.array([p[0],p[1],max(p[2],h[0,2]+.012) if np.isfinite(h[0,2]) else p[2]]),e,.0135)
    if pend=='drop':
        for q,rr_ in(((0,-.03),.016),((0,-.066),.022)): p=c+[q[0],q[1],0]; h,_=hit(np.array([p+[0,0,.5]]),np.array([[0,0,-1.]])); gem(np.array([p[0],p[1],max(p[2],h[0,2]+.012) if np.isfinite(h[0,2]) else p[2]]),e,rr_)
# ---- tail
G=2; tp=np.array(A['tail']); tck,_=splprep(tp.T,s=0); u=np.linspace(0,1,120); T=np.stack(splev(u,tck),1); rt=A['tail_r']*np.interp(u,[0,.08,.5,.95,1],[1.25,1.05,1,.86,.80]); tube(T,rt,20,2,space='b')
e=T[-1]-T[-2]; e/=np.linalg.norm(e); b=trimesh.creation.icosphere(2,rt[-1]); put(np.asarray(b.vertices)+T[-1],b.faces,2,space='b')
V=np.concatenate(Vs); F=np.concatenate(Fs); np.savez('chains.npz',V=V,F=F,N=np.concatenate(Ns),kind=np.concatenate(Ks),uv=np.concatenate(Us),grp=np.concatenate(Gs)); print('pieces',len(V),len(F),'stones on chains',nst)
