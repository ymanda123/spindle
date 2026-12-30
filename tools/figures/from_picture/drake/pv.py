import numpy as np,sys; from PIL import Image,ImageDraw
def ras(V,N,C,F,yaw,box,W=700,pitch=0):
    c,s=np.cos(yaw),np.sin(yaw); R=np.array([[c,0,-s],[0,1,0],[s,0,c]]); cp,sp=np.cos(pitch),np.sin(pitch); R=np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]])@R
    t=V[F]; a=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1); g=np.random.default_rng(0); i=g.choice(len(F),12000000,p=a/a.sum()); u=g.random((len(i),2)); m=u.sum(1)>1; u[m]=1-u[m]; w=np.c_[1-u.sum(1),u]
    P=(t[i]*w[...,None]).sum(1)@R.T; n=(N[F[i]]*w[...,None]).sum(1)@R.T; col=(C[F[i]]*w[...,None]).sum(1)
    x0,x1,y0,y1=box; k=W/(x1-x0); H=int((y1-y0)*k); x=((P[:,0]-x0)*k).astype(int); y=((y1-P[:,1])*k).astype(int); ok=(x>=0)&(x<W)&(y>=0)&(y<H); x,y,z,n,col=x[ok],y[ok],P[ok,2],n[ok],col[ok]; o=np.argsort(z); im=np.zeros((H,W,3)); sh=(.35+.65*np.clip(n@np.array([.3,.45,.84]),0,1))[:,None]; im[y[o],x[o]]=(col*sh)[o]; return im
