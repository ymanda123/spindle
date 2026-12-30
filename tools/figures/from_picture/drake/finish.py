"""The painted spots become the picture sheet: skin evened, braids' partings kept, tattoos laid on, and small tiles for the real pieces."""
import sys,os,numpy as np,cv2; from PIL import Image; from scipy.spatial import cKDTree; from scipy import ndimage as nd
D=np.load('texels.npz'); X,Xh,res,HW,NN,x,y=[D[k] for k in('X','Xh','res','HW','N','x','y')]; Z=int(D['Z']); res=res.astype(float); J=np.load('join.npz'); r=np.random.default_rng(0)
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1)); L=lambda q:q.mean(-1); rat=lambda q:q[:,0]/np.maximum(q[:,2],.01)
def near(src,dst,val,k=40,sg=.02,nw=.04,med=False):
    s=r.choice(src,min(60000,len(src)),False); t=cKDTree(np.c_[X[s],nw*NN[s]]); q=r.choice(dst,min(25000,len(dst)),False); d,j=t.query(np.c_[X[q],nw*NN[q]],k=k,workers=4)
    v=np.median(val[s][j],1) if med else (val[s][j]*(lambda w:w/w.sum(1,keepdims=True))(np.exp(-((d-d[:,:1])/sg)**2)+1e-9)[...,None]).sum(1)
    d,j=cKDTree(np.c_[X[q],nw*NN[q]]).query(np.c_[X[dst],nw*NN[dst]],k=6,workers=4); w=1/(d+.002)**2; w/=w.sum(1,keepdims=True); return (v[j]*w[...,None]).sum(1)
if os.path.exists('extra.py'): exec(open('extra.py').read())
rn=r.normal(size=(Z,Z)).astype(np.float32); rn=cv2.GaussianBlur(rn,(0,0),.7); rn/=rn.std(); res=res*(1+.015*rn[y,x])[:,None]
I=np.zeros((Z,Z,3),np.float32); I[y,x]=res.clip(0,1); h=np.zeros((Z,Z),bool); h[y,x]=True; bl=cv2.GaussianBlur(I,(0,0),1.4); wt=cv2.GaussianBlur(h.astype(np.float32),(0,0),1.4); I=np.where((wt>.95)[...,None],(I+np.clip(.5*(I-bl),-.06,.06)).clip(0,1),I); j=nd.distance_transform_edt(~h,return_distances=False,return_indices=True); I=I[j[0],j[1]]
# --- tiles
yy,xx=np.mgrid[:102,:2048].astype(float); y0=Z-102; fl=np.random.default_rng(3).random((40,420))[(yy//9).astype(int),((xx+5*(yy//9%2))//10).astype(int)]; cx=(xx+5*(yy//9%2))%10-5; cy=yy%9-4.5; rr=np.hypot(cx,cy); pv=.40+.60*fl**.8*(1-ss(2.2,5,rr))+.55*np.exp(-((cx+1.3)**2+(cy+1.3)**2)/1.6)*(fl>.45); st=.55+.45*np.clip(1-np.abs(((np.arctan2(yy-51,(xx%100)-50)*4/np.pi)%1)-.5)*1.6,0,1); pv=np.where(xx<400,pv,st)
uu=((xx-508)/392).clip(0,1); hz=cv2.GaussianBlur(np.random.default_rng(5).normal(size=xx.shape),(0,0),sigmaX=5,sigmaY=.8); hz/=hz.std(); hp=(.020+.115*ss(.45,1.0,uu))*(1+.45*hz); pv=np.where((xx>=504)&(xx<=904),hp,pv); T=pv[...,None]*np.array([.93,.96,1.]); hm=((xx>=504)&(xx<=904))[...,None]; T=np.where(hm,pv[...,None]*np.array([1.06,1,.95]),T)
for a,c in((904,(.80,.82,.86)),(976,(.05,.05,.055)),(1046,(.4,.4,.4)),(1216,(.60,.63,.66)),(1396,(.70,.58,.86)),(1466,(.95,.80,.25)),(1536,(.42,.60,.90)),(1606,(.72,.90,.82))): T[:, a:a+70]=c
di=np.full((92,92,3),.93,np.float32); q=np.arange(12)*np.pi/6; [cv2.line(di,(int(46+36*np.sin(a)),int(46-36*np.cos(a))),(int(46+42*np.sin(a)),int(46-42*np.cos(a))),(.12,.12,.14),2,cv2.LINE_AA) for a in q]; cv2.line(di,(46,46),(28,34),(.1,.1,.12),3,cv2.LINE_AA); cv2.line(di,(46,46),(66,22),(.1,.1,.12),2,cv2.LINE_AA); T[:,1286:1390]=.93; T[5:97,1290:1382]=di
I[y0:]=T.clip(0,1); Image.fromarray((np.clip(I,0,1)*255).astype(np.uint8)).save('sheet.png')
