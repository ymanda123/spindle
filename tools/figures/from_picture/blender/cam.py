"""Shared: the picture's camera, and dots over the model."""
import os; WK=os.path.join(os.path.abspath(os.environ.get('WORK','work')),'')
import sys; from load import *; import trimesh
E=trimesh.transformations.euler_matrix; RT=np.load(WK+'base.npz')['R']
def axes(p): return (E(0,0,p[2])[:3,:3]@E(p[1],0,0)[:3,:3]@E(0,-p[0],0)[:3,:3])
def proj(p,V): q=V@axes(p).T; w=1/(1-p[3]*q[:,2]); return np.stack([.5+p[4]*q[:,0]*w+p[5],.5-p[4]*q[:,1]*w+p[6],q[:,2]],1)
def dots(n=3000000,f=WK+'baked.npz'):
    D=np.load(f); V=D['V']@RT; N=D['N']@RT; F=D['lv'].reshape(-1,3); U=D['uv'][D['ll']].reshape(-1,3,2); r=np.random.default_rng(0); ar=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1); i=r.choice(len(F),n,p=ar/ar.sum()); a=r.random((n,2)); a=np.where(a.sum(1,keepdims=True)>1,1-a,a); b=np.c_[1-a.sum(1),a][...,None]
    u=(U[i]*b).sum(1); S=D['sheet']; Z=len(S); c=S[((1-u[:,1])*Z).astype(int).clip(0,Z-1),(u[:,0]*Z).astype(int).clip(0,Z-1)].astype(np.float32); return (V[F[i]]*b).sum(1),(N[F[i]]*b).sum(1),c,D['mat'][i],u
def draw(p,X,vals,S=1024):          # nearest dot wins; holes closed from neighbours
    q=proj(p,X); x=(q[:,0]*S).astype(int); y=(q[:,1]*S).astype(int); ok=(x>=0)&(x<S)&(y>=0)&(y<S); o=np.argsort(q[ok,2]); idx=np.full((S,S),-1); I=np.nonzero(ok)[0][o]; idx[y[ok][o],x[ok][o]]=I; m=cv2.morphologyEx((idx>=0).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5)))
    from scipy import ndimage as nd; j=nd.distance_transform_edt(idx<0,return_distances=False,return_indices=True); idx=np.where(m>0,idx[j[0],j[1]],-1); return m,idx,[np.where((m>0)[...,None] if v.ndim>1 else m>0,v[idx],0) for v in vals]
def pic(): a=cv2.imread(WK+'ye_in.png',-1); return a[...,2::-1].copy(),(a[...,3]>127).astype(np.uint8)
