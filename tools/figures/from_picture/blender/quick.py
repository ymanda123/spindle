"""Blender: the plain shape, for lining up."""
import os; WK=os.path.join(os.path.abspath(os.environ.get('WORK','work')),'')
import bpy,numpy as np    # shape only, for lining up: same layout as baked.npz, flat colours
bpy.ops.wm.open_mainfile(filepath=WK+'scene.blend'); V=[];F=[];M=[];N=[];b=0; col={'white':.8}
for o in bpy.data.objects:
    if o.type!='MESH': continue
    m=o.data; n=len(m.vertices); v=np.empty(n*3); m.vertices.foreach_get('co',v); q=np.empty(n*3); m.vertices.foreach_get('normal',q); f=np.empty(len(m.polygons)*3,int); m.polygons.foreach_get('vertices',f); V.append(v.reshape(-1,3)); N.append(q.reshape(-1,3)); F.append(f+b); b+=n
g=lambda q:np.c_[q[:,0],q[:,2],-q[:,1]]; V=g(np.concatenate(V)); N=g(np.concatenate(N)); F=np.concatenate(F); sh=np.clip(N@np.array([-.45,.55,.7]),0,1)*.15+.02
np.savez(WK+'quick.npz',V=V,N=N,lv=F,sh=sh)
