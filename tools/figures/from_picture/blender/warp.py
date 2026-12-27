"""How far each spot of the model has to move, seen from the picture's camera, to sit exactly on the picture."""
import os; WK=os.path.join(os.path.abspath(os.environ.get('WORK','work')),'')
from scipy import ndimage as nd
from cam import *; import json; from scipy.spatial import cKDTree
p=json.load(open(WK+'cam.json')); D=np.load(WK+'quick.npz'); V=D['V']@RT; F=D['lv'].reshape(-1,3); r=np.random.default_rng(0); ar=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1); i=r.choice(len(F),3000000,p=ar/ar.sum()); a=r.random((len(i),2)); a=np.where(a.sum(1,keepdims=True)>1,1-a,a); b=np.c_[1-a.sum(1),a][...,None]; X=(V[F[i]]*b).sum(1); C=np.repeat((D['sh'][F[i]][...,None]*b).sum(1),3,1); im,al=pic(); S=1024; q0=proj(p,X); q=q0[:,:2]*S
gx=np.stack(np.meshgrid(np.arange(-64,S+64,8),np.arange(-64,S+64,8)),-1).astype(np.float32); G=gx.reshape(-1,2).astype(float); cur=G.copy()    # where grid points of the start picture end up
f=lambda a:np.array(a,float)*1.024+[0,40]
LM=[((432,320),(447,313)),((581,340),(575,330)),((437,360),(452,350)),((570,310),(563,303)),((115,628),(90,647)),((441,533),(440,533)),((380,875),(370,900)),((770,765),(793,775))]; LA=np.array([f(a) for a,_ in LM]); LB=np.array([f(b) for _,b in LM])
def at(field,pts): # bilinear on the grid
    g=field.reshape(gx.shape); return cv2.remap(g.astype(np.float32),((pts[:,0]+64)/8).astype(np.float32)[None],((pts[:,1]+64)/8).astype(np.float32)[None],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[0]
def bigat(field,pts): return np.concatenate([at(field,a) for a in np.array_split(pts,len(pts)//30000+1)])
def edge(m):
    cs=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)[0]; P=[];Q=[]
    b=cv2.GaussianBlur(m.astype(np.float32),(0,0),5); ny,nx=np.gradient(b)
    for c in cs:
        c=c[:,0]; 
        if len(c)<120: continue
        c=c[::3]; n=np.stack([nx[c[:,1],c[:,0]],ny[c[:,1],c[:,0]]],1); P.append(c); Q.append(n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9))
    return np.concatenate(P).astype(float),np.concatenate(Q)
Tm=cv2.morphologyEx(al,cv2.MORPH_OPEN,np.ones((3,3))); TP,TN=edge(Tm); kt=cKDTree(np.c_[TP,TN*45])
def mask(pts):
    x=pts.astype(int); ok=((x>=0)&(x<S)).all(1); m=np.zeros((S,S),np.uint8); m[x[ok,1],x[ok,0]]=1; return cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5)))
def push(src,dst,sig,w):
    global cur
    kd=cKDTree(src); d=dst-src; dd,ii=kd.query(cur,k=min(160,len(src))); W=np.exp(-(dd/sig)**2/2)*w[ii]; s=W.sum(1,keepdims=True); cur=cur+(d[ii]*W[...,None]).sum(1)/(s+.6)
for it,sig in enumerate([110,110,80,80,60,60,45,45,32,32,24,24,18,18,14,14]):
    pts=bigat(cur,q); m=mask(pts); P,Nn=edge(m); dd,ii=kt.query(np.c_[P,Nn*45]); ok=dd<(70 if it<6 else 35); l=bigat(cur,LA); 
    push(np.r_[P[ok],l],np.r_[TP[ii[ok]],LB],sig,np.r_[np.ones(ok.sum()),np.full(len(l),(30 if it<8 else 4))])
    if it%5==0 or it==15: m=mask(bigat(cur,q)); print(it,'overlap',round((m&al).sum()/(m|al).sum(),4))
# inside: slide seams onto seams
for r in range(int(sys.argv[1]) if len(sys.argv)>1 else 0):
    pts=bigat(cur,q); x=pts.astype(int); ok=((x>=0)&(x<S)).all(1); o=np.argsort(q0[ok,2]); I=np.nonzero(ok)[0][o]; idx=np.full((S,S),-1); idx[x[I,1],x[I,0]]=I; j=nd.distance_transform_edt(idx<0,return_distances=False,return_indices=True); idx=idx[j[0],j[1]]
    a=np.clip((C[idx].mean(-1)*1.6)**(1/2.2),0,1); b=im.mean(-1)/255.; both=(mask(pts)&al)>0
    def feat(v): v=np.where(both,v,np.median(v[both])).astype(np.float32); l=cv2.GaussianBlur(v,(0,0),12); s=np.sqrt(cv2.GaussianBlur((v-l)**2,(0,0),25))+.02; return np.clip(127+45*(cv2.GaussianBlur(v,(0,0),1.2)-l)/s,0,255).astype(np.uint8)
    fl=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); fl.setFinestScale(1); F=fl.calc(feat(a),feat(b),None); w=both.astype(np.float32)*(np.hypot(F[...,0],F[...,1])<26); sg=14; F=np.stack([cv2.GaussianBlur(F[...,k]*w,(0,0),sg)/(cv2.GaussianBlur(w,(0,0),sg)+.05) for k in(0,1)],-1); print('flow',np.abs(F[both]).mean(0))
    c=np.clip(cur,0,S-1).astype(np.float32); d=cv2.remap(F.astype(np.float32),c[None,:,0],c[None,:,1],cv2.INTER_LINEAR)[0]; cur=cur+d
np.savez(WK+'warp.npz',cur=cur.reshape(gx.shape),p=p); m=mask(bigat(cur,q)); print('overlap',(m&al).sum()/(m|al).sum(),'moved',np.abs(cur-G).max(0))
