"""Painted model -> the app's figure file. The app looks down a little, so the head tips back to meet it."""
import sys,os,io,struct,numpy as np; from PIL import Image; from scipy.spatial import cKDTree
D=np.load('thin.npz'); T=np.load('uv.npz'); k=np.c_[T['lv'],np.round(T['uv']*8192).astype(int)]; _,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); F=inv.ravel().reshape(-1,3); v=T['lv'][i]; V,N=D['V'][v].astype(float),D['N'][v].astype(float); uv=np.c_[T['uv'][i,0],1-T['uv'][i,1]]
J=np.load('join.npz'); _,j=cKDTree(J['V']).query(V,workers=4); hd=J['part'][j]; Vh=(V-J['t'])@J['R']/J['s']; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); TIP=float(sys.argv[2]) if len(sys.argv)>2 else 12.
w=ss(-.42,.0,.92*Vh[:,2]+.39*Vh[:,1])*ss(-1.,-.55,Vh[:,1]); w=np.maximum(w,hd*ss(-.45,-.2,Vh[:,1])); a=np.radians(TIP)*w; pv=np.array([0,-.35,-.12])*J['s']@J['R'].T+J['t']
def ro(q): return np.c_[q[:,0],q[:,1]*np.cos(a)+q[:,2]*np.sin(a),q[:,2]*np.cos(a)-q[:,1]*np.sin(a)]
V=ro(V-pv)+pv; N=ro(N); c=(V[:,[0,2]].max(0)+V[:,[0,2]].min(0))/2; V[:,1]-=V[:,1].min(); V[:,0]-=c[0]; V[:,2]-=c[1]; V*=.80/V[:,1].max(); V[:,1]-=.006
kd=D['kind'][v]; mt=np.full(len(V),-.6); sk=(kd==-1)&(np.arange(len(kd))>=0); im0=np.asarray(Image.open('sheet.png')).astype(float)/255; Zs=im0.shape[0]; co=im0[((uv[:,1])*Zs).astype(int).clip(0,Zs-1),(uv[:,0]*Zs).astype(int).clip(0,Zs-1)]; hr=D['h'][v]>0; mt[(kd==-1)&~hr&(co[:,0]>1.22*co[:,2])&(co.mean(1)>.07)]=-.5; gv=J['glove'][j]*(kd==-1)*(J['limb'][j]>.5); mt[gv>.5]=-.75; mt[kd>=0]=.96; mt[(kd==6)|(kd==8)|(kd==-2)]=-.75; mt[kd==9]=.9
# how open every spot of the made pieces lies, so creases and undersides go dark
import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
ry=RI(trimesh.Trimesh(V,F,process=False)); g_=np.random.default_rng(1).normal(size=(56,3)); g_/=np.linalg.norm(g_,axis=1,keepdims=True); m_=np.nonzero((kd>=0)|(kd==-2))[0]; oc=np.zeros(len(m_)); o_=V[m_]+N[m_]*.0012
for q in g_:
    d_=q+N[m_]*1.02; d_/=np.linalg.norm(d_,axis=1,keepdims=True); L_=np.full(len(m_),9.); tr,rr=ry.intersects_id(o_,d_,multiple_hits=False,return_locations=False)[:2] if False else (None,None); lc,rr,_=ry.intersects_location(o_,d_,multiple_hits=False); L_[rr]=np.linalg.norm(lc-o_[rr],axis=1); oc+=np.exp(-L_/.07)*(L_<9)
ao=np.ones(len(V)); ao[m_]=np.clip(1-1.05*oc/56,.18,1); ao[kd==4]=ao[kd==4].clip(.78); ao[kd==-2]*=.80; ao[kd==3]=.25
im=Image.open('sheet.png'); b=io.BytesIO(); im.save(b,'WEBP',quality=88,method=6)
big=int(len(V)>65535); a_=lambda x,t:np.asarray(x).astype(t).tobytes(); pad=lambda x:x+b'\0'*(-len(x)%4)
d=[a_(np.round(V*1e4),'<i2'),a_(np.c_[np.round(N*127),np.round(mt*127)],'i1'),a_(np.round(uv*65535),'<u2'),a_(np.round(ao*255),'u1'),a_(F,'<u4' if big else '<u2')]
open(sys.argv[1],'wb').write(struct.pack('<4sIII',b'FIG1',len(V),len(F)*3,big)+b''.join(map(pad,d))+b.getvalue()); print(len(V),len(F),V.min(0).round(2),V.max(0).round(2),os.path.getsize(sys.argv[1])//1024,'KB')
