"""Painted model -> the app's figure file. python ship.py out.bin tip headsize"""
import sys,os,io,json,struct,numpy as np; from PIL import Image; from scipy.spatial import cKDTree; import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
D=np.load('thin.npz'); T=np.load('uv.npz'); k=np.c_[T['lv'],np.round(T['uv']*8192).astype(int)]; _,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); F=inv.ravel().reshape(-1,3); v=T['lv'][i]; V,N=D['V'][v].astype(float),D['N'][v].astype(float); uv=np.c_[T['uv'][i,0],1-T['uv'][i,1]]
J=np.load('join.npz'); s=float(J['s']); Vh=(V-J['t'])@J['R']/s; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); TIP,HS=float(sys.argv[2]),float(sys.argv[3]); kd=D['kind'][v]; gp=D['grp'][v]
w=ss(-.02,.26,Vh[:,1]-np.interp(Vh[:,2],[-.6,-.1,.05,.15],[-.30,-.74,-.85,-1.0]))*(np.abs(Vh[:,0])<.8)*(Vh[:,2]<1.05)*(Vh[:,2]>-1); w[(kd<0)&(Vh[:,1]<-1.05)]=0; w[gp==1]=1; w[gp==2]=0
def ro(q,a): return np.c_[q[:,0],q[:,1]*np.cos(a)+q[:,2]*np.sin(a),q[:,2]*np.cos(a)-q[:,1]*np.sin(a)]
a=np.radians(TIP)*w; pv=np.array([0,-.40,-.15])*s@J['R'].T+J['t']; V=ro(V-pv,a)+pv; N=ro(N,a); p2=np.array([0,-.60,-.14])*s@J['R'].T+J['t']; V=p2+(V-p2)*(1-(1-HS)*w)[:,None]
ft=V[(kd<0)&(V[:,1]<V[:,1].min()+.12)]; c=(ft.max(0)+ft.min(0))/2; V[:,1]-=V[kd<0,1].min(); V[:,0]-=c[0]; V[:,2]-=c[2]; V*=float(os.environ.get('TALL','.74'))/V[kd<0,1].max(); V[:,1]-=.004
np.savez('moved.npz',a=D['V'][v],b=V,k=kd); Z=2048; m=np.zeros((Z,Z),np.uint8); q=np.load('mask_skin.npy'); m[q[:,1],q[:,0]]=1; q=np.load('mask_lea.npy'); m[q[:,1],q[:,0]]=2; mat=m[(uv[:,1]*Z).astype(int).clip(0,Z-1),(uv[:,0]*Z).astype(int).clip(0,Z-1)]
mt=np.full(len(V),-.6); mt[(kd<0)&(mat==1)]=-.5; mt[(kd<0)&(mat==2)]=-.75; hd=(kd<0)&(w>.5); mt[hd&(Vh[:,2]>.05)&(Vh[:,1]<.42)&(Vh[:,1]>-.7)]=-.5; mt[(kd==1)|(kd==0)]=-.6; mt[kd==2]=-.75; mt[kd>=3]=.80
ry=RI(trimesh.Trimesh(V,F,process=False)); g_=np.random.default_rng(1).normal(size=(40,3)); g_/=np.linalg.norm(g_,axis=1,keepdims=True); oc=np.zeros(len(V)); o_=V+N*.0008
for q in g_: d_=q+N*1.02; d_/=np.linalg.norm(d_,axis=1,keepdims=True); lc,rr,_=ry.intersects_location(o_,d_,multiple_hits=False); L_=np.full(len(V),9.); L_[rr]=np.linalg.norm(lc-o_[rr],axis=1); oc+=np.exp(-L_/.035)*(L_<9)
ao=np.clip(1-.8*oc/40,.35,1); ao[hd&(kd<0)&(Vh[:,2]>.1)]=1; ao[kd>=3]=np.maximum(ao[kd>=3],.7)
b=io.BytesIO(); Image.open('sheet.png').save(b,'WEBP',quality=90,method=6); big=int(len(V)>65535); a_=lambda x,t:np.asarray(x).astype(t).tobytes(); pad=lambda x:x+b'\0'*(-len(x)%4)
d=[a_(np.round(V*1e4),'<i2'),a_(np.c_[np.round(N*127),np.round(mt*127)],'i1'),a_(np.round(uv*65535),'<u2'),a_(np.round(ao*255),'u1'),a_(F,'<u4' if big else '<u2')]
open(sys.argv[1],'wb').write(struct.pack('<4sIII',b'FIG1',len(V),len(F)*3,big)+b''.join(map(pad,d))+b.getvalue()); print(len(V),len(F),V.min(0).round(2),V.max(0).round(2),os.path.getsize(sys.argv[1])//1024,'KB')
