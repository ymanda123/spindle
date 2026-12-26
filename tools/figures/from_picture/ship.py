"""Write the finished model in the app's own figure format."""
import sys,struct,io,os,numpy as np,trimesh
from PIL import Image
from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
n,out=sys.argv[1:3]; SZ=3072; z=np.load(f'out/{n}_bake.npz'); V,N,F,uv=z['P'].astype(float),z['N'].astype(float),z['F'],z['uv']
H=float(sys.argv[3]) if len(sys.argv)>3 else .9; import json; y=-json.load(open(f'out/{n}_cam.json'))[0]; R=np.array([[np.cos(y),0,np.sin(y)],[0,1,0],[-np.sin(y),0,np.cos(y)]]); V=V@R.T; N=N@R.T   # the picture's side faces you first
V[:,[0,2]]-=(V[:,[0,2]].max(0)+V[:,[0,2]].min(0))/2; V[:,1]-=np.percentile(V[:,1],.3); V*=H/V[:,1].max(); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
r=RI(trimesh.Trimesh(V,F,process=False)); g=np.random.default_rng(3); K=64; D=g.normal(size=(K,3)); D/=np.linalg.norm(D,axis=1,keepdims=True); ao=np.zeros(len(V))
for d in D:
    q=d+N*1.02; q/=np.linalg.norm(q,axis=1,keepdims=True); o=V+N*.006; t=r.intersects_first(o,q); ao+=(t<0)*(1-.5*((q[:,1]<0)&(-o[:,1]/np.minimum(q[:,1],-1e-6)<.35)))
ao=np.clip(ao/K*1.1,.25,1); ao=ao*.75+.25   # the picture already carries some of its own shade
im=Image.open(f'out/{n}_sheet.png').resize((SZ,SZ),Image.LANCZOS); b=io.BytesIO(); im.save(b,'WEBP',quality=86,method=6)
m=np.full(len(V),-.6); a=lambda x,t:np.asarray(x).astype(t).tobytes(); pad=lambda x:x+b'\0'*(-len(x)%4); big=len(V)>65535
d=[a(np.round(V*10000),'<i2'),a(np.column_stack([np.round(N*127),np.round(m*127)]),'i1'),a(np.round(np.clip(uv,0,1)*65535),'<u2'),a(np.round(ao*255),'u1'),a(F,'<u4' if big else '<u2')]
open(out,'wb').write(struct.pack('<4sIII',b'FIG1',len(V),len(F)*3,int(big))+b''.join(map(pad,d))+b.getvalue()); print(n,len(V),len(F),V.min(0).round(2),V.max(0).round(2),os.path.getsize(out)//1024,'KB')
