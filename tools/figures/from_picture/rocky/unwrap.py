"""Sheet space by what matters: face first; the pieces share tiles at the bottom."""
import numpy as np,xatlas; from scipy.spatial import cKDTree; from hairzone import zone
D=np.load('thin.npz'); V=D['V'].astype(float); F=D['F']; N=D['N']; nm=int(D['main']); J=np.load('join.npz'); j=cKDTree(J['V']).query(V,workers=4)[1]; hd=J['w'][j]>.5; H=(V-J['t'])@J['R']/J['s']; c=H[F].mean(1); h=hd[F].all(1); b=V[F].mean(1); hz=zone(c)>.8
g=np.zeros(len(F),int); g[b[:,1]<.02]=1; g[(np.linalg.norm(b-[-.29,.485,.14],axis=1)<.085)|(np.linalg.norm(b-[.285,.02,.03],axis=1)<.10)]=2; g[(g==0)&(N[F].mean(1)[:,2]<-.2)]=6
g[h]=4; g[h&(np.abs(c[:,0])<.45)&(c[:,2]>.05)]=5; g[h&hz]=3; g[nm:]=9
sc={0:1.75,1:.55,2:2.4,3:.9,4:2.0,5:4.0,6:1.2}; a=xatlas.Atlas(); K=[]
for k,w in sc.items(): f=np.nonzero(g==k)[0]; u,inv=np.unique(F[f],return_inverse=True); K.append((f,u)); a.add_mesh((V[u]*w).astype(np.float32),inv.reshape(-1,3).astype(np.uint32),N[u].astype(np.float32))
o=xatlas.ChartOptions(); o.max_iterations=1; o.max_cost=3.; p=xatlas.PackOptions(); p.resolution=2048; p.padding=3; p.bilinear=True; p.rotate_charts=True; a.generate(o,p); print('charts',a.chart_count,'use',a.utilization,a.width,a.height,a.atlas_count)
TOP=.24; UV=np.zeros((len(F),3,2)); LV=F.copy(); q=max(a.width,a.height)
for i,(f,u) in enumerate(K): m,ix,uv=a[i]; uv=uv*[a.width/q,a.height/q] if uv.max()<=1.001 else uv/q; UV[f]=uv[ix]; LV[f]=u[m[ix]]
UV[...,1]*=1-TOP; y0=int(2048*(1-TOP)); e=np.arange(nm,len(F)); k=D['kind'][F[e]].astype(int); cu=D['cuv'][F[e]]
from tiles import T
t=np.array([T[i] for i in range(9)],float)[k]; UV[e]=(t[...,:2]+[0,y0]+cu*t[...,2:])/2048; UV=UV.reshape(-1,2); np.savez('uv.npz',uv=np.c_[UV[:,0],1-UV[:,1]],lv=LV.reshape(-1)); np.save('group.npy',g)
