"""Leather pants, sewn and dropped in Blender: the legs' own shape becomes a cloth cut a little too large, so it folds by itself.
In: out/full.ply. Out: pants.npz (V,F,N, U=start position)."""
import bpy,bmesh,numpy as np,sys,time
from mathutils import Vector
EXP=float(sys.argv[1]) if len(sys.argv)>1 else .07; FR=int(sys.argv[2]) if len(sys.argv)>2 else 60; VOX=float(sys.argv[5])
bpy.ops.wm.read_factory_settings(use_empty=True); t0=time.time(); sc=bpy.context.scene
bpy.ops.wm.ply_import(filepath='/tmp/ua/out/full.ply'); b=bpy.context.object; print(b.dimensions, b.matrix_world)
b.matrix_world.identity(); v=np.zeros(len(b.data.vertices)*3); b.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); print(v.min(0),v.max(0))
m=b.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=VOX; bpy.ops.object.modifier_apply(modifier='r')
m=b.modifiers.new('s','SMOOTH'); m.factor=.5; m.iterations=int(9*(.018/VOX)**2); bpy.ops.object.modifier_apply(modifier='s')
me=b.data; n=len(me.vertices); v=np.zeros(n*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); print('voxels',n,round(time.time()-t0))
def rule(p):
    x,y,z=p[:,0],p[:,1],p[:,2]; top=.080+.020*np.clip(-z/.35,0,1); arm=((z>.02-.0*y)&(y>-.23)&(z>.045+.6*np.clip(-.12-y,0,1)*(np.abs(x)>.18)))|((y>.0)&(z>-.005+0*x))|((y>.01)&(np.abs(x)>.13)&(z>-.115)&(np.abs(x)>.13+.9*np.clip(-.0-z,0,1))&(y>.03)); 
    return (y<top)&(y>-.845)&~arm
def make(name,off,keep=None):
    bm=bmesh.new(); bm.from_mesh(me); bm.normal_update()
    if keep is not None: bmesh.ops.delete(bm,geom=[q for q,k in zip(bm.verts[:],keep) if not k],context='VERTS')
    for q in bm.verts: q.co+=q.normal*off
    o=bpy.data.meshes.new(name); bm.to_mesh(o); bm.free(); ob=bpy.data.objects.new(name,o); sc.collection.objects.link(ob); return ob
k=rule(v); P=make('pants',0.,k); C=make('legs',-.028); b.hide_viewport=True
bm=bmesh.new(); bm.from_mesh(P.data)   # largest piece only
seen=set(); best=[]
for s in bm.verts:
    if s.index in seen: continue
    st=[s]; seen.add(s.index); comp=[s]
    while st:
        q=st.pop()
        for e in q.link_edges:
            w=e.other_vert(q)
            if w.index not in seen: seen.add(w.index); st.append(w); comp.append(w)
    if len(comp)>len(best): best=comp
B=set(q.index for q in best); bmesh.ops.delete(bm,geom=[q for q in bm.verts if q.index not in B],context='VERTS'); 
hl=bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if len(e.link_faces)==1],sides=400)['faces']; bm.normal_update(); bmesh.ops.delete(bm,geom=[f for f in hl if len(f.verts)>30 and abs(f.normal.y)>.75],context='FACES_ONLY'); print('patched',[len(f.verts) for f in bm.faces if len(f.verts)>4])
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); [bmesh.ops.smooth_vert(bm,verts=[q for q in bm.verts if q.co.y>-.12 and q.co.z>-.12 and not q.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True) for _ in range(6)]; bm.verts.index_update(); bm.to_mesh(P.data)
bound=[q.index for q in bm.verts if any(len(e.link_faces)<2 for e in q.link_edges)]; bm.free(); p=np.array([q.co[:] for q in P.data.vertices]); print('pants',len(p),'edge',len(bound))
g=P.vertex_groups.new(name='pin'); w=np.clip((p[:,1]-.045)/.03,0,1); 
for i in np.nonzero(w>0)[0]: g.add([int(i)],float(w[i]),'REPLACE')
lo=[i for i in bound if p[i,1]<-.7]; g.add(lo,.5,'REPLACE'); g.add([i for i in bound if p[i,1]>-.1],1.,'REPLACE')
C.modifiers.new('c','COLLISION'); C.collision.thickness_outer=.002; C.collision.cloth_friction=12
c=P.modifiers.new('cl','CLOTH'); s=c.settings; s.quality=8; s.mass=1.0; s.tension_stiffness=40; s.compression_stiffness=40; s.shear_stiffness=15; s.bending_model='ANGULAR'; s.bending_stiffness=float(sys.argv[3]) if len(sys.argv)>3 else 6.; s.tension_damping=15; s.compression_damping=15; s.shear_damping=10; s.bending_damping=2; s.vertex_group_mass='pin'; s.pin_stiffness=1.; s.shrink_min=-EXP; s.shrink_max=-EXP; s.air_damping=4
c.collision_settings.collision_quality=3; c.collision_settings.distance_min=.002; c.collision_settings.use_self_collision=True; c.collision_settings.self_distance_min=.004
sc.gravity=(0,-1.2,0); sc.frame_start=1; sc.frame_end=FR; c.point_cache.frame_end=FR
for f in range(1,FR+1):
    sc.frame_set(f)
    if f%10==0: e=P.evaluated_get(bpy.context.evaluated_depsgraph_get()); q=np.array([x.co[:] for x in e.data.vertices]); print(f,round(time.time()-t0),'moved',np.abs(q-p).mean().round(4),np.linalg.norm(q-p,axis=1).max().round(3),flush=True)
q=P.modifiers.new('sub','SUBSURF'); q.levels=q.render_levels=1; e=P.evaluated_get(bpy.context.evaluated_depsgraph_get()); em=e.data; em.calc_loop_triangles(); V=np.array([x.co[:] for x in em.vertices]); N=np.array([x.normal[:] for x in em.vertices]); F=np.array([t.vertices[:] for t in em.loop_triangles]); np.savez(sys.argv[4],V=V,F=F,N=N,U=p); print('done',len(F),round(time.time()-t0))
