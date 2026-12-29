"""The finer head goes onto the body. Both were made from the same side pictures, so a spot in a picture gives a pair of points, one on each shape."""
import sys; sys.path.insert(0,'/tmp/va/body'); from fit import *; import see; from scipy.spatial import cKDTree
r=np.random.default_rng(0); S=960; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
H=trimesh.load('out/hd_2.ply',process=False); B=trimesh.load('out/bd_2.ply',process=False)
at=lambda F,u,v:np.stack([cv2.remap(F[...,i].astype(np.float32),a[None,:,0].astype(np.float32),a[None,:,1].astype(np.float32),cv2.INTER_LINEAR)[0] for i in(0,1)],-1) if 0 else F[v.astype(int).clip(0,S-1),u.astype(int).clip(0,S-1)]
def pic(d,m,k,n=1500000):   # surface points a picture shows, and where in the uncut picture they are
    C=json.load(open(d+'/cams.json')); p=np.array(C[k]); q,i=trimesh.sample.sample_surface(m,n,seed=1); N=np.asarray(m.face_normals)[i]; e=N@axes(p).T; u=proj(p,q); x,y=(u[:,0]*S),(u[:,1]*S); xi,yi=x.astype(int).clip(0,S-1),y.astype(int).clip(0,S-1); zb=np.full((S,S),-9.); np.maximum.at(zb,(yi,xi),u[:,2]); zb=cv2.dilate(zb,np.ones((3,3))); ok=(e[:,2]>.35)&(u[:,2]>zb[yi,xi]-.02); F=np.load(d+'/flow.npz')[k].astype(float); f=at(F,x,y); sc=json.load(open(d+'/scale.json'))[k]; return q[ok],(np.c_[x,y]+f)[ok]*sc
CR=dict(left=(80,16),right=(56,16),back=(136,0)); A_,B_=[],[]
for k in CR:
    a,ua=pic('head',H,k); b,ub=pic('body',B,k); ua=ua/2+CR[k]; d,j=cKDTree(ub).query(ua,workers=4); g=np.nonzero(d<.6)[0]; g=r.choice(g,min(len(g),6000),False); A_.append(a[g]); B_.append(b[j[g]]); print(k,len(g))
A_=np.concatenate(A_); B_=np.concatenate(B_); ok=A_[:,1]>-.5; A_,B_=A_[ok],B_[ok]; w=np.ones(len(A_))
def um(A,B,w): w=w/w.sum(); a,b=(A*w[:,None]).sum(0),(B*w[:,None]).sum(0); U,D,Vt=np.linalg.svd(((B-b)*w[:,None]).T@(A-a)); Q=np.diag([1,1,np.sign(np.linalg.det(U@Vt))]); R=U@Q@Vt; s=(D*np.diag(Q)).sum()/(((A-a)**2).sum(1)*w).sum(); return R,s,b-s*R@a
for it in range(60): R,s,t=um(A_,B_,w); e=np.linalg.norm(s*A_@R.T+t-B_,axis=1); c=max(np.median(e),.008); w=1/(1+(e/c)**2)**2
pt=np.arcsin(-R[1,2]); R=E(pt,0,0)[:3,:3]; w/=w.sum(); a,b=(A_*w[:,None]).sum(0),(B_*w[:,None]).sum(0); Y=(A_-a)@R.T; s=((B_-b)*Y*w[:,None]).sum()/((Y**2)*w[:,None]).sum(); t=b-s*R@a; e=np.linalg.norm(s*A_@R.T+t-B_,axis=1)
print('scale',round(s,4),'error',np.median(e).round(4),'turn',np.degrees([np.arctan2(R[0,2],R[2,2]),np.arcsin(-R[1,2]),np.arctan2(R[1,0],R[1,1])]).round(1))
hv=np.asarray(H.vertices); V=s*hv@R.T+t; bv=np.asarray(B.vertices); hn=np.asarray(H.vertex_normals)@R.T; bn=np.asarray(B.vertex_normals)
# the two shapes melt into each other along the upper edge of the chains: a blend of their distance fields, meshed afresh there
from skimage import measure
CUT=lambda h:h[:,1]-np.interp(h[:,2],[-.2,.2,.4],[-.50,-.80,-.88]); BD=.10
bh=(bv-t)@R/s; gh,gb=CUT(hv),CUT(bh); tip=(np.abs(hv[:,0])>.40)&(hv[:,1]>-.62)&(hv[:,1]<-.05)
F1=H.faces[((gh>BD)|tip)[H.faces].all(1)]; F0=B.faces[(gb<-BD)[B.faces].all(1)]
hd=.0017/s; lo,hi=np.array([-1.15,-1.12,-1.0]),np.array([1.15,-.30,.70]); n=np.ceil((hi-lo)/hd).astype(int); gx=[lo[i]+hd*np.arange(n[i]) for i in range(3)]; G=np.stack(np.meshgrid(*gx,indexing='ij'),-1).reshape(-1,3); g=CUT(G); band=np.abs(g)<BD+.03; print('grid',n,band.sum())
def field(P,V_,N_):
    k=cKDTree(V_); d,j=k.query(P,k=3,workers=4); w=1/(d+1e-4)**2; w/=w.sum(1,keepdims=True); sd=(((P[:,None]-V_[j])*N_[j]).sum(2)*w).sum(1); return np.where(np.abs(sd)<d[:,0],np.sign(sd)*np.minimum(d[:,0],np.abs(sd)*1.0+0*d[:,0]),np.sign(sd)*d[:,0])
near=lambda A,c:(A[:,1]<.0)&(np.abs(c)<BD+.12)
Hn=np.asarray(H.vertex_normals); Bn=bn@R; P=G[band]; ih=near(hv,gh); ib=near(bh,gb); fh=field(P,hv[ih],Hn[ih]); fb=field(P,bh[ib],Bn[ib]); w=ss(-.07,.07,g[band]); f=np.full(len(G),.05); f[band]=w*fh+(1-w)*fb; f=f.reshape(n)
from scipy import ndimage as nd
bm=band.reshape(n); ff=nd.gaussian_filter(np.where(bm,f,0),.8)/np.maximum(nd.gaussian_filter(bm.astype(float),.8),1e-6); mv,mf,_,_=measure.marching_cubes(np.where(bm,ff,.05),0.,mask=nd.binary_erosion(bm)); mv=lo+mv*hd; mf=mf[:,::-1]
cc=trimesh.graph.connected_component_labels(trimesh.Trimesh(mv,mf,process=False).face_adjacency,node_count=len(mf)); q=np.bincount(cc); mf=mf[q[cc]>800]; mm=trimesh.Trimesh(mv,mf,process=False); fn=(mm.vertex_normals); 
if ((mm.triangles_center[:,[0,2]]*mm.face_normals[:,[0,2]]).sum(1)).mean()<0: mf=mf[:,::-1]
wm=ss(-.07,.07,CUT(mv)); toH=hv[ih][cKDTree(hv[ih]).query(mv,workers=4)[1]]-mv; toB=bh[ib][cKDTree(bh[ib]).query(mv,workers=4)[1]]-mv; pm=wm>.5; bk=np.where(pm[:,None],toH,toB); bk*=np.minimum(1,.05/np.maximum(np.linalg.norm(bk,axis=1),1e-6))[:,None]
VA=np.r_[bv,V,s*mv@R.T+t]; FA=np.r_[F0,F1+len(bv),mf+len(bv)+len(V)]; part=np.r_[np.zeros(len(bv)),np.ones(len(V)),pm]; wt=np.r_[np.zeros(len(bv)),np.where(tip,1,ss(-.07,.07,gh)),wm]; back=np.r_[np.zeros((len(bv)+len(V),3)),s*bk@R.T]
m=trimesh.Trimesh(VA,FA,process=False); cc=trimesh.graph.connected_component_labels(m.face_adjacency,node_count=len(FA)); q=np.bincount(cc); print('pieces',np.sort(q)[::-1][:8]); FA=FA[q[cc]>800]; u=np.unique(FA); mp=np.full(len(VA),-1); mp[u]=np.arange(len(u)); m2=trimesh.Trimesh(VA[u],mp[FA],process=False); m2.export('out/full.ply'); np.savez('join.npz',R=R,s=s,t=t,back=back[u],part=part[u].astype(float),w=wt[u],V=VA[u]); print(len(u),len(FA))
