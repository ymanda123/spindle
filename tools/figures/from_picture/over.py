"""Render the shape from the picture's camera and lay it beside the picture to see how well they line up."""
import sys,json,numpy as np,trimesh,cv2
from PIL import Image
from paint import maps,AZ,EL,frame,norm
from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
def rot(p):
    E=trimesh.transformations.euler_matrix; return E(0,0,p[2])[:3,:3]@E(p[1],0,0)[:3,:3]@E(0,-p[0],0)[:3,:3]
def shoot(m,r,p,S=1024):
    R=rot(p); k,s,tx,ty=p[3:]; g=(np.arange(S)+.5)/S; X,Y=np.meshgrid((g-.5-tx)/s,-(g-.5-ty)/s); P=np.stack([X,Y,0*X],-1).reshape(-1,3); O=np.array([0,0,1/k]); D=P-O; D/=np.linalg.norm(D,axis=1,keepdims=True)
    D=D@R; O=np.tile(O@R,(len(D),1)); return O,D,r.intersects_first(O,D)
def hit(m,O,D,t):
    h=t>=0; T=m.triangles[t[h]]; n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); d=((T[:,0]-O[h])*n).sum(1)/(n*D[h]).sum(1); p=O[h]+D[h]*d[:,None]; b=trimesh.triangles.points_to_barycentric(T,p); N=(m.vertex_normals[m.faces[t[h]]]*b[...,None]).sum(1); return h,p,N/np.linalg.norm(N,axis=1,keepdims=True)
if __name__=='__main__':
    n=sys.argv[1]; S=1024; m=trimesh.load(f'out/{n}_1234.ply',process=False); r=RI(m); p=json.load(open(f'out/{n}_cam.json')); O,D,t=shoot(m,r,p,S); h,P,N=hit(m,O,D,t); l=np.clip(N@(np.array([-.4,.5,.75])@rot(p)),0,1); g=np.zeros(S*S); g[h]=40+200*l; g=g.reshape(S,S).astype(np.uint8)
    a=np.asarray(Image.open(f'{n}_in.png').convert('RGBA')); pic=(a[...,:3]*(a[...,3:]/255.)).astype(np.uint8); G=np.dstack([g]*3); e=cv2.Canny(g,60,140); mix=pic.copy(); mix[e>0]=(0,255,0)
    Image.fromarray(np.hstack([pic,G,mix])).save(f'over_{n}.jpg',quality=88)
