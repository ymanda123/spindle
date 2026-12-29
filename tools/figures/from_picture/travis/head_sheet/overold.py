"""New head over the earlier head, from the two pictures both were painted with."""
import sys,types,numpy as np,json,cv2,trimesh; sys.path.insert(0,'/tmp/ty/body'); from fit import *; from scipy.spatial import cKDTree
r=np.random.default_rng(0); S=960
def pic(d,ply,k,n=1500000):
    m=trimesh.load(ply,process=False); p=np.array(json.load(open(d+'/cams.json'))[k]); q,i=trimesh.sample.sample_surface(m,n,seed=1); e=np.asarray(m.face_normals)[i]@axes(p).T; u=proj(p,q); x,y=u[:,0]*S,u[:,1]*S; xi,yi=x.astype(int).clip(0,S-1),y.astype(int).clip(0,S-1); zb=np.full((S,S),-9.); np.maximum.at(zb,(yi,xi),u[:,2]); zb=cv2.dilate(zb,np.ones((3,3))); ok=(e[:,2]>.35)&(u[:,2]>zb[yi,xi]-.02); f=np.load(d+'/flow.npz')[k].astype(float)[yi,xi]; return q[ok],(np.c_[x,y]+f)[ok]
A,B=[],[]
for k,w in(('front',12000),('back',5000)):
    a,ua=pic('head','out/hd_1.ply',k); b,ub=pic('/tmp/tx/head','/tmp/tx/out/hd_1.ply',k); d,j=cKDTree(ub).query(ua,workers=4); g=np.nonzero(d<1.5)[0]; g=r.choice(g,min(w,len(g)),False); g=g[np.abs(a[g][:,0])<.45]; A.append(a[g]); B.append(b[j[g]]); print(k,len(g))
A,B=np.concatenate(A),np.concatenate(B); w=np.ones(len(A))
for it in range(60):
    w/=w.sum(); a,b=(A*w[:,None]).sum(0),(B*w[:,None]).sum(0); U,D,Vt=np.linalg.svd(((B-b)*w[:,None]).T@(A-a)); Q=np.diag([1,1,np.sign(np.linalg.det(U@Vt))]); R=U@Q@Vt; s=(D*np.diag(Q)).sum()/(((A-a)**2).sum(1)*w).sum(); t=b-s*R@a; e=np.linalg.norm(s*A@R.T+t-B,axis=1); w=1/(1+(e/max(np.median(e),.02))**2)**2
print('scale',s,'err',np.median(e),'turn',np.degrees([np.arctan2(R[0,2],R[2,2]),np.arcsin(-R[1,2]),np.arctan2(R[1,0],R[1,1])]).round(1),t.round(3)); np.savez('over.npz',R=R,s=s,t=t)
