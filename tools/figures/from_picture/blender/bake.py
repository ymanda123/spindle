"""Blender: thins the model for phones, unwraps it and bakes cloth, creases, light and shine into one sheet."""
import os; WK=os.path.join(os.path.abspath(os.environ.get('WORK','work')),'')
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import bpy,numpy as np,time
bpy.ops.wm.open_mainfile(filepath=WK+'scene.blend'); import look; look.setup(int(sys.argv[1])); S=bpy.context.scene; Z=2048; t0=time.time()
O=[o for o in S.objects if o.type=='MESH' and o.name!='floor']
for o in O:
    r={'body':.50,'head':.30,'letters':.55}.get(o.name,.62 if 'molle' in o.name else .7)
    if len(o.data.polygons)>200: m=o.modifiers.new('d','DECIMATE'); m.ratio=r; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='d')
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in O]; bpy.context.view_layer.objects.active=bpy.data.objects['body']; bpy.ops.object.join(); o=bpy.context.object; m=o.data
u=m.uv_layers.new(name='new'); m.uv_layers.active=u; u.active_render=False
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=.85,island_margin=.001,area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT'); print('unwrapped',round(time.time()-t0),'s')
im=bpy.data.images.new('sheet',Z,Z,float_buffer=True); im.colorspace_settings.name='Non-Color'
for s in m.materials:
    n=s.node_tree.nodes.new('ShaderNodeTexImage'); n.image=im; s.node_tree.nodes.active=n
S.render.bake.margin=6; S.cycles.use_denoising=False; S.render.bake.view_from='ABOVE_SURFACE'
bpy.ops.object.bake(type='COMBINED'); a=np.empty(Z*Z*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(Z,Z,4)[::-1]; print('baked',round(time.time()-t0),'s')
m.calc_loop_triangles(); nt=len(m.loop_triangles); lv=np.empty(nt*3,int); ll=np.empty(nt*3,int); m.loop_triangles.foreach_get('vertices',lv); m.loop_triangles.foreach_get('loops',ll)
v=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',v); n=np.empty_like(v); m.vertices.foreach_get('normal',n); w=np.empty(len(m.loops)*2); m.uv_layers['new'].data.foreach_get('uv',w)
f=lambda x:(lambda q:np.c_[q[:,0],q[:,2],-q[:,1]])(x.reshape(-1,3)); mi=np.empty(len(m.polygons),int); m.polygons.foreach_get('material_index',mi); tp=np.empty(nt,int); m.loop_triangles.foreach_get('polygon_index',tp)
np.savez(WK+'baked.npz',V=f(v),N=f(n),uv=w.reshape(-1,2),lv=lv,ll=ll,sheet=a[...,:3].astype(np.float16),mat=mi[tp],names=[s.name for s in m.materials]); print('tris',nt)
