"""Painted model -> the app's figure file."""
import sys,os,io,struct,numpy as np; from PIL import Image
D=np.load('thin.npz'); T=np.load('uv.npz'); k=np.c_[T['lv'],np.round(T['uv']*8192).astype(int)]; _,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); F=inv.reshape(-1,3); v=T['lv'][i]; V,N=D['V'][v].astype(float),D['N'][v].astype(float); uv=np.c_[T['uv'][i,0],1-T['uv'][i,1]]
L_=np.load('leather.npz'); from scipy.spatial import cKDTree; lv_=L_['lea'][cKDTree(L_['X']).query(V,k=9,workers=4)[1]].mean(1); lv_=np.where(lv_>.5,1.,0.)
# the build, corrected from widths measured on the sheet (meas.py): the shape came out too wide, with a big head on a short neck
yo=V[:,1].copy(); y1,y0=V[:,1].max(),V[:,1].min(); fr=(y1-yo)/(y1-y0); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
F_=[0,.10,.165,.19,.22,.26,.30,.35,.40,.45,.50,.55,.62,.70,.80,.88,.94,1]
SX=np.interp(fr,F_,[.86,.86,.86,.86,.885,.90,.90,.895,.895,.90,.945,.945,.95,.95,.955,.95,.95,.95]); SZ=np.interp(fr,F_,[.86,.86,.86,.88,.87,.88,.885,.89,.90,.92,.93,.90,.89,.93,.94,.97,1,1])
cx=np.interp(fr,F_,[np.median(V[(fr>a-.02)&(fr<a+.02),0]) if 0 else (V[(fr>max(0,a-.02))&(fr<a+.02),0].min()+V[(fr>max(0,a-.02))&(fr<a+.02),0].max())/2 for a in F_]); cz=np.interp(fr,F_,[(V[(fr>max(0,a-.02))&(fr<a+.02),2].min()+V[(fr>max(0,a-.02))&(fr<a+.02),2].max())/2 for a in F_])
kk=np.ones(21)/21; g_=np.linspace(0,1,201); sm=lambda v:np.interp(fr,g_,np.convolve(np.pad([np.median(v[np.abs(fr-q)<.004]) if (np.abs(fr-q)<.004).any() else np.nan for q in g_],10,'edge'),kk,'valid')); cx,cz,SX,SZ=sm(cx),sm(cz),sm(SX),sm(SZ); assert np.isfinite(cx).all() and np.isfinite(SX).all()
off=.0055*ss(.60,.52,yo)*ss(.06,.16,yo); V=V-N*off[:,None]
hy=.67; k=.87; yn=np.where(yo>hy,y1-(y1-yo)*k,yo); nk=(yo>.56)&(yo<=hy); yn[nk]=.56+(yo[nk]-.56)*((y1-(y1-hy)*k)-.56)/(hy-.56)
yn-=(.06*np.clip(np.abs(V[:,0]-cx)-.09,0,.25))*ss(.30,.50,yo)*ss(.72,.66,yo)
V=np.c_[cx+(V[:,0]-cx)*SX,yn*1.05,cz+(V[:,2]-cz)*SZ]; N=N/np.c_[SX,np.where(yo>hy,k,np.where(nk,1.3,1.))*1.05,SZ]; N/=np.linalg.norm(N,axis=1,keepdims=True)
# the app looks down from above, so the head tips back to meet it
t=np.clip((yo-.56)/.13,0,1); a=np.radians(14)*t*t*(3-2*t); hz=V[(yo>.6)&(yo<.66),2]; pv=np.array([0,.63*1.05,np.median(hz)]); ro=lambda q:np.c_[q[:,0],q[:,1]*np.cos(a)+q[:,2]*np.sin(a),q[:,2]*np.cos(a)-q[:,1]*np.sin(a)]; V=ro(V-pv)+pv; N=ro(N)
c=(V[:,[0,2]].max(0)+V[:,[0,2]].min(0))/2; V[:,1]-=V[:,1].min(); V[:,0]-=c[0]; V[:,2]-=c[1]; s=.8/V[:,1].max(); V=V*s; V[:,1]-=.006
im=Image.open('sheet.png'); b=io.BytesIO(); im.save(b,'WEBP',quality=85,method=6); mt=np.where(lv_>.5,-.75,-.6); ao=np.ones(len(V))
big=int(len(V)>65535); a=lambda x,t:np.asarray(x).astype(t).tobytes(); pad=lambda x:x+b'\0'*(-len(x)%4)
d=[a(np.round(V*1e4),'<i2'),a(np.c_[np.round(N*127),np.round(mt*127)],'i1'),a(np.round(uv*65535),'<u2'),a(np.round(ao*255),'u1'),a(F,'<u4' if big else '<u2')]
open(sys.argv[1],'wb').write(struct.pack('<4sIII',b'FIG1',len(V),len(F)*3,big)+b''.join(map(pad,d))+b.getvalue()); print(len(V),len(F),V.min(0).round(2),V.max(0).round(2),os.path.getsize(sys.argv[1])//1024,'KB')
