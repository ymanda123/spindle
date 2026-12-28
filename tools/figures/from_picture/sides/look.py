import sys; from see import *
D=np.load('thin.npz'); T=np.load('uv.npz'); V,N=D['V'].astype(float),D['N']; F=T['lv'].reshape(-1,3); U=T['uv'].reshape(-1,3,2); I=np.asarray(Image.open('sheet.png'))
r=np.random.default_rng(0); ar=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1); i=r.choice(len(F),5000000,p=ar/ar.sum()); b=r.dirichlet((1,1,1),len(i))[...,None]; X=(V[F[i]]*b).sum(1); n=(N[F[i]]*b).sum(1); u=(U[i]*b).sum(1); c=I[((1-u[:,1])*2048).astype(int).clip(0,2047),(u[:,0]*2048).astype(int).clip(0,2047)]
def view(yaw,el,S=700,sc=.45,ty=0): 
    p=np.array([yaw,el,0,.18,sc,0,ty]); q=proj(p,X); m=n@axes(p).T; x=(q[:,0]*S).astype(int); y=(q[:,1]*S).astype(int); ok=np.nonzero((m[:,2]>-.1)&(x>=0)&(x<S-1)&(y>=0)&(y<S-1))[0]; o=ok[np.argsort(q[ok,2])]; g=np.zeros((S,S,3),np.uint8); g[y[o],x[o]+1]=c[o]; g[y[o]+1,x[o]]=c[o]; g[y[o],x[o]]=c[o]; return ((g/255.)**.7*255).astype(np.uint8)
a=[view(t,.2) for t in(0,.6,1.2,np.pi/2,2.3,np.pi,-2.3,-.8)]; Image.fromarray(np.vstack([np.hstack(a[:4]),np.hstack(a[4:])])).save('tx.jpg',quality=90); Image.fromarray(np.hstack([view(0,.1,1000,1.3,.85),view(.7,.1,1000,1.3,.85)])).save('txh.jpg',quality=90)
