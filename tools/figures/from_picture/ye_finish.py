"""Finishing for the Kanye West figure: one even black cloth all round, a clean face covering, crisp white letters. ye_finish.py <in.bin> <out.bin>"""
import sys; sys.path[:0]=[__import__('os').path.join(__import__('os').path.dirname(__file__),'hair')]
from load import *; from scipy.spatial import cKDTree; import trimesh,os
from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
V,N,mt,uv,ao,F,T=load(sys.argv[1]); R=np.random.default_rng(2); Z=T.shape[0]; H=V[:,1].max()
top=V[:,1]>H*.80; hx,hz=np.median(V[top][:,0]),np.median(V[top][:,2]); rad=np.hypot(V[:,0]-hx,V[:,2]-hz); print('head',hx.round(3),hz.round(3),H)
# --- the covering lies smooth over the lower face: no step where the shape guessed a second mask
m=trimesh.Trimesh(V,F,process=False); key=np.round(V*1e4).astype(int); _,rep,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1); E=np.unique(np.sort(inv[m.edges],1),axis=0); E=E[E[:,0]!=E[:,1]]; P=V[rep].copy(); n=len(P); deg=np.bincount(E.ravel(),minlength=n)[:,None]
from scipy.sparse import coo_matrix; A=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr()
yy=P[:,1]/H; w=(np.clip((yy-.775)/.02,0,1)*np.clip((.93-yy)/.03,0,1)*np.clip((P[:,2]-hz+.01)/.03,0,1)*(np.hypot(P[:,0]-hx,P[:,2]-hz)<.13))[:,None]
for k in range(60): L=A@P/np.maximum(deg,1)-P; P=P+(.6 if k%2==0 else -.42)*w*L
V=P[inv]; m2=trimesh.Trimesh(P,inv[F],process=False); vn=np.asarray(m2.vertex_normals)[inv]; ww=w[inv]; N=N*(1-ww)+vn*ww; N/=np.linalg.norm(N,axis=1,keepdims=True)
# --- color, worked out on dots over the surface
ar=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1)
def dots(n):
    i=R.choice(len(F),n,p=ar/ar.sum()); a=R.random((n,2)); a=np.where(a.sum(1,keepdims=True)>1,1-a,a); b=np.c_[1-a.sum(1),a]; f=lambda x:(x[F[i]]*b[...,None]).sum(1); global AOd; AOd=f(ao[:,None])[:,0]; return f(V),f(N),f(uv)
Pc,Nc,Uc=dots(60000); Lc=lab(samp(cv2.GaussianBlur(T,(0,0),3),Uc)); let=(Lc[:,0]>62); Lm=np.median(Lc[~let,0]); print('median L',Lm); kd=cKDTree(np.c_[Pc,.03*Nc][~let]); L0=Lc[~let,0]
TL=cv2.cvtColor(T.astype(np.float32)/255,cv2.COLOR_RGB2LAB); low=np.zeros((Z,Z),np.float32); cnt=low.copy(); hd=low.copy(); dn=low.copy(); sh=low.copy(); q0=(ao-ao.min())/np.ptp(ao)
for _ in range(2):
    Pd,Nd,Ud=dots(2500000); g=max(1,1); _,near=cKDTree(Pc).query(Pd,workers=4)
    if _ is not None and 'lowc' not in globals():
        d,i=kd.query(np.c_[Pc,.03*Nc],k=260,workers=4); wt=np.exp(-(d/.028)**2)+1e-9; lowc=(L0[i]*wt).sum(1)/wt.sum(1)
    px=(Ud*Z).astype(int).clip(0,Z-1); y=Pd[:,1]/H; h=np.clip((y-.80)/.02,0,1)*(np.hypot(Pd[:,0]-hx,Pd[:,2]-hz)<.14); np.add.at(low,(px[:,1],px[:,0]),lowc[near]); np.add.at(cnt,(px[:,1],px[:,0]),1); np.add.at(hd,(px[:,1],px[:,0]),h); a_=np.clip((AOd-ao.min())/np.ptp(ao),0,1); np.add.at(sh,(px[:,1],px[:,0]),(.42+.68*a_)*(.86+.34*np.clip(Nd[:,1],-1,1)+.10*np.clip(Nd[:,2],0,1))); np.add.at(dn,(px[:,1],px[:,0]),((y>.56)&(y<.76)&(Nd[:,2]>.35)&(np.abs(Pd[:,0]-hx)<.12)))
h_=cnt>0; from scipy import ndimage as nd; ix=nd.distance_transform_edt(~h_,return_distances=False,return_indices=True); c=np.maximum(cnt,1); low=cv2.GaussianBlur((low/c)[ix[0],ix[1]],(0,0),4); sh=cv2.GaussianBlur((sh/c)[ix[0],ix[1]],(0,0),2.5); dn=(dn/c)[ix[0],ix[1]]; hd=cv2.GaussianBlur((hd/c)[ix[0],ix[1]],(0,0),2)
L=TL[...,0]; white=np.clip((cv2.GaussianBlur(L,(0,0),1)-60)/12,0,1)*np.clip((L-low)/14-.6,0,1); det=L-low; det=np.where(det>0,det*.75,det*1.15); white*=dn
knit=np.random.default_rng(4).normal(0,1,(Z,Z)).astype(np.float32); knit=cv2.GaussianBlur(knit,(0,0),1.1)*2.6
TGT=float(sys.argv[3]) if len(sys.argv)>3 else 25.; k=TGT/Lm; Ln=TGT+(low-Lm)*k*.35+det*k*1.05*(1-hd)+knit*(.35+.5*hd); Ln=np.clip(Ln*sh,1.5,60)*(1-white)+white*93
TL[...,0]=Ln; TL[...,1]=TL[...,1]*.12+.3; TL[...,2]=TL[...,2]*.08+.1; TL[...,1:]*=(1-white)[...,None]; T=np.clip(cv2.cvtColor(TL,cv2.COLOR_LAB2RGB),0,1)*255
im=Image.fromarray(T.astype(np.uint8)).resize((2048,2048),Image.LANCZOS); b=io.BytesIO(); im.save(b,'WEBP',quality=88,method=6)
big=int(len(V)>65535); a=lambda x,t:np.asarray(x).astype(t).tobytes(); pad=lambda x:x+b'\0'*(-len(x)%4)
d=[a(np.round(V*1e4),'<i2'),a(np.c_[np.round(N*127),np.round(mt*127)],'i1'),a(np.round(uv*65535),'<u2'),a(np.round(ao*255),'u1'),a(F,'<u4' if big else '<u2')]
open(sys.argv[2],'wb').write(struct.pack('<4sIII',b'FIG1',len(V),len(F)*3,big)+b''.join(map(pad,d))+b.getvalue()); print(len(V),len(F),V.min(0).round(2),V.max(0).round(2),os.path.getsize(sys.argv[2])//1024,'KB')
