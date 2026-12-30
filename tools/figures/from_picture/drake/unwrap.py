"""Every part gets the sheet space its pictures deserve; the chains share small tiles at the bottom."""
import numpy as np,xatlas; from scipy.spatial import cKDTree
D=np.load('thin.npz'); V=D['V'].astype(float); F=D['F']; N=D['N']; nm=int(D['main']); J=np.load('join.npz'); j=cKDTree(J['V']).query(V,workers=4)[1]; hd=J['w'][j]>.5; H=(V-J['t'])@J['R']/J['s']; c=H[F].mean(1); h=hd[F].all(1); b=V[F].mean(1); x,y,z=np.abs(c[:,0]),c[:,1],c[:,2]
g=np.zeros(len(F),int); g[b[:,1]<-.04]=1; g[b[:,1]<-.76]=2; bx,by_,bz=b.T
g[((bx<-.262)&(by_<.345)&(by_>-.19)&(by_>-.45-1.*bx-.2))]=3; g[(bz>.03)&(bx>.215)&(by_>.24)&(by_<.68)&(bz>.03)]=3; g[(bz>.21)&(bx>.14)&(by_>.45)&(by_<.68)]=3
g[h]=4; g[h&(x<.5)&(z>.05)&(y>-.6)&(y<.85)]=5; g[h&(y<-.35)&(z>-.2)&(g!=5)]=6; g[nm:]=9
sc={0:.95,1:.70,2:.95,3:1.7,4:1.75,5:4.0,6:2.4}; a=xatlas.Atlas(); K=[]
for k,w in sc.items(): f=np.nonzero(g==k)[0]; u,inv=np.unique(F[f],return_inverse=True); K.append((f,u)); a.add_mesh((V[u]*w).astype(np.float32),inv.reshape(-1,3).astype(np.uint32),N[u].astype(np.float32))
o=xatlas.ChartOptions(); o.max_iterations=1; o.max_cost=3.; o.normal_seam_weight=1.; p=xatlas.PackOptions(); p.resolution=2048; p.padding=3; p.bilinear=True; p.rotate_charts=True; a.generate(o,p); print('charts',a.chart_count,'use',a.utilization,a.width,a.height,a.atlas_count)
UV=np.zeros((len(F),3,2)); LV=F.copy(); TOP=.05; q=max(a.width,a.height)
for i,(f,u) in enumerate(K): m,ix,uv=a[i]; uv=uv*[a.width/q,a.height/q] if uv.max()<=1.001 else uv/q; UV[f]=uv[ix]; LV[f]=u[m[ix]]
UV[...,1]*=1-TOP; e=np.arange(nm,len(F)); k=D['kind'][F[e]].astype(int); cu=D['cuv'][F[e]]; x0=np.array([4,404,508,908,980,1050,1220,1290,1400,1470,1540,1610,0,0,0]); wd=np.array([392,92,392,60,60,160,60,92,60,60,60,60,1,1,1]); UV[e,:,0]=(x0[k]+cu[...,0]*wd[k])/2048; UV[e,:,1]=1-TOP+(6+cu[...,1]*90)/2048; ra=k>=12; q=UV[e]; q[ra]=cu[ra]; UV[e]=q; UV=UV.reshape(-1,2); np.savez('uv.npz',uv=np.c_[UV[:,0],1-UV[:,1]],lv=LV.reshape(-1)); np.save('group.npy',g)
