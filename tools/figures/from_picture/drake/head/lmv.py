"""Pictures and shape side by side with rulers, to read landmarks off both."""
import sys; from fit import *; import see
from PIL import ImageDraw
m=trimesh.load('../out/hd_1y.ply',process=False); V=np.asarray(m.vertices); F=m.faces; N=np.asarray(m.vertex_normals); S=960
def zr(p,S=960):   # z-buffer render, no holes
    from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
    A=axes(p); q,i=trimesh.sample.sample_surface(m,6000000,seed=0); n=np.asarray(m.face_normals)[i]@A.T; u=proj(p,q); ok=n[:,2]>0; u,n=u[ok],n[ok]; o=np.argsort(u[:,2]); im=np.zeros((S,S)); l=.15+.85*np.clip(n@np.array([-.45,.55,.7]),0,1); x=(u[:,0]*S).astype(int).clip(0,S-1); y=(u[:,1]*S).astype(int).clip(0,S-1); im[y[o],x[o]]=l[o]; return im
if __name__=='__main__':
    for k in ('front','left','right','back'):
        p=np.array([Y0[k],0,0,0,.47,0,0.]); r=zr(p); u=np.asarray(Image.open(k+'_u.png').convert('L')); g=np.zeros((S,S)); g[:u.shape[0],:u.shape[1]]=(u[:S,:S]/255.)**.5
        im=Image.fromarray((np.hstack([g,r])*255).astype(np.uint8)).convert('RGB'); d=ImageDraw.Draw(im)
        for o in(0,960):
            for v in range(0,960,60): d.line([(o+v,0),(o+v,960)],fill=(90,60,0) if v%120 else (170,110,0)); d.line([(o,v),(o+960,v)],fill=(90,60,0) if v%120 else (170,110,0)); d.text((o+v+2,2),str(v),fill=(0,255,0)); d.text((o+2,v+2),str(v),fill=(0,255,0))
        im.save(f'/tmp/ref/lm_{k}.png')
