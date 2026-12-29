"""Every part gets the sheet space its pictures deserve: the face as fine as the head sheet, the neck nearly so. Chains share two small tiles at the bottom."""
import numpy as np,xatlas,time
D=np.load('thin.npz'); t0=time.time(); V=D['V'].astype(float); F=D['F']; N=D['N']; nb=int(D['nb']); nm=int(D['main']); J=np.load('join.npz'); from scipy.spatial import cKDTree
_,j=cKDTree(J['V']).query(V,workers=4); hd=J['part'][j]>.5; H=(V-J['t'])@J['R']/J['s']; c=H[F].mean(1); h=hd[F].all(1); x,y,z=np.abs(c[:,0]),c[:,1],c[:,2]; fi=np.arange(len(F))
g=np.zeros(len(F),int); g[h]=1; g[h&(x>.44)]=2; g[h&(x<.44)&(z>.12)&(y>-.42)&(y<.80)]=3; g[h&(x<.44)&(y<-.02)&(z<.45)&(z>-.42)&(g!=3)]=4; lm=J['limb'][j][F].all(1); hands=lm|~h&(V[F][...,2].mean(1)>.10)&(V[F][...,1].mean(1)>-.24)&(V[F][...,1].mean(1)<.02)&(np.abs(V[F][...,0].mean(1))<.25); g[hands]=5; g[(fi>=nm)]=6; g[fi>=int(D['np0'])]=7; g[fi>=nb]=9
sc={0:1.25,1:2.5,2:1.0,3:6.6,4:5.4,5:1.4,6:.85,7:1.05}; a=xatlas.Atlas(); K=[]
for k,w in sc.items():
    f=np.nonzero(g==k)[0]; u,inv=np.unique(F[f],return_inverse=True); K.append((f,u)); a.add_mesh((V[u]*w).astype(np.float32),inv.reshape(-1,3).astype(np.uint32),N[u].astype(np.float32))
o=xatlas.ChartOptions(); o.max_iterations=1; o.max_cost=3.; o.normal_seam_weight=1.; p=xatlas.PackOptions(); p.resolution=2048; p.padding=3; p.bilinear=True; p.rotate_charts=True; a.generate(o,p); print('charts',a.chart_count,'use',a.utilization,a.width,a.height,a.atlas_count,round(time.time()-t0),'s')
UV=np.zeros((len(F),3,2)); LV=F.copy(); TOP=.05; q=max(a.width,a.height)
for i,(f,u) in enumerate(K):
    m,ix,uv=a[i]; assert len(ix)==len(f); uv=uv*[a.width/q,a.height/q] if uv.max()<=1.001 else uv/q; UV[f]=uv[ix]; LV[f]=u[m[ix]]
UV[...,1]*=1-TOP; e=np.nonzero(g==9)[0]; k=D['kind'][F[e]]; cu=D['cuv'][F[e]]; S=2048; x0=np.array([4,404,504,604,704,1104,1204,1304,1404,1504,1904]); wd=np.array([392,92,92,92,392,92,92,92,92,392,92]); UV[e,:,0]=(x0[k]+cu[...,0]*wd[k])/S; UV[e,:,1]=1-TOP+(6+cu[...,1]*90)/S
UV=UV.reshape(-1,2); np.savez('uv.npz',uv=np.c_[UV[:,0],1-UV[:,1]],lv=LV.reshape(-1)); np.save('group.npy',g)
for k in sc: f=g==k; T=UV.reshape(-1,3,2)[f]*S; P=V[F[f]]; print(k,'px per unit',round(float(np.sqrt(np.abs((T[:,1,0]-T[:,0,0])*(T[:,2,1]-T[:,0,1])-(T[:,2,0]-T[:,0,0])*(T[:,1,1]-T[:,0,1])).sum()/np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1).sum()))*(float(J['s']) if k in(1,2,3,4) else 1)))
