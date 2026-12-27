"""Finds the camera the picture was taken from, using the untouched shape."""
import os; WK=os.path.join(os.path.abspath(os.environ.get('WORK','work')),'')
from cam import *; from scipy.optimize import minimize; import json
B=np.load(WK+'base.npz'); V=B['P']@RT; F=B['F']; r=np.random.default_rng(0); ar=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1); i=r.choice(len(F),1500000,p=ar/ar.sum()); a=r.random((len(i),2)); a=np.where(a.sum(1,keepdims=True)>1,1-a,a); b=np.c_[1-a.sum(1),a][...,None]; XX=(V[F[i]]*b).sum(1); u=(B['uv'][F[i]]*b).sum(1); T0=np.asarray(Image.open(WK+'base.png')); C=T0[(u[:,1]*2048).astype(int).clip(0,2047),(u[:,0]*2048).astype(int).clip(0,2047)].astype(np.float32)
im,al=pic(); S=384; T=cv2.GaussianBlur(cv2.resize(al.astype(np.float32),(S,S),interpolation=cv2.INTER_AREA),(0,0),.8); X=XX[:150000]
def cost(p):
    q=proj(p,X); x=(q[:,0]*S).astype(int); y=(q[:,1]*S).astype(int); ok=(x>=0)&(x<S)&(y>=0)&(y<S); g=np.zeros((S,S),np.uint8); g[y[ok],x[ok]]=1; g=cv2.GaussianBlur(cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((5,5))).astype(np.float32),(0,0),.8); return 1-np.minimum(g,T).sum()/np.maximum(g,T).sum()+.02*abs(p[2])
best=None
for yaw in(-.05,.05):
    p0=np.array([yaw,.16,.02,.25,1.05,0,.4]); q=proj(p0,X); p0[5]+=.5-(q[:,0].min()+q[:,0].max())/2; p0[6]+=.5-(q[:,1].min()+q[:,1].max())/2; r=minimize(cost,p0,method='Nelder-Mead',options=dict(maxiter=500,initial_simplex=np.vstack([p0]+[p0+np.eye(7)[i]*d for i,d in enumerate((.1,.1,.04,.15,.06,.03,.03))]))); print(r.fun,r.x.round(3)); best=r if best is None or r.fun<best.fun else best
for _ in range(2): best=minimize(cost,best.x,method='Nelder-Mead',options=dict(maxiter=700,xatol=1e-6,fatol=1e-7))
print('miss',best.fun,best.x.round(4)); json.dump(best.x.tolist(),open(WK+'cam.json','w'))
