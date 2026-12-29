"""The face and body are shaped in Blender: the field from field.py, then soft brushes (smoothing by weight) on the folds, the abdomen and the arms.
In: orig/. Out: out/full.ply, join.npz (with the way back), braids, chains, bits_head."""
import bpy,sys,numpy as np; sys.path.insert(0,'/tmp/ub'); from field import *; from mathutils import Vector
J=dict(np.load('orig/join.npz')); R,s,t=J['R'],float(J['s']),J['t']; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.wm.ply_import(filepath='orig/full.ply'); ob=bpy.context.object; ob.matrix_world.identity(); me=ob.data; n=len(me.vertices); V=np.zeros(n*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); assert n==len(J['V']) and np.abs(V-J['V']).max()<2e-3, (n,len(J['V']),np.abs(V-J['V']).max())
Y=move(V,R,s,t); me.vertices.foreach_set('co',Y.ravel()); me.update(); H=(V-t)@R/s; x,y,z=H.T; ax=np.abs(x+.01); hd=J['part']>.5
def brush(name,w,it,f=.5):
    g=ob.vertex_groups.new(name=name); w=w.clip(0,1); q=np.round(w*20).astype(int)
    for k in range(1,21): i=np.nonzero(q==k)[0]; len(i) and g.add(i.tolist(),k/20,'REPLACE')
    m=ob.modifiers.new(name,'SMOOTH'); m.factor=f; m.iterations=it; m.vertex_group=name
brush('outer fold',hd*ss(.17,.24,ax)*(1-ss(.36,.42,ax))*ss(-.50,-.36,y)*(1-ss(-.02,.06,y))*ss(.15,.3,z),60)
X=V; brush('abdomen',(~hd)*ss(.10,.14,X[:,1])*(1-ss(.30,.40,X[:,1]))*(1-ss(.13,.19,np.abs(X[:,0])))*ss(-.2,-.1,X[:,2])*.55,40)
brush('arms',(~hd)*ss(.20,.24,np.abs(X[:,0]))*ss(.05,.12,X[:,1])*(1-ss(.42,.50,X[:,1]))*.5,25)
e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; Y=np.zeros(n*3); e.vertices.foreach_get('co',Y); Y=Y.reshape(-1,3); Hn=(Y-t)@R/s; hh=hd&(Hn[:,1]>-.1)&(Hn[:,1]<.3)&(Hn[:,2]>.5); Y[hh]=s*nose(Hn[hh])@R.T+t; print('moved',np.linalg.norm(Y-V,axis=1).max().round(4)); 
F=np.zeros(len(e.loops),int); e.loops.foreach_get('vertex_index',F); np.savez('sculpt.npz',V=Y,F=F.reshape(-1,3)); J['back']=J['back']+(V-Y); J['V']=Y; np.savez('join.npz',**J)
b=dict(np.load('orig/braids.npz')); b['V']=move(b['V'],R,s,t); np.savez('braids.npz',**b)
def hs(q): return (move(s*q@R.T+t,R,s,t)-t)@R/s
c=dict(np.load('orig/chains.npz')); np.savez('chains.npz',**c)
c=dict(np.load('orig/bits_head.npz')); k=np.isin(c['kind'],(2,3,5)); q=hs(c['V']); c['V']=np.where(k[:,None],c['V'],q); np.savez('bits_head.npz',**c)
