"""The crown came out flatter than in the profiles: it rises to their outline."""
import trimesh,numpy as np
m=trimesh.load('out/hd_raw.ply',process=False); V=np.asarray(m.vertices).copy(); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); w=ss(.30,.78,V[:,1])*np.exp(-((V[:,2]+.03)/.42)**2)*(1-ss(.35,.62,V[:,2])); w[V[:,2]<-.6]*=.3; V[:,1]+=.068*w; trimesh.Trimesh(V,m.faces,process=False).export('out/hd_1.ply')
# the short stubs of hair on temples and forehead go (woven braids hang there instead), and the upper teeth lose the extra length the shape gave them
import scipy.sparse as sp; from scipy.sparse.linalg import spsolve; from scipy.spatial import cKDTree; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
m=trimesh.load('out/hd_1.ply',process=False); V=np.asarray(m.vertices).copy(); N=np.asarray(m.vertex_normals); o=V-N*.002; lc,ri,_=RI(m).intersects_location(o,-N,multiple_hits=False); th=np.full(len(V),9.); th[ri]=np.linalg.norm(lc-o[ri],axis=1)
ear=(V[:,2]>-.06)&(V[:,2]<.22)&(V[:,1]<.32); z=(V[:,2]>.10)&(V[:,2]<.70)&(V[:,1]>-.1)&(V[:,1]<.80)&(np.abs(V[:,0])>.15)&~((V[:,1]<.34)&(V[:,2]>.42))&~ear; t=(th<.10)&z; T=cKDTree(V[t]); d,_=T.query(V,workers=4); sel=z&(d<.022); print('stubs',sel.sum())
F=np.asarray(m.faces); F=F[~sel[F].any(1)]; cc=trimesh.graph.connected_component_labels(trimesh.Trimesh(V,F,process=False).face_adjacency,node_count=len(F)); F=F[np.bincount(cc)[cc]>300]
u=np.unique(F); mp=np.full(len(V),-1); mp[u]=np.arange(len(u)); V=V[u]; F=mp[F]; nv=len(V)
# every hole gets a skin of its own: a flat patch, cut finer, then pulled smooth by its rim
E=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]; K=set(map(tuple,E)); nx={}
for x,y in K:
    if (y,x) not in K: nx.setdefault(y,[]).append(x)
newV,newF=[],[]; n=nv; holes=0
while nx:
    a0=next(iter(nx)); lp=[a0]; c=a0
    while c in nx:
        t_=nx[c].pop(); 
        if not nx[c]: del nx[c]
        if t_==a0: break
        lp.append(t_); c=t_
    if len(lp)<3: continue
    holes+=1; lp=np.array(lp); P=V[lp]; cen=P.mean(0); U=np.linalg.svd(P-cen,full_matrices=False)[2]; q=(P-cen)@U[:2].T; h=.007
    from scipy.spatial import Delaunay; import cv2; pq=(q*1000).astype(np.float32)[:,None]; ins=lambda p,o:np.array([cv2.pointPolygonTest(pq,(float(a)*1000,float(b)*1000),True)>o*1000 for a,b in p],bool)
    gx,gy=np.meshgrid(np.arange(q[:,0].min(),q[:,0].max(),h),np.arange(q[:,1].min(),q[:,1].max(),h)); g=np.c_[gx.ravel(),gy.ravel()]; g=g[ins(g,h*.6)] if len(g) else g.reshape(-1,2)
    al=np.r_[q,g]; al=al+np.random.default_rng(0).normal(0,1e-6,al.shape); tri=Delaunay(al).simplices; c2=al[tri].mean(1); tri=tri[ins(c2,0)]; idx=np.r_[lp,np.arange(n,n+len(g))]; T3=idx[tri]
    if not len(T3): continue
    # the same way round as its rim
    e0={(lp[i],lp[(i+1)%len(lp)]) for i in range(len(lp))}; good=sum(((t[0],t[1]) in e0)+((t[1],t[2]) in e0)+((t[2],t[0]) in e0) for t in T3.tolist()); bad=sum(((t[1],t[0]) in e0)+((t[2],t[1]) in e0)+((t[0],t[2]) in e0) for t in T3.tolist())
    if bad>good: T3=T3[:,::-1]
    newF.append(T3); newV.append(cen+g@U[:2]); n+=len(g)
print('holes',holes,'new',n-nv); V=np.r_[V]+0; V=np.concatenate([V]+newV); F=np.concatenate([F]+newF); m=trimesh.Trimesh(V,F,process=False); e=m.edges_unique; A=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(len(V),)*2).tocsr()
i=np.arange(nv,len(V)); L=sp.diags(np.asarray(A.sum(1)).ravel())-A; rim=A[i].sum(0).A1>0 if hasattr(A[i].sum(0),'A1') else np.asarray(A[i].sum(0)).ravel()>0
# a wider ring moves along a little, so no edge of the patch is left standing
W=rim.astype(float); [W:=np.maximum(W,(A@W>0)*1.) for _ in range(3)]; i=np.nonzero(W>0)[0]; k=np.nonzero(W==0)[0]; B=(L@L)[i]; M=B[:,i]+1e-7*sp.eye(len(i)); V[i]=np.stack([spsolve(M.tocsc(),-(B[:,k]@V[k,c])) for c in range(3)],1)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); y=V[:,1].copy(); w=(1-ss(.140,.165,np.abs(V[:,0])))*ss(.50,.56,V[:,2])*(y<-.079)*(1-ss(-.185,-.23,y)); V[:,1]+=w*(-.079+(y+.079)*.66-y); print('teeth',(w>.5).sum())
trimesh.Trimesh(V,m.faces,process=False).export('out/hd_1.ply')
