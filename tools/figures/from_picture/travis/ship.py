"""Painted model -> the app's figure file."""
import sys,os,io,struct,numpy as np; from PIL import Image
D=np.load('thin.npz'); T=np.load('uv.npz'); k=np.c_[T['lv'],np.round(T['uv']*8192).astype(int)]; _,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); F=inv.reshape(-1,3); v=T['lv'][i]; V,N=D['V'][v].astype(float),D['N'][v].astype(float); uv=np.c_[T['uv'][i,0],1-T['uv'][i,1]]
L_=np.load('leather.npz'); from scipy.spatial import cKDTree; lv_=L_['lea'][cKDTree(L_['X']).query(V,k=9,workers=4)[1]].mean(1); lv_=np.where(lv_>.5,1.,0.)
# grills, throat and real braids join in; the old smooth cords shrink away under them
import json; X_=np.load('extras.npz'); J=np.load('join.npz'); nb=len(V); bx=np.array(json.load(open('patch.json')),float)[X_['pid']]; C_=json.load(open('head/cams.json'))
hd1=(J['part']>.5)&(J['part']<1.5); dj,ij=cKDTree(J['V'][hd1]).query(V,workers=4); Xh=(V+J['back'][hd1][ij]*np.exp(-(dj[:,None]/.03)**2)-J['t'])@J['R']/J['s']; mz=np.load('mouth.npz'); cn=np.load('cord.npz')
sys.path.insert(0,'/tmp/tr/body'); from fit import proj,axes; import cv2
def inp(k,polys): q=proj(np.array(C_[k]),Xh); m=np.zeros((960,960),np.uint8); [cv2.fillPoly(m,[np.int32(a).reshape(-1,2)],1) for a in polys]; x,y=(q[:,0]*960).astype(int).clip(0,959),(q[:,1]*960).astype(int).clip(0,959); return m[y,x]>0
keep=inp('left',[[185,358,285,342,285,372,185,388],[338,335,480,308,484,345,338,360],[112,360,150,360,185,400,185,475,115,465],[392,322,480,318,490,420,440,490,392,502]])&(Xh[:,0]>.12)|inp('right',[[480,298,605,322,605,350,480,340],[652,325,738,340,738,372,652,352],[775,320,830,320,830,450,775,450],[488,330,592,330,585,440,548,468,488,425]])&(Xh[:,0]<-.12)|(inp('front',[[300,335,665,335,665,447,300,447],[405,380,555,380,560,640,400,640]])&(Xh[:,2]>.35))
dc,ic=cKDTree(cn['V']).query(Xh,k=5,workers=4); cc=cn['c'][ic].mean(1); th=np.median(cn['T'][ic],1); thin_=(cc>.5)&(th<.13)&(dj<.02)&(Xh[:,1]<.85)&(Xh[:,1]>-.62)&~keep&(cKDTree(mz['nV'][mz['loop']]).query(Xh,workers=4)[0]>.12); V=V-N*(np.where(thin_,th*.5*float(J['s'])*.97,0))[:,None]; gone=thin_[F].all(1); print('old cords gone',gone.sum()); F=F[~gone]
V=np.r_[V,float(J['s'])*X_['V']@J['R'].T+J['t']]; N=np.r_[N,X_['N']@J['R'].T]; F=np.r_[F,X_['F']+nb]; pu=(bx[:,:2]+X_['uv']*bx[:,2:])/2048; uv=np.r_[uv,pu]; lv_=np.r_[lv_,np.zeros(len(pu))]
# the build, corrected from widths measured on the sheet (meas.py): the shape came out too wide, with a big head on a short neck
yo=V[:,1].copy(); rg=np.r_[J['jw'][cKDTree(J['V']).query(V[:nb],workers=4)[1]],np.ones(len(V)-nb)]; rg=np.clip(rg*1.4,0,1); y1,y0=V[:nb,1].max(),V[:nb,1].min(); fr=(y1-yo)/(y1-y0); fr=fr*(1-rg)+np.minimum(fr,.12)*rg; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
F_=[0,.10,.165,.19,.22,.26,.30,.35,.40,.45,.50,.55,.62,.70,.80,.88,.94,1]
SX=np.interp(fr,F_,[.86,.86,.86,.90,.955,.965,.95,.925,.905,.90,.945,.945,.95,.95,.955,.95,.95,.95]); SZ=np.interp(fr,F_,[.86,.86,.86,.88,.87,.88,.885,.89,.90,.92,.93,.90,.89,.93,.94,.97,1,1])
mid_=lambda ax,a:(lambda v:(v.min()+v.max())/2)(V[:nb,ax][(fr[:nb]>max(0,a-.02))&(fr[:nb]<a+.02)])
cx=np.interp(fr,F_,[mid_(0,a) for a in F_]); cz=np.interp(fr,F_,[mid_(2,a) for a in F_])
kk=np.ones(21)/21; g_=np.linspace(0,1,201); sm=lambda v:np.interp(fr,g_,np.convolve(np.pad([np.median(v[np.abs(fr-q)<.004]) if (np.abs(fr-q)<.004).any() else np.nan for q in g_],10,'edge'),kk,'valid')); cx,cz,SX,SZ=sm(cx),sm(cz),sm(SX),sm(SZ); assert np.isfinite(cx).all() and np.isfinite(SX).all()
off=.0055*(1-rg)*ss(.60,.52,yo)*ss(.06,.16,yo); V=V-N*off[:,None]
hy=.67; k=.87; yn=np.where(yo>hy,y1-(y1-yo)*k,yo); nk=(yo>.56)&(yo<=hy); yn[nk]=.56+(yo[nk]-.56)*((y1-(y1-hy)*k)-.56)/(hy-.56)
yn+=(1-rg)*(.05*np.clip(np.abs(V[:,0]-cx)-.09,0,.25))*ss(.30,.50,yo)*ss(.72,.66,yo)
yn=yn*(1-rg)+(y1-(y1-yo)*k)*rg; V=np.c_[cx+(V[:,0]-cx)*SX,yn*1.05,cz+(V[:,2]-cz)*SZ]; N=N/np.c_[SX,np.where(yo>hy,k,np.where(nk,1.3,1.))*1.05,SZ]; N/=np.linalg.norm(N,axis=1,keepdims=True)
# the app looks down from above, so the head tips back to meet it
t=np.clip((yo-.56)/.13,0,1); t=np.maximum(t,rg); a=np.radians(14)*t*t*(3-2*t); hz=V[:nb][(yo[:nb]>.6)&(yo[:nb]<.66),2]; pv=np.array([0,.63*1.05,np.median(hz)]); ro=lambda q:np.c_[q[:,0],q[:,1]*np.cos(a)+q[:,2]*np.sin(a),q[:,2]*np.cos(a)-q[:,1]*np.sin(a)]; V=ro(V-pv)+pv; N=ro(N)
np.savez('pre.npz',V=V,N=N,F=F,nb=nb,lv=lv_,uv=uv,rg=rg,pid=X_['pid'])
lv,pid=lv_,X_['pid']
if os.path.exists('pose.py') and len(sys.argv)<3: exec(open('pose.py').read())
c=(V[:nb,[0,2]].max(0)+V[:nb,[0,2]].min(0))/2; V[:,1]-=V[:nb,1].min(); V[:,0]-=c[0]; V[:,2]-=c[1]; s=.8/2.088*1.1; V=V*s; V[:,1]-=.006
# crumbs left over from the cuts
import scipy.sparse as sp_; _,q_=np.unique(np.round(V*2e4).astype(int),axis=0,return_inverse=True); q_=q_.ravel(); f_=q_[F]; n_=q_.max()+1; l_=sp_.csgraph.connected_components(sp_.coo_matrix((np.ones(2*len(f_)),(np.r_[f_[:,0],f_[:,1]],np.r_[f_[:,1],f_[:,2]])),(n_,n_)))[1][f_[:,0]]; k_=np.bincount(l_)[l_]>60; print('crumbs',(~k_).sum()); F=F[k_]
im=Image.open('sheet.png'); b=io.BytesIO(); im.save(b,'WEBP',quality=85,method=6); mt=np.where(lv_>.5,-.75,-.6); mt[nb:nb+len(X_['mat'])]=X_['mat']; ao=np.ones(len(V))
big=int(len(V)>65535); a=lambda x,t:np.asarray(x).astype(t).tobytes(); pad=lambda x:x+b'\0'*(-len(x)%4)
d=[a(np.round(V*1e4),'<i2'),a(np.c_[np.round(N*127),np.round(mt*127)],'i1'),a(np.round(uv*65535),'<u2'),a(np.round(ao*255),'u1'),a(F,'<u4' if big else '<u2')]
open(sys.argv[1],'wb').write(struct.pack('<4sIII',b'FIG1',len(V),len(F)*3,big)+b''.join(map(pad,d))+b.getvalue()); print(len(V),len(F),V.min(0).round(2),V.max(0).round(2),os.path.getsize(sys.argv[1])//1024,'KB')
