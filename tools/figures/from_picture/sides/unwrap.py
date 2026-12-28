import numpy as np,xatlas,time
D=np.load('thin.npz'); t=time.time(); a=xatlas.Atlas(); a.add_mesh(D['V'].astype(np.float32),D['F'].astype(np.uint32),D['N'].astype(np.float32)); c=xatlas.ChartOptions(); c.max_iterations=1; c.max_cost=3.; c.normal_seam_weight=1.; p=xatlas.PackOptions(); p.resolution=2048; p.padding=3; p.bilinear=True; p.rotate_charts=True; a.generate(c,p); m,i,uv=a[0]; print('charts',a.chart_count,'use',a.utilization,a.width,a.height,a.atlas_count,round(time.time()-t),'s')
uv=uv*[a.width/max(a.width,a.height),a.height/max(a.width,a.height)] if uv.max()<=1.001 else uv/max(a.width,a.height)
lv=m[i.reshape(-1)]; assert len(i)==len(D['F']); np.savez('uv.npz',uv=np.c_[uv[i.reshape(-1),0],1-uv[i.reshape(-1),1]],lv=lv)
