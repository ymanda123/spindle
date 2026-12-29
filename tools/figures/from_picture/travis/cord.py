"""Which parts of the head are braids: thin cords, found by measuring how thick the shape is under every point."""
import sys; sys.path.insert(0,'/tmp/tr/body'); from fit import *; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI; from scipy.spatial import cKDTree; import fast_simplification as f
H=trimesh.load('out/hd_1.ply',process=False); v,t=f.simplify(np.asarray(H.vertices,np.float32),H.faces,.5); m=trimesh.Trimesh(v,t,process=False); V=np.asarray(m.vertices); N=np.asarray(m.vertex_normals); ry=RI(m); r=np.random.default_rng(0)
# mean thickness over a small cone of directions
th=np.zeros((len(V),7),np.float32)
for k in range(7):
    d=-N+(0 if k==0 else .45)*r.normal(size=N.shape); d/=np.linalg.norm(d,axis=1,keepdims=True); loc,ir,_=ry.intersects_location(V+d*2e-3,d,multiple_hits=False); th[:,k]=9; th[ir,k]=np.linalg.norm(loc-V[ir],axis=1)
T=np.median(th,1)
# how far it stands out from a wide smooth surface
K=cKDTree(V); s=r.choice(len(V),60000,False); ks=cKDTree(V[s]); d,j=ks.query(V,k=140,workers=4); D=((V[s][j]-V[:,None])*N[:,None]).sum(2); w=(d<.16); h=-(D*w).sum(1)/w.sum(1).clip(1); 
c=np.where((T<.10),1.,0.); c=np.maximum(c,np.clip((h-.028)/.012,0,1)); c=c[K.query(V,k=12,workers=4)[1]].mean(1); print(np.quantile(T,[.05,.1,.2,.3,.5]),np.quantile(h,[.5,.7,.8,.9,.95])); np.savez('cord.npz',V=V,c=c.astype(np.float32),h=h,T=T)
import see
q,i=trimesh.sample.sample_surface(m,2500000,seed=0); FN=np.asarray(m.face_normals)[i]; cc=c[m.faces[i]].mean(1); out=[]
for y in(0,.8,np.pi/2,-np.pi/2,3.14):
    p=np.array([y,0,0,.12,.45,0,0]); a=see.rend(p,q,FN,700); q2=proj(p,q); n=FN@axes(p).T; ok=n[:,2]>0; o=np.nonzero(ok)[0]; o=o[np.argsort(q2[o,2])]; M=np.zeros((700,700)); x_=(q2[o,0]*700).astype(int).clip(0,699); y_=(q2[o,1]*700).astype(int).clip(0,699); M[y_,x_]=cc[o]; a=a if a.ndim==3 else np.dstack([a]*3); a=a.copy(); a[...,1:]*=(1-.8*M)[...,None]; out.append(a)
Image.fromarray((np.hstack(out).clip(0,1)*255).astype(np.uint8)).resize((2500,500)).save('/tmp/ref/cord.jpg')
