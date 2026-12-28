import trimesh,numpy as np; from scipy.spatial import cKDTree; from fit import *
b=trimesh.load('out/wy_1_256.ply',process=False); h=trimesh.load('out/hd_1.ply',process=False); print(h.bounds.round(2).tolist())
bs=trimesh.sample.sample_surface(b,200000,seed=0)[0]; bs=bs[bs[:,1]>.42]; hs0=trimesh.sample.sample_surface(h,30000,seed=0)[0]; hs=hs0[hs0[:,1]>h.bounds[0,1]+.12]; K=cKDTree(bs); best=None
s0=.53/np.ptp(h.bounds[:,1])
for yaw in(-.3,-.15,0,.15,.3):
    R=E(0,yaw,0)[:3,:3]; s=s0; t=np.array([0,1.0,0])-s*R@np.array([0,h.bounds[1,1],0]); 
    for it in range(80):
        q=s*hs@R.T+t; d,i=K.query(q,workers=4); k=d<np.quantile(d,.85); A,B=hs[k],bs[i[k]]; a,c=A.mean(0),B.mean(0); U,D,Vt=np.linalg.svd((B-c).T@(A-a)); S=np.diag([1,1,np.sign(np.linalg.det(U@Vt))]); R=U@S@Vt; s=(D*np.diag(S)).sum()/((A-a)**2).sum(); t=c-s*R@a
    e=np.sort(d)[:int(.85*len(d))].mean(); print(yaw,round(e,4),round(s,3),'yaw',round(np.arctan2(R[0,2],R[2,2]),3),t.round(3)); 
    if best is None or e<best[0]: best=(e,R,s,t)
np.savez('icp.npz',R=best[1],s=best[2],t=best[3])
import see
p=np.array(json.load(open('cams.json'))['front']); V=best[2]*np.asarray(h.vertices)@best[1].T+best[3]; m=trimesh.Trimesh(V,h.faces,process=False); q,f=trimesh.sample.sample_surface(m,2500000,seed=0); N=np.asarray(m.face_normals)[f]
q2,f2=trimesh.sample.sample_surface(b,1500000,seed=0); r=see.rend(p,q,N); r2=see.rend(p,q2,np.asarray(b.face_normals)[f2]); g=lit('front'); z=lambda x:cv2.resize(np.clip(x[0:270,80:400],0,1).astype(np.float32),None,fx=3,fy=3)
Image.fromarray((np.hstack([z(g),z(r),z((g+r)/2),z(r2)])*255).astype(np.uint8)).save('icp.jpg')
