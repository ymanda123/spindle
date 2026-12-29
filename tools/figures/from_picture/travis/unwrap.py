import numpy as np,xatlas,time
D=np.load('thin.npz'); t=time.time(); a=xatlas.Atlas(); V=D['V'].astype(float); fc=(V[:,1]>.6)
# the head, and most of all the face, gets more of the sheet: it is unwrapped at a larger size
yc=V[:,1]; w=np.clip((yc-.62)/.06,0,1); fz=np.median(V[yc>.7,2]); w=w*(.55+.75*np.clip((V[:,2]-fz)/.06,0,1)*(yc<.93)); hb=np.clip((.18-yc)/.03,0,1)*np.clip((yc+.12)/.03,0,1)*np.clip((V[:,2]-.02)/.05,0,1); w=w+(yc<=.62)*(.12*np.clip((yc-.1)/.1,0,1)+.45*hb); o_=np.array([np.median(V[yc>.7,0]),.62,fz]); VV=o_+(V-o_)*(1+w[:,None]); a.add_mesh(VV.astype(np.float32),D['F'].astype(np.uint32),D['N'].astype(np.float32)); c=xatlas.ChartOptions(); c.max_iterations=1; c.max_cost=3.; c.normal_seam_weight=1.; p=xatlas.PackOptions(); p.resolution=2048; p.padding=3; p.bilinear=True; p.rotate_charts=True; a.generate(c,p); m,i,uv=a[0]; print('charts',a.chart_count,'use',a.utilization,a.width,a.height,a.atlas_count,round(time.time()-t),'s')
uv=uv*[a.width/max(a.width,a.height),a.height/max(a.width,a.height)] if uv.max()<=1.001 else uv/max(a.width,a.height)
lv=m[i.reshape(-1)]; assert len(i)==len(D['F']); np.savez('uv.npz',uv=np.c_[uv[i.reshape(-1),0],1-uv[i.reshape(-1),1]],lv=lv)
