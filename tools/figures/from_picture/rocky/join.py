"""The finer head goes onto the body. Both were made from the same side pictures, so a spot in a picture gives a pair of points, one on each shape."""
import sys; sys.path.insert(0,'/tmp/rk/body'); from fit import *; import see; from scipy.spatial import cKDTree
r=np.random.default_rng(0); S=960; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
H=trimesh.load('out/hd_2.ply',process=False); B=trimesh.load('out/bd_2.ply',process=False)
# the rough head's hair leaves a frill at the nape: drawn in to the neck
v_=np.asarray(B.vertices).copy(); k_=np.clip((v_[:,1]-.668)/.012,0,1)*(v_[:,2]<.02); d_=np.hypot((v_[:,0]-.015)/.068,(v_[:,2]-.0)/.080); f_=np.where(d_>1,1/np.maximum(d_,1e-6),1); f_=1-(1-f_)*k_; v_[:,0]=.015+(v_[:,0]-.015)*f_; v_[:,2]*=f_; B=trimesh.Trimesh(v_,B.faces,process=False)
at=lambda F,u,v:np.stack([cv2.remap(F[...,i].astype(np.float32),a[None,:,0].astype(np.float32),a[None,:,1].astype(np.float32),cv2.INTER_LINEAR)[0] for i in(0,1)],-1) if 0 else F[v.astype(int).clip(0,S-1),u.astype(int).clip(0,S-1)]
def pic(d,m,k,n=1500000):   # surface points a picture shows, and where in the uncut picture they are
    C=json.load(open(d+'/cams.json')); p=np.array(C[k]); q,i=trimesh.sample.sample_surface(m,n,seed=1); N=np.asarray(m.face_normals)[i]; e=N@axes(p).T; u=proj(p,q); x,y=(u[:,0]*S),(u[:,1]*S); xi,yi=x.astype(int).clip(0,S-1),y.astype(int).clip(0,S-1); zb=np.full((S,S),-9.); np.maximum.at(zb,(yi,xi),u[:,2]); zb=cv2.dilate(zb,np.ones((3,3))); ok=(e[:,2]>.35)&(u[:,2]>zb[yi,xi]-.02); F=np.load(d+'/flow.npz')[k].astype(float); f=at(F,x,y); sc=json.load(open(d+'/scale.json'))[k]; return q[ok],(np.c_[x,y]+f)[ok]*sc
# where the head goes: the same spots of the face in the close-up and in the front picture; depth from the body's own rough head
from scipy.optimize import least_squares; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
hc=np.array(json.load(open('head/cams.json'))['front']); bc=np.array(json.load(open('body/cams.json'))['front']); Ah=axes(hc)
PA=np.array([(337,508),(245,560),(430,560),(337,632),(337,718),(335,215),(350,82)],float); PB=np.array([((x+63)/2.404255,y/2.404255) for x,y in [(607,318),(577,347),(656,343),(618,380),(622,424),(622,163),(635,95)]],float)
q=PA/960; d=np.c_[(q[:,0]-.5-hc[5])/hc[4],(.5+hc[6]-q[:,1])/hc[4],-np.full(len(q),1/hc[3])]; d/=np.linalg.norm(d,axis=1,keepdims=True); o=np.array([0,0,1/hc[3]])@Ah; d=d@Ah
RH=RI(H); D3=[]
for i in range(len(d)):
    l,_,_=RH.intersects_location(o[None],d[i:i+1],multiple_hits=False)
    if len(l)==0: l=[o+d[i]*((0-o[2])/d[i][2])]
    D3.append(l[0])
D3=np.array(D3); bv0=np.asarray(B.vertices); top=bv0[bv0[:,1]>np.sort(bv0[:,1])[-1]-.28]; hvv=np.asarray(trimesh.load('out/hd_2w.ply',process=False).vertices); htop=hvv[hvv[:,1]>-.45]
def pose(u): return E(u[4],u[3],u[5])[:3,:3],u[0],u[1:4]*0+np.array([u[1],u[2],0.])
def res(u):
    R,s=E(u[4],u[3],u[5])[:3,:3],u[0]; V=s*D3@R.T; z=(top[:,2].min()+top[:,2].max())/2-s*((htop@R.T)[:,2].min()+(htop@R.T)[:,2].max())/2; t=np.array([u[1],u[2],z]); res.t=t
    e=(proj(bc,V+t)[:,:2]*960-PB)*np.array([.6,.8,.8,.8,1,1,.7])[:,None]; return np.r_[e.ravel(),40*u[3],25*u[4],90*u[5]]
o_=least_squares(res,[.2,0,.75,0,0,0],loss='soft_l1',f_scale=2); u=o_.x; res(u); t=res.t; s=u[0]; R=E(u[4],u[3],u[5])[:3,:3]; print('scale',s.round(4),'t',t.round(3),'turn',np.degrees(u[3:]).round(1),'miss px',(o_.fun[:14].reshape(-1,2)).round(1).tolist())
Bt=np.asarray(B.vertices); print('rough head y',top[:,1].min(),top[:,1].max(),'z',top[:,2].min(),top[:,2].max(),'new y',(s*htop@R.T+t)[:,1].min(),(s*htop@R.T+t)[:,1].max())
hv=np.asarray(H.vertices); V=s*hv@R.T+t; bv=np.asarray(B.vertices); hn=np.asarray(H.vertex_normals)@R.T; bn=np.asarray(B.vertex_normals)
# the two shapes melt into each other along the upper edge of the chains: a blend of their distance fields, meshed afresh there
from skimage import measure
CUT=lambda h:h[:,1]-np.interp(h[:,2],[-.6,-.27,.2,.3],[-.28,-.29,-.63,-.84]); BD=.045
bh=(bv-t)@R/s; gh,gb=CUT(hv),CUT(bh); tip=np.zeros(len(hv),bool)
F1=H.faces[((gh>BD)|tip)[H.faces].all(1)]; F0=B.faces[(gb<-BD)[B.faces].all(1)]
hd=.0017/s; lo,hi=np.array([-1.0,-1.25,-1.0]),np.array([1.0,-.10,.60]); n=np.ceil((hi-lo)/hd).astype(int); gx=[lo[i]+hd*np.arange(n[i]) for i in range(3)]; G=np.stack(np.meshgrid(*gx,indexing='ij'),-1).reshape(-1,3); g=CUT(G); band=np.abs(g)<BD+.03; print('grid',n,band.sum())
def field(P,V_,N_):
    k=cKDTree(V_); d,j=k.query(P,k=3,workers=4); w=1/(d+1e-4)**2; w/=w.sum(1,keepdims=True); sd=(((P[:,None]-V_[j])*N_[j]).sum(2)*w).sum(1); return np.where(np.abs(sd)<d[:,0],np.sign(sd)*np.minimum(d[:,0],np.abs(sd)*1.0+0*d[:,0]),np.sign(sd)*d[:,0])
near=lambda A,c:(A[:,1]<.0)&(np.abs(c)<BD+.12)
Hn=np.asarray(H.vertex_normals); Bn=bn@R; P=G[band]; ih=near(hv,gh); ib=near(bh,gb); fh=field(P,hv[ih],Hn[ih]); fb=field(P,bh[ib],Bn[ib]); w=ss(-.032,.032,g[band]); f=np.full(len(G),.05); f[band]=w*fh+(1-w)*fb; f=f.reshape(n)
from scipy import ndimage as nd
bm=band.reshape(n); ff=nd.gaussian_filter(np.where(bm,f,0),.8)/np.maximum(nd.gaussian_filter(bm.astype(float),.8),1e-6); mv,mf,_,_=measure.marching_cubes(np.where(bm,ff,.05),0.,mask=nd.binary_erosion(bm)); mv=lo+mv*hd; mf=mf[:,::-1]
cc=trimesh.graph.connected_component_labels(trimesh.Trimesh(mv,mf,process=False).face_adjacency,node_count=len(mf)); q=np.bincount(cc); mf=mf[q[cc]>800]; mm=trimesh.Trimesh(mv,mf,process=False); fn=(mm.vertex_normals); 
if ((mm.triangles_center[:,[0,2]]*mm.face_normals[:,[0,2]]).sum(1)).mean()<0: mf=mf[:,::-1]
wm=ss(-.032,.032,CUT(mv)); toH=hv[ih][cKDTree(hv[ih]).query(mv,workers=4)[1]]-mv; toB=bh[ib][cKDTree(bh[ib]).query(mv,workers=4)[1]]-mv; pm=wm>.5; bk=np.where(pm[:,None],toH,toB); bk*=np.minimum(1,.05/np.maximum(np.linalg.norm(bk,axis=1),1e-6))[:,None]
VA=np.r_[bv,V,s*mv@R.T+t]; FA=np.r_[F0,F1+len(bv),mf+len(bv)+len(V)]; part=np.r_[np.zeros(len(bv)),np.ones(len(V)),pm]; wt=np.r_[np.zeros(len(bv)),np.where(tip,1,ss(-.032,.032,gh)),wm]; back=np.r_[np.zeros((len(bv)+len(V),3)),s*bk@R.T]
m=trimesh.Trimesh(VA,FA,process=False); cc=trimesh.graph.connected_component_labels(m.face_adjacency,node_count=len(FA)); q=np.bincount(cc); print('pieces',np.sort(q)[::-1][:8]); FA=FA[q[cc]>10000]; u=np.unique(FA); mp=np.full(len(VA),-1); mp[u]=np.arange(len(u)); m2=trimesh.Trimesh(VA[u],mp[FA],process=False); m2.export('out/full.ply'); np.savez('join.npz',R=R,s=s,t=t,back=back[u],part=part[u].astype(float),w=wt[u],V=VA[u]); print(len(u),len(FA))

np.savez('full.npz',V=VA[u],F=mp[FA])
