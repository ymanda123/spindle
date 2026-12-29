import numpy as np,xatlas,time
D=np.load('thin.npz'); t=time.time(); a=xatlas.Atlas(); V=D['V'].astype(float); fc=(V[:,1]>.6)
# the head, and most of all the face, gets more of the sheet: it is unwrapped at a larger size
J=np.load('join.npz'); from scipy.spatial import cKDTree
_,j=cKDTree(J['V']).query(V,workers=4); hd=J['part'][j]; Vh=(V+J['back'][j]-J['t'])@J['R']/J['s']; face=hd*np.clip((Vh[:,2]-.0)/.15,0,1)*(Vh[:,1]<.75)*(Vh[:,1]>-.6)*(np.abs(Vh[:,0])<.5); hands=(1-hd)*(V[:,2]>.10)*(V[:,1]>-.24)*(V[:,1]<.02)*(np.abs(V[:,0])<.25)
nv=int(D['nv']); hd[nv:]=0; face[nv:]=0; hands[nv:]=-1.6
o_=V[hd>.5].mean(0); w=.35*hd+1.15*face+.35*hands; VV=V*(1+w[:,None]); 
a.add_mesh(VV.astype(np.float32),D['F'].astype(np.uint32),D['N'].astype(np.float32)); c=xatlas.ChartOptions(); c.max_iterations=1; c.max_cost=3.; c.normal_seam_weight=1.; p=xatlas.PackOptions(); p.resolution=2048; p.padding=3; p.bilinear=True; p.rotate_charts=True; a.generate(c,p); m,i,uv=a[0]; print('charts',a.chart_count,'use',a.utilization,a.width,a.height,a.atlas_count,round(time.time()-t),'s')
uv=uv*[a.width/max(a.width,a.height),a.height/max(a.width,a.height)] if uv.max()<=1.001 else uv/max(a.width,a.height)
lv=m[i.reshape(-1)]; assert len(i)==len(D['F']); np.savez('uv.npz',uv=np.c_[uv[i.reshape(-1),0],1-uv[i.reshape(-1),1]],lv=lv)
