"""Tangled laces under the knees and the old chain marks on the neck are smoothed away."""
import numpy as np,trimesh,scipy.sparse as sp; from scipy import ndimage as nd; from scipy.spatial import cKDTree; from skimage import measure; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
D=np.load('full0.npz'); V,F=D['V'].astype(float),D['F']; J=np.load('join.npz'); e=np.r_[F[:,:2],F[:,1:],F[:,[2,0]]]; n=len(V); A=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)).tocsr(); A=((A+A.T)>0).astype(float); A=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
f=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); ry=RI(trimesh.Trimesh(V,F,process=False))
def lap(w,k):
    global V
    for _ in range(k): V=V+w[:,None]*.6*(A@V-V)
for s in(-1,1):
    h=.006; B=V[(V[:,0]*s>.15)&(V[:,1]<-.28)&(V[:,1]>-.72)&(V[:,2]>-.1)]; lo,hi=B.min(0)-.03,B.max(0)+.03; g=[np.arange(lo[i],hi[i],h) for i in range(3)]; G=np.stack(np.meshgrid(*g,indexing='ij'),-1); I=ry.contains_points(G.reshape(-1,3)).reshape(G.shape[:3]); d=nd.distance_transform_edt(I); O=nd.distance_transform_edt(~(d>6.5))<6.5; O&=I; q=nd.gaussian_filter(O.astype(np.float32),1.6); P,Fa,_,_=measure.marching_cubes(q,.5); P=lo+P*h; sf=trimesh.sample.sample_surface(trimesh.Trimesh(P,Fa,process=False),400000,seed=0)[0]
    w=f(-.68,-.63,V[:,1])*f(-.32,-.37,V[:,1])*f(.05,.15,V[:,2])*(V[:,0]*s>.15); i=np.nonzero(w>0)[0]; dd,j=cKDTree(sf).query(V[i],workers=4); V[i]+=(sf[j]-V[i])*w[i,None]*f(.003,.012,dd)[:,None]; lap(w*.9,25); print(s,(dd>.012).sum())
w2=f(.42,.50,V[:,1])*f(.05,.13,V[:,2])*f(.17,.09,np.abs(V[:,0]+.01))*(J['w']<.02)
u_,c_=np.unique(np.sort(e,1),axis=0,return_counts=True); rim=np.unique(u_[c_==1]); w2=w2*f(.012,.04,cKDTree(V[rim]).query(V,workers=4)[0]) if len(rim) else w2; print('open rim',len(rim)); lap(w2,35)
np.savez('full.npz',V=V,F=F); trimesh.Trimesh(V,F,process=False).export('out/full.ply')
