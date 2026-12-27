import sys; sys.path[:0]=['/tmp/lh','/tmp/g3d']
from load import *; from see import view; from scipy.spatial import cKDTree; import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components as cc
V,N,mt,uv,ao,F,T=load('/home/user/spindle/figures/lana.bin'); print(V.shape,F.shape,V.min(0),V.max(0),T.shape,(np.unique(mt)))
C=samp(cv2.GaussianBlur(T,(0,0),2),uv); L=lab(C); 
# weld seams by position for smoothing
_,w=np.unique(np.round(V*1e4).astype(int),axis=0,return_inverse=True); w=w.ravel(); k=w.max()+1; E=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); A=sp.coo_matrix((np.ones(len(E)*2),(np.r_[w[E[:,0]],w[E[:,1]]],np.r_[w[E[:,1]],w[E[:,0]]])),(k,k)).tocsr(); A.data[:]=1; D=np.maximum(np.asarray(A.sum(1)).ravel(),1)
red=L[:,1]; ch=np.hypot(L[:,1],L[:,2]); s=((L[:,0]<42)&(V[:,1]>.42)|((L[:,0]<56)&(red>17)&(ch>27)&(V[:,1]>.42))).astype(float)
q=np.bincount(w,s,k)/np.bincount(w,minlength=k)
for _ in range(6): q=.4*q+.6*(A@q)/D
H=q>.5; B=A[H][:,H]; _,l=cc(B); big=np.argmax(np.bincount(l)); hh=np.zeros(k,bool); hh[np.nonzero(H)[0][l==big]]=1; hair=hh[w]; np.save('hair.npy',hair); print(hair.sum(),V[hair].min(0),V[hair].max(0))
if __name__=='__main__':
    pt=V[F].mean(1); cc_=samp(T,uv[F].mean(1)); 
    # dense points
    r=np.random.default_rng(0); ar=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1); f=r.choice(len(F),1500000,p=ar/ar.sum()); a=r.random((len(f),2)); a=np.where(a.sum(1,keepdims=True)>1,1-a,a); b=np.c_[1-a.sum(1),a]
    m=lambda x:(x[F[f]]*b[...,None]).sum(1); P,NN,U=m(V),m(N),m(uv); c=samp(T,U); h=hair[F[f]].mean(1)>.5; c2=c.copy(); c2[h]=c2[h]*.4+np.float32([0,150,0])
    ce=np.array([0,.68,0]); row=lambda c:np.hstack([view(P,NN,c,a,S=600,sc=1.75,ce=ce,el=.05) for a in(0,.9,-.9,3.14)]); Image.fromarray(np.vstack([row(c),row(c2)])).save('/tmp/ref/seg.png')
