"""The finer head goes onto the body. Both were made from the same side pictures, so a spot in a picture gives a pair of points, one on each shape."""
import sys; sys.path.insert(0,'/tmp/tx/body'); from fit import *; import see; from scipy.spatial import cKDTree
r=np.random.default_rng(0); S=960; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
H=trimesh.load('out/hd_1.ply',process=False); B=trimesh.load('out/bd_2.ply',process=False)
at=lambda F,u,v:np.stack([cv2.remap(F[...,i].astype(np.float32),a[None,:,0].astype(np.float32),a[None,:,1].astype(np.float32),cv2.INTER_LINEAR)[0] for i in(0,1)],-1) if 0 else F[v.astype(int).clip(0,S-1),u.astype(int).clip(0,S-1)]
def pic(d,m,k,n=1500000):   # surface points a picture shows, and where in the uncut picture they are
    C=json.load(open(d+'/cams.json')); p=np.array(C[k]); q,i=trimesh.sample.sample_surface(m,n,seed=1); N=np.asarray(m.face_normals)[i]; e=N@axes(p).T; u=proj(p,q); x,y=(u[:,0]*S),(u[:,1]*S); xi,yi=x.astype(int).clip(0,S-1),y.astype(int).clip(0,S-1); zb=np.full((S,S),-9.); np.maximum.at(zb,(yi,xi),u[:,2]); zb=cv2.dilate(zb,np.ones((3,3))); ok=(e[:,2]>.35)&(u[:,2]>zb[yi,xi]-.02); F=np.load(d+'/flow.npz')[k].astype(float); f=at(F,x,y); sc=json.load(open(d+'/scale.json'))[k]; return q[ok],(np.c_[x,y]+f)[ok]*sc
CR=dict(left=(20,14),right=(322,14),back=(130,14)); A_,B_=[],[]
for k in CR:
    a,ua=pic('head',H,k); b,ub=pic('body',B,k); ua=ua/3+CR[k]; d,j=cKDTree(ub).query(ua,workers=4); g=np.nonzero(d<.6)[0]; g=r.choice(g,min(len(g),6000),False); A_.append(a[g]); B_.append(b[j[g]]); print(k,len(g))
A_=np.concatenate(A_); B_=np.concatenate(B_); ok=(np.abs(A_[:,0]-np.median(A_[:,0]))<.45); A_,B_=A_[ok],B_[ok]; w=np.ones(len(A_))
def um(A,B,w): w=w/w.sum(); a,b=(A*w[:,None]).sum(0),(B*w[:,None]).sum(0); U,D,Vt=np.linalg.svd(((B-b)*w[:,None]).T@(A-a)); Q=np.diag([1,1,np.sign(np.linalg.det(U@Vt))]); R=U@Q@Vt; s=(D*np.diag(Q)).sum()/(((A-a)**2).sum(1)*w).sum(); return R,s,b-s*R@a
for it in range(60): R,s,t=um(A_,B_,w); e=np.linalg.norm(s*A_@R.T+t-B_,axis=1); c=max(np.median(e),.008); w=1/(1+(e/c)**2)**2
pt=np.arcsin(-R[1,2]); R=E(pt,0,0)[:3,:3]; w/=w.sum(); a,b=(A_*w[:,None]).sum(0),(B_*w[:,None]).sum(0); Y=(A_-a)@R.T; s=((B_-b)*Y*w[:,None]).sum()/((Y**2)*w[:,None]).sum(); t=b-s*R@a; e=np.linalg.norm(s*A_@R.T+t-B_,axis=1)
print('scale',round(s,4),'error',np.median(e).round(4),'turn',np.degrees([np.arctan2(R[0,2],R[2,2]),np.arcsin(-R[1,2]),np.arctan2(R[1,0],R[1,1])]).round(1))
hv=np.asarray(H.vertices); V=s*hv@R.T+t; bv=np.asarray(B.vertices); hn=np.asarray(H.vertex_normals)@R.T; bn=np.asarray(B.vertex_normals)
# the cut runs just outside the chain: everything on the head's side is the finer piece
g_=lambda h:.92*h[:,2]+.39*h[:,1]; G=float(sys.argv[1]) if len(sys.argv)>1 else -.47; gh=g_(hv); bh=(bv-t)@R/s; gb=g_(bh); 
keepH=(gh>G)&(hv[:,1]>-.80)&(np.abs(hv[:,0])<np.interp(gh,[G,G+.30,G+.34],[.50,.52,9]))|(np.abs(hv[:,0])>.30)&(hv[:,1]>-.29)|(hv[:,1]>-.17); F1=H.faces[keepH[H.faces].all(1)]
cc=trimesh.graph.connected_component_labels(trimesh.Trimesh(hv,F1,process=False).face_adjacency,node_count=len(F1)); n=np.bincount(cc); F1=F1[n[cc]>1500]
inside=(gb>-.24)&(np.abs(bh[:,0])<np.interp(gb,[-.24,0.05,.1],[.40,.45,9]))|(bh[:,1]>-.12); F0=B.faces[~inside[B.faces].any(1)]
def ed(F): e=np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1); u,c=np.unique(e,axis=0,return_counts=True); return np.unique(u[c==1])
rh=ed(F1); uh=np.unique(F1); ub=np.unique(F0); V2,b2=V.copy(),bv.copy(); print('rims',len(rh))
# the edge of the finer piece dips into the shoulders and chest
Kb=cKDTree(bv[ub]); d,j=Kb.query(V[rh],k=5,workers=4); D=(bv[ub][j].mean(1)-bn[ub][j[:,0]]*.012)-V[rh]; ok=np.linalg.norm(D,axis=1)<.12; print('gap',np.linalg.norm(D,axis=1).mean().round(3),ok.mean().round(2)); rp,D=V[rh][ok],D[ok]
dd,k=cKDTree(rp).query(V,k=60,workers=4); gg=np.exp(-((dd-dd[:,:1])/.03)**2)+1e-9; V2+=(D[k]*gg[...,None]).sum(1)/gg.sum(1)[:,None]*np.exp(-(dd[:,0]/.028)**2)[:,None]
# whatever of the body's own rough chain would stick out goes under the finer one
for it in range(2):
    tr=cKDTree(V2[uh]); d,j=tr.query(b2,workers=4); q=V2[uh][j]; nq=hn[uh][j]; dep=((b2-q)*nq).sum(1); sel=(gb>G+.045)&(d<.09)&(np.linalg.norm((b2-q)-dep[:,None]*nq,axis=1)<.03)&(dep>-.010); mv=np.zeros(len(b2)); mv[sel]=-(dep[sel]+.010); sm=np.nonzero((gb>G-.1)&(d<.12))[0]; dd,k=cKDTree(b2[sm]).query(b2[sm],k=30,workers=4); mm=mv[sm][k]; mv2=np.minimum(mv[sm],mm.mean(1)); b2[sm]+=nq[sm]*mv2[:,None]
m=trimesh.Trimesh(np.r_[b2,V2],np.r_[F0,F1+len(bv)],process=False); part=np.r_[np.zeros(len(bv)),np.ones(len(V))]; back=np.r_[bv-b2,V-V2]
cc=trimesh.graph.connected_component_labels(m.face_adjacency,node_count=len(m.faces)); n=np.bincount(cc); print('pieces',np.sort(n)[::-1][:8]); m.update_faces(n[cc]>1500); u=np.unique(m.faces); mp=np.full(len(m.vertices),-1); mp[u]=np.arange(len(u)); V=m.vertices[u]; m2=trimesh.Trimesh(V,mp[m.faces],process=False); m2.export('out/full.ply'); np.savez('join.npz',R=R,s=s,t=t,back=back[u],part=part[u],V=V); print(len(V),len(m2.faces))
