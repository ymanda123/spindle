import os; W=os.path.join(os.path.abspath(os.environ.get('WORK','work')),'')
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import bpy,math,numpy as np; from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=W+'scene.blend'); import look; look.setup(12); S=bpy.context.scene
c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); S.collection.objects.link(o); S.camera=o; c.lens=85; S.render.image_settings.file_format='PNG'
y0=-.3223
V=[('f',y0,22,(0,.4),2.55,760,800)] + ([('h',y0,18,(-.03,.64),1.0,640,640),('b',math.pi+.35,18,(0,.4),2.55,640,680),('s',-1.2,14,(0,.4),2.55,640,680),('d',1.0,18,(0,.4),2.55,640,680)] if 1 else [])
for n,a,e,(tx,ty),d,wd,Hh in [q for q in V if len(sys.argv)<2 or q[0] in sys.argv[1]]:
    e=math.radians(e); t=Vector((tx,0,ty)); dr=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))); o.location=t+dr*d; o.rotation_euler=dr.to_track_quat('Z','Y').to_euler(); S.render.resolution_x=wd; S.render.resolution_y=Hh; S.render.filepath=W+f'bl_{n}.png'; bpy.ops.render.render(write_still=True)
