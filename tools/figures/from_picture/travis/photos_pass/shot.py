"""Look at the model from any side with its own picture on it. Head space or body space."""
import numpy as np,trimesh,sys; from PIL import Image; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
class Scene:
    def __init__(s,clay=False,noglass=False,head=True):
        D=np.load('thin.npz'); T=np.load('uv.npz'); J=np.load('join.npz'); s.V=D['V'].astype(float); s.N=D['N'].astype(float); s.F=D['F']; s.uv=T['uv'].reshape(-1,3,2); s.kd=D['kind']; s.im=np.asarray(Image.open('sheet.png')).astype(float)/255
        s.R,s.s,s.t=J['R'],float(J['s']),J['t']; s.clay=clay
        if head: s.V=(s.V-s.t)@s.R/s.s; s.N=s.N@s.R
        k=np.ones(len(s.F),bool)
        if noglass: k&=~np.isin(s.kd[s.F[:,0]],(2,3))
        s.f=np.nonzero(k)[0]; s.ry=RI(trimesh.Trimesh(s.V,s.F[k],process=False))
    def cam(s,yaw,pitch,c,w,W,H,dist=6.,roll=0,light=(.25,.5,.83)):
        a,b=np.cos(yaw),np.sin(yaw); d=np.array([b*np.cos(pitch),np.sin(pitch),a*np.cos(pitch)]); r=np.array([a,0,-b]); u=np.cross(d,r); cr,sr=np.cos(roll),np.sin(roll); r,u=r*cr+u*sr,u*cr-r*sr; eye=np.array(c)+d*dist
        x,y=np.meshgrid((np.arange(W)+.5)/W-.5,.5*H/W-(np.arange(H)+.5)/W); P=np.array(c)+x.ravel()[:,None]*w*r+y.ravel()[:,None]*w*u; dr=P-eye; dr/=np.linalg.norm(dr,axis=1,keepdims=True); tri,ri,loc=s.ry.intersects_id(np.repeat(eye[None],len(dr),0),dr,multiple_hits=False,return_locations=True)
        out=np.zeros((W*H,3))+.06; F=s.F[s.f[tri]]; t=s.V[F]; e1,e2,q=t[:,1]-t[:,0],t[:,2]-t[:,0],loc-t[:,0]; d00,d01,d11,d20,d21=[(p*o).sum(1) for p,o in((e1,e1),(e1,e2),(e2,e2),(q,e1),(q,e2))]; dn=d00*d11-d01*d01+1e-20; v=(d11*d20-d01*d21)/dn; z=(d00*d21-d01*d20)/dn; B=np.stack([1-v-z,v,z],1); n=(s.N[F]*B[...,None]).sum(1); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; L=np.array(light); L=L[0]*r+L[1]*u+L[2]*d; L/=np.linalg.norm(L); sh=.35+.65*np.clip(n@L,0,1)
        uv=(s.uv[s.f[tri]]*B[...,None]).sum(1); Z=s.im.shape[0]; col=s.im[((1-uv[:,1])*Z).astype(int).clip(0,Z-1),(uv[:,0]*Z).astype(int).clip(0,Z-1)]
        if s.clay: col=np.where((s.kd[F[:,0]]>=0)[:,None],.95,.8)
        out[ri]=col*(sh if s.clay else .75+.3*np.clip(n@L,0,1))[:,None]; return (out.reshape(H,W,3).clip(0,1)*255).astype(np.uint8)
