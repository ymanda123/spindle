"""The painted model next to the sheet's own pictures, plain light."""
import sys,numpy as np,trimesh; from PIL import Image; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
D=np.load('thin.npz'); T=np.load('uv.npz'); V,N=D['V'].astype(float),D['N'].astype(float); F=T['lv'].reshape(-1,3); U=T['uv'].reshape(-1,3,2); I=np.asarray(Image.open('sheet.png')).astype(np.float32)/255; K_=D['kind'][T['lv']].reshape(-1,3)[:,0]; F=F[K_<12]; U=U[K_<12]; m=trimesh.Trimesh(V,F,process=False); ry=RI(m)
def cam(yaw,pitch,c,w,W=600,H=600,shade=.35):
    cy,sy,cp,sp=np.cos(yaw),np.sin(yaw),np.cos(pitch),np.sin(pitch); f=np.array([sy*cp,sp,cy*cp]); r=np.array([cy,0,-sy]); u=np.cross(f,r); out=0
    for ox,oy in((.25,.25),(.75,.75)):
        x,y=np.meshgrid((np.arange(W)+ox)/W-.5,.5-(np.arange(H)+oy)/H); h=w*H/W; e=np.array(c)+f*4; tg=np.array(c)+x.reshape(-1,1)*w*r+y.reshape(-1,1)*h*u; d=tg-e; d/=np.linalg.norm(d,axis=1,keepdims=True); loc,ri,ti=ry.intersects_location(np.tile(e,(len(d),1)),d,multiple_hits=False); b=trimesh.triangles.points_to_barycentric(m.triangles[ti],loc); q=(U[ti]*b[...,None]).sum(1); n=(N[F[ti]]*b[...,None]).sum(1); n/=np.linalg.norm(n,axis=1,keepdims=True); Z=I.shape[0]; px,py=(q[:,0]*Z).astype(int).clip(0,Z-1),((1-q[:,1])*Z if 1 else 0).astype(int).clip(0,Z-1); col=I[py,px]; l=1-shade+shade*np.clip(n@(f*.8+u*.6),0,1); im=np.full((W*H,3),.12); im[ri]=col*l[:,None]; out=out+im.reshape(H,W,3)/2
    return (np.clip(out**.8,0,1)*255).astype(np.uint8)
if __name__=='__main__':
    top=V[:,1].max(); hc=(-.045,top-.19,0); A=[cam(y,.08,hc,.46,800,800) for y in(0,.75,1.57,3.14,-1.57)]; B=[cam(y,.08,(0,0,0),1.05,600,1160) for y in(0,.75,1.57,3.14,-1.57)]
    Image.fromarray(np.hstack(A)).save('/tmp/ref/vh.jpg',quality=92); Image.fromarray(np.hstack(B)).save('/tmp/ref/vb.jpg',quality=92)
