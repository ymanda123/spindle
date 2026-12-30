"""Painted model -> the app's figure file. The app looks down a little, so the head tips back to meet it."""
import sys,os,io,struct,numpy as np; from PIL import Image; from scipy.spatial import cKDTree
D=np.load('thin.npz'); T=np.load('uv.npz'); k=np.c_[T['lv'],np.round(T['uv']*8192).astype(int)]; _,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); F=inv.ravel().reshape(-1,3); v=T['lv'][i]; V,N=D['V'][v].astype(float),D['N'][v].astype(float); uv=np.c_[T['uv'][i,0],1-T['uv'][i,1]]
J=np.load('join.npz'); _,j=cKDTree(J['V']).query(V,workers=4); hd=J['part'][j]; Vh=(V-J['t'])@J['R']/J['s']; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); TIP=float(sys.argv[2]) if len(sys.argv)>2 else 6.
w=ss(-.95,-.60,Vh[:,1]+.9*np.maximum(Vh[:,2],-.3))*(D['kind'][v]<8)*(1-ss(.62,.90,np.hypot(Vh[:,0],Vh[:,2]))*(Vh[:,1]<-.3)*(Vh[:,2]<.35))*(np.hypot(Vh[:,0],Vh[:,2]+.05)<1.15); 
# the shape came out too short for its width: top, hairline, brow, eye, nose, mouth and beard are set to the sheet's own spacing
YA=[-.834,-.4065,-.23,.077,.1815,.57,.985]; YB=np.r_[-.834,-.834+np.cumsum([.462,.226,.362,.110,.441,.341])]
from scipy.interpolate import PchipInterpolator as PC_
f_=PC_(np.r_[-2.,-1.4,YA,1.4],np.r_[-2.,-1.4,YB,1.4+YB[-1]-YA[-1]]); y_=Vh[:,1].clip(-2,1.4); dy=(f_(y_)-y_)*w; sl=1+(f_.derivative()(y_)-1)*w; R_=J['R']; Nh=N@R_; Nh[:,1]/=sl; Nh/=np.maximum(np.linalg.norm(Nh,axis=1,keepdims=True),1e-9); N=Nh@R_.T; V=V+dy[:,None]*J['s']*R_[:,1][None]
a=np.radians(TIP)*w; pv=np.array([0,-.35,-.12])*J['s']@J['R'].T+J['t']
def ro(q): return np.c_[q[:,0],q[:,1]*np.cos(a)+q[:,2]*np.sin(a),q[:,2]*np.cos(a)-q[:,1]*np.sin(a)]
V=ro(V-pv)+pv; N=ro(N); HS=float(sys.argv[3]) if len(sys.argv)>3 else .85; p2=np.array([0,-.55,-.10])*J['s']@J['R'].T+J['t']; V=p2+(V-p2)*(1-(1-HS)*w)[:,None]; c=(V[:,[0,2]].max(0)+V[:,[0,2]].min(0))/2; V[:,1]-=V[:,1].min(); V[:,0]-=c[0]; V[:,2]-=c[1]; V*=.80/V[:,1].max(); V[:,1]-=.006
# --- the owner's settings from the editor
import look,cv2; Lk=look.read('look.txt'); kq=D['kind'][v]; q=np.c_[Vh[:,0],Vh[:,1]+dy,Vh[:,2]]; m=(w>.999)&(kq<8); Mh=np.linalg.lstsq(np.c_[q[m],np.ones(m.sum())],V[m],rcond=None)[0]; Mt=Mh[3]; Mh=Mh[:3]
V=V+w[:,None]*(look.move(q,Lk,np.isin(kq,(0,1,3)))@Mh); up=Mh/np.linalg.norm(Mh,axis=1,keepdims=True); n_=N@up.T; a=.24*Lk['headTilt']*w; N=np.c_[n_[:,0],n_[:,1]*np.cos(a)+n_[:,2]*np.sin(a),n_[:,2]*np.cos(a)-n_[:,1]*np.sin(a)]@up
sh_=np.asarray(Image.open('sheet.png').convert('RGB')).astype(np.float32)/255; hm_=np.zeros(sh_.shape[:2],np.uint8); body_=kq[F[:,0]]<0; tr_=np.round(np.c_[uv[:,0],uv[:,1]]*len(sh_)).astype(np.int32)[F]
for t_ in tr_[body_&(w[F].min(1)>.9)]: cv2.fillConvexPoly(hm_,t_,1)
hm_=cv2.dilate(hm_,np.ones((5,5),np.uint8)); art=look.skin(sh_,hm_>0,Lk); art[-102:]=sh_[-102:]
kd=D['kind'][v].astype(int); n_b=len(V)
import jewels; V,F,N,uv,kd,art=jewels.put(V,F,N,uv,kd,art); import specs; specs.fit.off=Mt; V,F,N,uv,kd=specs.fit(V,F,N,uv,kd,q,Mh,Lk); Vh=np.r_[Vh,np.full((len(V)-n_b,3),9.)]
im0=art.astype(float); Zs=len(im0); co=im0[(uv[:,1]*Zs).astype(int).clip(0,Zs-1),(uv[:,0]*Zs).astype(int).clip(0,Zs-1)]; mt=np.full(len(V),-.6); mt[(kd==-1)&(co[:,0]>1.3*co[:,2])&(co.mean(1)>.09)]=-.6; mt[np.isin(kd,(0,1,3))]=.96; mt[np.isin(kd,(2,4,6,7))]=-.6; mt[(kd>=8)&(kd<12)]=.70; mt[kd==12]=-.82; mt[kd==13]=-.85; mt[kd==14]=-.88; mt[(kd>=20)&(kd<24)]=.97; mt[(kd==22)|(kd==25)]=.80; mt[kd==26]=-.89; mt[kd==24]=.75; ao=np.ones(len(V))
import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
ry=RI(trimesh.Trimesh(V,F[kd[F[:,0]]!=26],process=False)); g_=np.random.default_rng(1).normal(size=(56,3)); g_/=np.linalg.norm(g_,axis=1,keepdims=True); m_=np.nonzero((kd>=0)&(kd<12)|(kd>=20)&(kd<26))[0]; oc=np.zeros(len(m_)); o_=V[m_]+N[m_]*.0006
for q in g_: d_=q+N[m_]*1.02; d_/=np.linalg.norm(d_,axis=1,keepdims=True); lc,rr,_=ry.intersects_location(o_,d_,multiple_hits=False); L_=np.full(len(m_),9.); L_[rr]=np.linalg.norm(lc-o_[rr],axis=1); oc+=np.exp(-L_/.03)*(L_<9)
ao[m_]=np.clip(1-1.05*oc/56,.45,1); eb=ss(.30,.18,0) if 0 else ((np.abs(Vh[:,1]-.10)<.17)&(np.abs(Vh[:,0])<.50)&(Vh[:,2]>.3)); ao[eb]=np.maximum(ao[eb],.92); sp_=(np.arange(len(V))>=specs.fit.n0)&(kd==25); ao[sp_]=(.50+.38*N[sp_,1]+.12*N[sp_,0]).clip(.22,.95); ao[kd==26]=np.concatenate(specs.fit.edge); rw_=np.zeros(len(V),bool); rw_[:n_b]=(kd[:n_b]>=12); ao[rw_]=D['light'][v][rw_[:n_b]]; im=Image.fromarray((art*255).round().astype(np.uint8)); b=io.BytesIO(); im.save(b,'WEBP',quality=88,method=6)
big=int(len(V)>65535); a_=lambda x,t:np.asarray(x).astype(t).tobytes(); pad=lambda x:x+b'\0'*(-len(x)%4)
d=[a_(np.round(V*1e4),'<i2'),a_(np.c_[np.round(N*127),np.round(mt*127)],'i1'),a_(np.round(uv*65535),'<u2'),a_(np.round(ao*255),'u1'),a_(F,'<u4' if big else '<u2')]
open(sys.argv[1],'wb').write(struct.pack('<4sIII',b'FIG1',len(V),len(F)*3,big)+b''.join(map(pad,d))+b.getvalue()); print(len(V),len(F),V.min(0).round(2),V.max(0).round(2),os.path.getsize(sys.argv[1])//1024,'KB')
