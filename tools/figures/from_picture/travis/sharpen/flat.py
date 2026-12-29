"""The chain the shape model made was a lumpy band with no skin under it. It is cut out, and a smooth collar of skin is drawn from the neck to the shoulders and chest. chains.py puts real links on it."""
import numpy as np,trimesh; from scipy.ndimage import gaussian_filter1d as g1, median_filter as mf; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
m=trimesh.load('out/full_chain.ply',process=False); J=dict(np.load('join_chain.npz')); R,s,t=J['R'],float(J['s']),J['t']; hd=J['part']>.5; F=np.asarray(m.faces); toH=lambda X:(X-t)@R/s; toX=lambda H:s*H@R.T+t
HC=toH(np.asarray(m.vertices)+J['back']); hm=trimesh.load('out/hd_1.ply',process=False); HV=np.asarray(hm.vertices); HF=np.asarray(hm.faces); bd=trimesh.load('out/bd_2.ply',process=False); BV=toH(np.asarray(bd.vertices)); BF=np.asarray(bd.faces)
n=np.array([0,.787,.617]); n/=np.linalg.norm(n); O=np.array([0,-.555,-.14]); ex=np.array([1.,0,0]); ey=np.cross(n,ex)   # ring frame: ey points to the back or front
if ey[2]<0: ey=-ey
def cyl(P): q=P-O; x,y=q@ex,q@ey; return np.arctan2(x,y),np.hypot(x,y),q@n
K=360; ps=np.linspace(-np.pi,np.pi,K,endpoint=False); D=np.outer(np.sin(ps),ex)+np.outer(np.cos(ps),ey); wr=lambda v,sg:np.stack([g1(mf(v[...,None],(9,1),mode='wrap')[:,0],sg,mode='wrap')],1)[:,0]
c=np.load('chain_idx.npy'); q=HC[c]; q=q[(np.abs(q[:,2])<.75)&~((q[:,1]>-.34)&(q[:,2]>.3))&~((q[:,1]>-.42)&(q[:,2]<-.24)&(np.abs(q[:,0])>.42))]; a,rh,h=cyl(q); rc=np.full(K,np.nan); hc=rc.copy(); r_in=rc.copy()
for i,p in enumerate(ps):
    k=np.abs((a-p+np.pi)%(2*np.pi)-np.pi)<.07
    if k.sum()>25: rc[i],hc[i],r_in[i]=np.median(rh[k]),np.median(h[k]),np.quantile(rh[k],.05)
def fill(v): b=np.isnan(v); x=np.arange(-K,2*K); vv=np.tile(v,3); g=~np.isnan(vv); return np.interp(np.arange(K),x[g],vv[g])
print('seen',(~np.isnan(rc)).mean()); rc,hc=wr(fill(rc),6),wr(fill(hc),6)
rayH,rayB=RI(trimesh.Trimesh(HV,HF,process=False)),RI(trimesh.Trimesh(BV,BF,process=False))
def neck(hh):
    o=O+np.outer(hh,n); loc,ri,_=rayH.intersects_location(o,D,multiple_hits=False); v=np.full(K,np.nan); v[ri]=np.linalg.norm(loc-o[ri],axis=1); v[v>.62]=np.nan; return wr(fill(v),5)
def shoulder(ro):
    o=O+D*ro[:,None]+n*.16; loc,ri,_=rayB.intersects_location(o,np.repeat(-n[None],K,0),multiple_hits=False); v=np.full(K,np.nan); v[ri]=.16-np.linalg.norm(loc-o[ri],axis=1); v[v<-.6]=np.nan; return wr(fill(v),5)
h1=hc+.085; r1=neck(h1); r1u=neck(h1+.05); r2=np.maximum(rc+.10,r1+.12); r2=wr(r2,8); s2=shoulder(r2); s2u=shoulder(r2+.05)
for i in range(0,K,30): print(int(np.degrees(ps[i])),'chain r %.2f h %.2f | neck r %.2f at %.2f | shoulder h %.2f at r %.2f'%(rc[i],hc[i],r1[i],h1[i],s2[i],r2[i]))
pt=lambda r_,h_:O+D*r_[:,None]+np.outer(h_,n)
A0,B0=pt(r1-.004,h1+.012),pt(r2+.02,s2-.010); L=np.linalg.norm(B0-A0,axis=1)[:,None]; un=lambda v:v/np.linalg.norm(v,axis=1,keepdims=True); T0=un(pt(r1,h1)-pt(r1u,h1+.05))*L*1.1; T1=un(pt(r2+.05,s2u)-pt(r2,s2))*L*1.1
rows=22; S=[]
for u in np.linspace(0,1,rows): S.append((2*u**3-3*u**2+1)*A0+(u**3-2*u**2+u)*T0+(-2*u**3+3*u**2)*B0+(u**3-u**2)*T1)
S=np.array(S); SV=S.reshape(-1,3); i=np.arange(rows*K).reshape(rows,K); j=np.roll(i,-1,1); SF=np.r_[np.c_[i[:-1].ravel(),i[1:].ravel(),j[1:].ravel()],np.c_[i[:-1].ravel(),j[1:].ravel(),j[:-1].ravel()]]; sm=trimesh.Trimesh(SV,SF,process=False)
if ((sm.face_normals)*(sm.triangles_center-O-n*-.3)).sum(1).mean()<0: SF=SF[:,::-1]
at=lambda v,a:np.interp((a+np.pi)/(2*np.pi)*K,np.arange(K+1),np.r_[v,v[0]])
a,rh,h=cyl(HV); kh=(h>at(h1,a)-.02)|((rh>at(r1,a)+.16)&(h>at(hc,a)+.03)&(np.abs(HV[:,0])>.3)); HF2=HF[kh[HF].all(1)]
a,rh,h=cyl(BV); kb=~((rh<at(r2,a)-.05-.10*np.clip((np.abs(a)-2.0)/.4,0,1))&(h>-.32)|(h>.17)&(rh<1.3)|(h>at(s2,a)+.12)&(rh<at(r2,a)+.22)); BF2=BF[kb[BF].all(1)]
V=np.r_[toX(BV),toX(HV),toX(SV)]; F=np.r_[BF2,HF2+len(BV),SF+len(BV)+len(HV)]; part=np.r_[np.zeros(len(BV)),np.ones(len(HV)),np.ones(len(SV))]; zone=np.r_[np.zeros(len(BV)+len(HV)),np.ones(len(SV))]
cc=trimesh.graph.connected_component_labels(trimesh.Trimesh(V,F,process=False).face_adjacency,node_count=len(F)); nn=np.bincount(cc); print('pieces',np.sort(nn)[::-1][:9]); F=F[nn[cc]>1000]; u=np.unique(F); mp=np.full(len(V),-1); mp[u]=np.arange(len(u)); V,F,part,zone=V[u],mp[F],part[u],zone[u]
trimesh.Trimesh(V,F,process=False).export('out/full.ply'); np.savez('join.npz',R=R,s=s,t=t,back=V*0,part=part,V=V,zone=zone); np.savez('ring.npz',ps=ps,rc=rc,hc=hc,r1=r1,h1=h1,r2=r2,s2=s2,O=O,n=n,ex=ex,ey=ey,S=S)
