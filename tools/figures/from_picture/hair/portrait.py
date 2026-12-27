"""Straight-on portrait of the figure's face, and the way back: edit the portrait, put it on the sheet."""
from load import *; import trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
YAW=.22; CE=np.array([0,.728,.05]); SC=9*4*640; S=2560   # px per unit = SC... 4 px for each px of the 640 px sketch
SC=6.5*640*4
Rm=trimesh.transformations.euler_matrix(0,-YAW,0)[:3,:3]
def proj(P): q=(P-CE)@Rm.T; return q[:,0]*SC+S/2, S/2-q[:,1]*SC, q[:,2]
def portrait(V,F,uv,T):
    r=RI(trimesh.Trimesh(V,F,process=False)); y,x=np.mgrid[0:S,0:S]; q=np.stack([(x.ravel()+.5-S/2)/SC,(S/2-y.ravel()-.5)/SC,np.full(S*S,1.)],-1); O=q@Rm+CE; D=np.tile(np.array([0,0,-1.])@Rm,(S*S,1))
    t=r.intersects_first(O,D); ok=t>=0; tri=V[F[t[ok]]]; n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); d=((tri[:,0]-O[ok])*n).sum(1)/((D[ok]*n).sum(1)+1e-15); P=O[ok]+D[ok]*d[:,None]; b=trimesh.triangles.points_to_barycentric(tri,P); U=(uv[F[t[ok]]]*b[...,None]).sum(1)
    im=np.zeros((S*S,3),np.float32); im[ok]=samp(T,U); dep=np.full(S*S,-9.,np.float32); dep[ok]=((P-CE)@Rm.T)[:,2]; return im.reshape(S,S,3),dep.reshape(S,S)
def back(V,N,F,uv,T,new,W,dep,n=9000000):
    """W: how much of the new portrait to use at each pixel"""
    Z=T.shape[0]; R=np.random.default_rng(0); x,y,z=proj(V); near=((x[F]>-50)&(x[F]<S+50)&(y[F]>-50)&(y[F]<S+50)).any(1); f=F[near]; f=f[(N[f].mean(1)@Rm.T)[:,2]>.02]
    ar=np.linalg.norm(np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]]),axis=1); acc=np.zeros((Z,Z,4),np.float32); hit=np.zeros((Z,Z),np.float32)
    for k in range(3):
        i=R.choice(len(f),n//3,p=ar/ar.sum()); a=R.random((len(i),2)); a=np.where(a.sum(1,keepdims=True)>1,1-a,a); b=np.c_[1-a.sum(1),a]; m=lambda q:(q[f[i]]*b[...,None]).sum(1); P,U=m(V),m(uv); x,y,z=proj(P); ok=(x>2)&(x<S-3)&(y>2)&(y<S-3); x,y,z,U=x[ok],y[ok],z[ok],U[ok]; vis=z>dep[y.astype(int),x.astype(int)]-.004; x,y,U=x[vis],y[vis],U[vis]
        g=np.c_[x/S,y/S]; c=samp(new,g); w=samp(W[...,None],g)[:,0]; px=(U*Z).astype(int).clip(0,Z-1); np.add.at(acc,(px[:,1],px[:,0]),np.c_[c*w[:,None],w]); np.add.at(hit,(px[:,1],px[:,0]),1)
    h=hit>0; print('texels',h.sum(),'dots per texel',hit[h].mean()); C=np.zeros_like(T,np.float32); C[...]=acc[...,:3]/np.maximum(acc[...,3:],1e-4); w=np.where(h,acc[...,3]/np.maximum(hit,1),0)
    from scipy import ndimage as nd; d,ix=nd.distance_transform_edt(~(h&(w>1e-3)),return_indices=True); C=C[ix[0],ix[1]]; w=np.where(h,w,np.where(d<4,w[ix[0],ix[1]],0)); return T*(1-w[...,None])+C*w[...,None]
if __name__=='__main__':
    V,N,mt,uv,ao,F,T=load('lana_before.bin'); im,dep=portrait(V,F,uv,T); np.savez('port.npz',im=im,dep=dep); Image.fromarray(im.astype(np.uint8)).save('/tmp/ref/port.png'); Image.fromarray(im.astype(np.uint8)).resize((1280,1280)).save('/tmp/ref/port_s.png')
