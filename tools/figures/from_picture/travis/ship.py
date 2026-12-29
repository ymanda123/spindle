"""Painted model -> the app's figure file."""
import sys,os,io,struct,numpy as np; from PIL import Image
D=np.load('thin.npz'); T=np.load('uv.npz'); k=np.c_[T['lv'],np.round(T['uv']*8192).astype(int)]; _,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); F=inv.reshape(-1,3); v=T['lv'][i]; V,N=D['V'][v].astype(float),D['N'][v].astype(float); uv=np.c_[T['uv'][i,0],1-T['uv'][i,1]]
L_=np.load('leather.npz'); from scipy.spatial import cKDTree; lv_=L_['lea'][cKDTree(L_['X']).query(V,k=9,workers=4)[1]].mean(1); lv_=np.where(lv_>.5,1.,0.)
# the app looks down from above, so the head tips back to meet it
t=np.clip((V[:,1]-.56)/.13,0,1); a=np.radians(14)*t*t*(3-2*t); hz=V[(V[:,1]>.6)&(V[:,1]<.66),2]; pv=np.array([0,.61,np.median(hz)]); ro=lambda q:np.c_[q[:,0],q[:,1]*np.cos(a)+q[:,2]*np.sin(a),q[:,2]*np.cos(a)-q[:,1]*np.sin(a)]; V=ro(V-pv)+pv; N=ro(N)
c=(V[:,[0,2]].max(0)+V[:,[0,2]].min(0))/2; V[:,1]-=V[:,1].min(); V[:,0]-=c[0]; V[:,2]-=c[1]; s=.8/V[:,1].max(); V=V*s; V[:,1]-=.006
im=Image.open('sheet.png'); b=io.BytesIO(); im.save(b,'WEBP',quality=85,method=6); mt=np.where(lv_>.5,-.75,-.6); ao=np.ones(len(V))
big=int(len(V)>65535); a=lambda x,t:np.asarray(x).astype(t).tobytes(); pad=lambda x:x+b'\0'*(-len(x)%4)
d=[a(np.round(V*1e4),'<i2'),a(np.c_[np.round(N*127),np.round(mt*127)],'i1'),a(np.round(uv*65535),'<u2'),a(np.round(ao*255),'u1'),a(F,'<u4' if big else '<u2')]
open(sys.argv[1],'wb').write(struct.pack('<4sIII',b'FIG1',len(V),len(F)*3,big)+b''.join(map(pad,d))+b.getvalue()); print(len(V),len(F),V.min(0).round(2),V.max(0).round(2),os.path.getsize(sys.argv[1])//1024,'KB')
