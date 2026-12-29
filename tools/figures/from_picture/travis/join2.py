"""The finer waist and hands take the place of the coarse ones, eased into the body above and below."""
import sys; sys.path.insert(0,'/tmp/tr/body'); from fit import *; import see; from scipy.spatial import cKDTree
J=dict(np.load('join1.npz')); m=trimesh.load('out/full1.ply',process=False); bv=np.asarray(m.vertices); bn=np.asarray(m.vertex_normals); H=trimesh.load('out/wd_1.ply',process=False); hv=np.asarray(H.vertices); hb=H.bounds; r=np.random.default_rng(0); YT,YB=1-2*.358,1-2*.625; print('crop spans',round(YT,3),round(YB,3),'waist piece',hb.round(2).tolist())
hs0=trimesh.sample.sample_surface(H,60000,seed=0)[0]; hs=hs0[(hs0[:,1]>hb[0,1]+.12)&(hs0[:,1]<hb[1,1]-.12)]; bs=trimesh.sample.sample_surface(m,400000,seed=0)[0]; bs=bs[(bs[:,1]<YT+.06)&(bs[:,1]>YB-.06)]; K=cKDTree(bs); s0=(YT-YB)/np.ptp(hb[:,1]); best=None
for yaw in(-.25,0,.25):
    R=E(0,yaw,0)[:3,:3]; s=s0; t=np.array([(bs[:,0].min()+bs[:,0].max())/2,(YT+YB)/2,(bs[:,2].min()+bs[:,2].max())/2])-s*R@hb.mean(0)
    for it in range(80):
        q=s*hs@R.T+t; d,i=K.query(q,workers=4); k=d<np.quantile(d,.85); A,B=hs[k],bs[i[k]]; a,c=A.mean(0),B.mean(0); U,D,Vt=np.linalg.svd((B-c).T@(A-a)/len(A)); S=np.diag([1,1,np.sign(np.linalg.det(U@Vt))]); R=U@S@Vt; s=np.clip((D*np.diag(S)).sum()/((A-a)**2).sum()*len(A),s0*.9,s0*1.12); t=c-s*R@a
    e=np.sort(d)[:int(.85*len(d))].mean(); print(yaw,round(e,4),round(s/s0,3))
    if best is None or e<best[0]: best=(e,R,s,t)
e,R,s,t=best; V=s*hv@R.T+t; o=V.copy(); T1,B1=.15,-.165; ea=.055; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
w=np.maximum(ss(T1-ea,T1,V[:,1]),ss(B1+ea,B1,V[:,1])); i=np.nonzero((w>0)&(V[:,1]<T1+.03)&(V[:,1]>B1-.03))[0]; K=cKDTree(bv)
for sg in(.05,.03,.018,.011,.011):
    hn=np.asarray(trimesh.Trimesh(V,H.faces,process=False).vertex_normals); q=r.choice(i,min(30000,len(i)),False); d,j=K.query(V[q],k=6,workers=4); D=bv[j].mean(1)-V[q]; D=hn[q]*(D*hn[q]).sum(1,keepdims=True) if sg<.045 else D; ok=((bn[j[:,0]]*hn[q]).sum(1)>.5)&(d[:,0]<.07); q,D=q[ok],D[ok]; tt=cKDTree(V[q]); d,k=tt.query(V[i],k=60,workers=4); g=np.exp(-(d/sg)**2)+1e-9; V[i]+=(D[k]*g[...,None]).sum(1)/g.sum(1)[:,None]*w[i,None]; print(sg,'gap',np.linalg.norm(D,axis=1).mean().round(4))
h=H.faces[((V[:,1]<T1)&(V[:,1]>B1))[H.faces].all(1)]; b=m.faces[((bv[:,1]>T1-.010)|(bv[:,1]<B1+.010))[m.faces].all(1)]
M=trimesh.Trimesh(np.r_[bv,V],np.r_[b,h+len(bv)],process=False); cc=trimesh.graph.connected_component_labels(M.face_adjacency,node_count=len(M.faces)); n=np.bincount(cc); M.update_faces(n[cc]>800); u=np.unique(M.faces); mp_=np.full(len(M.vertices),-1); mp_[u]=np.arange(len(u)); m2=trimesh.Trimesh(M.vertices[u],mp_[M.faces],process=False); m2.export('out/full.ply')
J['back']=np.r_[J['back'],o-V][u]; J['part']=np.r_[J['part'],np.full(len(V),2.)][u]; J['jw']=np.r_[J['jw'],np.zeros(len(V))][u]; J['V']=M.vertices[u]; J.update(R2=R,s2=s,t2=t,T1=T1,B1=B1); np.savez('join.npz',**J); print(len(b),len(h))
import subprocess; subprocess.run([sys.executable,'shot4.py'])
q,i=trimesh.sample.sample_surface(m2,6000000,seed=0); k=(q[:,1]>-.25)&(q[:,1]<.3); q,N=q[k],np.asarray(m2.face_normals)[i[k]]
Image.fromarray((np.hstack([see.rend(np.array([y,.1,0,.15,1.25,0,0]),q,N,900) for y in(0,.8,np.pi/2,np.pi,-.8)])*255).astype(np.uint8)).resize((2500,500),1).save('/tmp/ref/jw.jpg')
