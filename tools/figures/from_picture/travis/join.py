"""The close-up head set onto the new body; remembers where every head spot came from, so its own pictures still fit."""
import sys; sys.path.insert(0,'/tmp/tr/body'); from fit import *; import see
H=trimesh.load('out/hd_1.ply',process=False); B0=trimesh.load('out/bd_1.ply',process=False); r=np.random.default_rng(0)
from scipy.spatial import cKDTree
hv=np.asarray(H.vertices); bv=np.asarray(B0.vertices); hb=H.bounds; print('head',hb.round(2).tolist(),'body',B0.bounds.round(2).tolist())
# the shape grew a lump of hair low on the back that no picture shows: the back is laid smooth there
xm=np.median(bv[(bv[:,1]>.2)&(bv[:,1]<.5),0]); n0=np.asarray(B0.vertex_normals); rg=(n0[:,2]<-.1)&(bv[:,1]>.2)&(bv[:,1]<.72)&(np.abs(bv[:,0]-xm)<.2)&(bv[:,2]<np.median(bv[bv[:,1]>.2,2])); A_=lambda q:np.stack([((q[:,0]-xm)/.2)**i*((q[:,1]-.45)/.25)**j for i in range(5) for j in range(4)],1); ii=np.nonzero(rg)[0]; ww_=np.ones(len(ii))
for it in range(25):
    c_,*_=np.linalg.lstsq(A_(bv[ii])*ww_[:,None],bv[ii,2]*ww_,rcond=None); rs=bv[ii,2]-A_(bv[ii])@c_; ww_=np.where(rs<0,np.exp(-(rs/.006)**2),np.exp(-(rs/.02)**2))+1e-3
al=np.zeros(0,int)
B0=trimesh.Trimesh(bv,B0.faces,process=False)
bs=trimesh.sample.sample_surface(B0,300000,seed=0)[0]; top=bs[:,1].max(); bs=bs[bs[:,1]>top-.42]; hs0=trimesh.sample.sample_surface(H,60000,seed=0)[0]; hs=hs0[hs0[:,1]>hb[0,1]+.25]; K=cKDTree(bs); best=None; s0=.40/np.ptp(hb[:,1])
for yaw in(-.25,0,.25,.45):
    R=E(0,yaw,0)[:3,:3]; s=s0; t=np.array([np.median(bs[bs[:,1]>top-.1,0]),top,np.median(bs[bs[:,1]>top-.1,2])])-s*R@np.array([0,hb[1,1],0])
    for it in range(70):
        q=s*hs@R.T+t; d,i=K.query(q,workers=4); k=d<np.quantile(d,.8); A,B=hs[k],bs[i[k]]; a,c=A.mean(0),B.mean(0); U,D,Vt=np.linalg.svd((B-c).T@(A-a)/len(A)); S=np.diag([1,1,np.sign(np.linalg.det(U@Vt))]); R=U@S@Vt; s=np.clip((D*np.diag(S)).sum()/((A-a)**2).sum()*len(A),s0*.88,s0*1.15); t=c-s*R@a
    e=np.sort(d)[:int(.8*len(d))].mean(); print(yaw,round(e,4),'scale',round(s/s0,3),'turn',np.degrees([np.arctan2(R[0,2],R[2,2]),np.arcsin(-R[1,2]),np.arctan2(R[1,0],R[1,1])]).round(1))
    if best is None or e<best[0]: best=(e,R,s,t)
e,R,s,t=best; V=s*hv@R.T+t; o=V.copy(); lo=V[:,1].min()+float(sys.argv[1]) if len(sys.argv)>1 else V[:,1].min()+.045; hi=lo+.10; print('cut at',round(lo,3))
jw=np.load('mouth.npz')['jw']; assert len(jw)==len(V); w=(1-np.clip((V[:,1]-lo)/(hi-lo),0,1))*(1-np.clip(jw*1.5,0,1)); w=w*w*(3-2*w); i=np.nonzero(w>0)[0]; K=cKDTree(bv); bn=np.asarray(B0.vertex_normals)
for sg in(.06,.035,.02,.012,.012):
    hn=np.asarray(trimesh.Trimesh(V,H.faces,process=False).vertex_normals); q=r.choice(i,min(30000,len(i)),False); d,j=K.query(V[q],k=6,workers=4); D=bv[j].mean(1)-V[q]; D=hn[q]*(D*hn[q]).sum(1,keepdims=True) if sg<.05 else D; ok=((bn[j[:,0]]*hn[q]).sum(1)>.5)&(d[:,0]<.09); q,D=q[ok],D[ok]; tt=cKDTree(V[q]); d,k=tt.query(V[i],k=80,workers=4); g=np.exp(-(d/sg)**2)+1e-9; F_=(D[k]*g[...,None]).sum(1)/g.sum(1)[:,None]; print(sg,'gap',np.linalg.norm(D,axis=1).mean().round(4)); V[i]+=F_*w[i,None]
# the shoulders are the body's own; only neck, chains, head and braids come from the close-up head
xc=np.median(V[V[:,1]>lo+.2,0]); dv,jv=cKDTree(bv).query(V,workers=4); bn=np.asarray(B0.vertex_normals); hn=np.asarray(trimesh.Trimesh(V,H.faces,process=False).vertex_normals); LX=.105
drop=(np.abs(V[:,0]-xc)>LX)&(V[:,1]<.72)&(dv<.05)&((hn*bn[jv]).sum(1)>-.1); hk_=((V[:,1]>lo)|(jw>.3))&~(drop&(jw<.3)); h=H.faces[hk_[H.faces].all(1)]
kb=(bv[:,1]<lo+.012)|((np.abs(bv[:,0]-xc)>LX-.012)&(bv[:,1]<.72)); b=B0.faces[kb[B0.faces].all(1)]
m=trimesh.Trimesh(np.r_[bv,V],np.r_[b,h+len(bv)],process=False); sr=np.r_[np.zeros((len(bv),3)),o-V]; part=np.r_[np.zeros(len(bv)),np.ones(len(V))]
cc=trimesh.graph.connected_component_labels(m.face_adjacency,node_count=len(m.faces)); n=np.bincount(cc); m.update_faces(n[cc]>1500); u=np.unique(m.faces); mp_=np.full(len(m.vertices),-1); mp_[u]=np.arange(len(u)); m2=trimesh.Trimesh(m.vertices[u],mp_[m.faces],process=False); m2.export('out/full.ply'); np.savez('join.npz',R=R,s=s,t=t,back=sr[u],part=part[u],V=m.vertices[u],lo=lo,jw=np.r_[np.zeros(len(bv)),jw][u]); print(len(b),len(h))
import subprocess; subprocess.run([sys.executable,'shot4.py'])
