"""The finer head goes onto the body. Both were made from the same side pictures, so a spot in a picture gives a pair of points, one on each shape."""
import sys; sys.path.insert(0,'/tmp/dr/body'); from fit import *; import see; from scipy.spatial import cKDTree
r=np.random.default_rng(0); S=960; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
H=trimesh.load('out/hd_2.ply',process=False); B=trimesh.load('out/bd_2.ply',process=False)
def um(A,B,w): w=w/w.sum(); a,b=(A*w[:,None]).sum(0),(B*w[:,None]).sum(0); U,D,Vt=np.linalg.svd(((B-b)*w[:,None]).T@(A-a)); Q=np.diag([1,1,np.sign(np.linalg.det(U@Vt))]); R=U@Q@Vt; s=(D*np.diag(Q)).sum()/(((A-a)**2).sum(1)*w).sum(); return R,s,b-s*R@a
# the body's own rough head says where the fine one goes: closest points both ways, only size, place and nod are free
hs=trimesh.sample.sample_surface(H,60000,seed=0)[0]; hs=hs[(hs[:,1]>-.75)&(hs[:,1]>-.35-.9*np.clip(hs[:,2]+.3,-9,0))]; bs=trimesh.sample.sample_surface(B,400000,seed=0)[0]; top=B.bounds[1,1]; bs=bs[bs[:,1]>top-.42]; s=.163; t=np.array([0,top-1.01*s,bs[bs[:,1]>top-.1][:,2].mean()+.03*s]); R=np.eye(3); kt=cKDTree(bs)
for it in range(60):
    P=s*hs@R.T+t; d,j=kt.query(P,workers=4); ok=d<max(.05*.93**it,.012); R1,s1,t1=um(hs[ok],bs[j[ok]],np.ones(ok.sum())); pt=np.clip(np.arcsin(-R1[1,2]),-.12,.12); R=E(pt,0,0)[:3,:3]; a,b=hs[ok].mean(0),bs[j[ok]].mean(0); Y=(hs[ok]-a)@R.T; s=((bs[j[ok]]-b)*Y).sum()/(Y**2).sum(); t=b-s*R@a; t[0]=t[0]
print('scale',round(s,4),'fit',np.median(d).round(4),'nod',np.degrees(pt).round(1),t.round(3),'body top',top.round(3),'head top',(s*(np.asarray(H.vertices)@R.T)[:,1]+t[1]).max().round(3))
hv=np.asarray(H.vertices); V=s*hv@R.T+t; bv=np.asarray(B.vertices); hn=np.asarray(H.vertex_normals)@R.T; bn=np.asarray(B.vertex_normals)
# the two shapes melt into each other along the upper edge of the chains: a blend of their distance fields, meshed afresh there
from skimage import measure
CZ_=([-.6,-.2,.1,.35,.5],[-.36,-.46,-.74,-1.02,-1.06]); CUT=lambda h:h[:,1]-np.interp(h[:,2],*CZ_); OUT=lambda h:ss(.58,.68,np.hypot(h[:,0],h[:,2]+.06))*(h[:,2]<.36)*(h[:,1]<-.2); BD=.20
bh=(bv-t)@R/s; gh,gb=CUT(hv),CUT(bh); tip=np.zeros(len(hv),bool)
F1=H.faces[((gh>BD-.035)|tip)[H.faces].all(1)]; F0=B.faces[((gb<-BD+.035)|(OUT(bh)>.99)&(bh[:,1]<-.3))[B.faces].all(1)]
hd=.0019/s; lo,hi=np.array([-1.3,-1.35,-1.5]),np.array([1.3,-.05,.90]); n=np.ceil((hi-lo)/hd).astype(int); gx=[lo[i]+hd*np.arange(n[i]) for i in range(3)]; G=np.stack(np.meshgrid(*gx,indexing='ij'),-1).reshape(-1,3); g=CUT(G); band=np.abs(g)<BD+.03; print('grid',n,band.sum())
def field(P,V_,N_):
    k=cKDTree(V_); d,j=k.query(P,k=3,workers=4); w=1/(d+1e-4)**2; w/=w.sum(1,keepdims=True); sd=(((P[:,None]-V_[j])*N_[j]).sum(2)*w).sum(1); return np.where(np.abs(sd)<d[:,0],np.sign(sd)*np.minimum(d[:,0],np.abs(sd)*1.0+0*d[:,0]),np.sign(sd)*d[:,0])
near=lambda A,c:(A[:,1]<.25)&(np.abs(c)<BD+.12)
Hn=np.asarray(H.vertex_normals); Bn=bn@R; P=G[band]; ih=near(hv,gh); ib=near(bh,gb); fh=field(P,hv[ih],Hn[ih]); fb=field(P,bh[ib],Bn[ib]); w=ss(-.17,.17,g[band])*(1-OUT(P)); f=np.full(len(G),.05); f[band]=w*fh+(1-w)*fb; f=f.reshape(n)
from scipy import ndimage as nd
bm=band.reshape(n); ff=nd.gaussian_filter(np.where(bm,f,0),.8)/np.maximum(nd.gaussian_filter(bm.astype(float),.8),1e-6); mv,mf,_,_=measure.marching_cubes(np.where(bm,ff,.05),0.,mask=nd.binary_erosion(bm)); mv=lo+mv*hd; mf=mf[:,::-1]
cc=trimesh.graph.connected_component_labels(trimesh.Trimesh(mv,mf,process=False).face_adjacency,node_count=len(mf)); q=np.bincount(cc); mf=mf[q[cc]>800]; mm=trimesh.Trimesh(mv,mf,process=False); fn=(mm.vertex_normals); 
if ((mm.triangles_center[:,[0,2]]*mm.face_normals[:,[0,2]]).sum(1)).mean()<0: mf=mf[:,::-1]
wm=ss(-.17,.17,CUT(mv))*(1-OUT(mv)); toH=hv[ih][cKDTree(hv[ih]).query(mv,workers=4)[1]]-mv; toB=bh[ib][cKDTree(bh[ib]).query(mv,workers=4)[1]]-mv; pm=wm>.5; bk=np.where(pm[:,None],toH,toB); bk*=np.minimum(1,.05/np.maximum(np.linalg.norm(bk,axis=1),1e-6))[:,None]
VA=np.r_[bv,V,s*mv@R.T+t]; FA=np.r_[F0,F1+len(bv),mf+len(bv)+len(V)]; part=np.r_[np.zeros(len(bv)),np.ones(len(V)),pm]; wt=np.r_[np.zeros(len(bv)),np.where(tip,1,ss(-.17,.17,gh)),wm]; back=np.r_[np.zeros((len(bv)+len(V),3)),s*bk@R.T]
m=trimesh.Trimesh(VA,FA,process=False); cc=trimesh.graph.connected_component_labels(m.face_adjacency,node_count=len(FA)); q=np.bincount(cc); print('pieces',np.sort(q)[::-1][:8]); FA=FA[q[cc]>800]; u=np.unique(FA); mp=np.full(len(VA),-1); mp[u]=np.arange(len(u)); m2=trimesh.Trimesh(VA[u],mp[FA],process=False); m2.export('out/full.ply'); np.savez('join.npz',R=R,s=s,t=t,back=back[u],part=part[u].astype(float),w=wt[u],V=VA[u]); print(len(u),len(FA))
