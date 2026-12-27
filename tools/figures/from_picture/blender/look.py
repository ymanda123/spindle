"""Cloth, webbing, rubber and a studio around the figure; used for looking and for baking."""
import os; WK=os.path.join(os.path.abspath(os.environ.get('WORK','work')),'')
import bpy,math,numpy as np
from mathutils import Vector
def setup(samples=48):
    S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.samples=samples; S.cycles.use_denoising=True; S.render.threads_mode='FIXED'; S.render.threads=4; S.view_settings.view_transform='Standard'; S.cycles.max_bounces=4
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.53,.6,1); w.node_tree.nodes['Background'].inputs[1].default_value=.22
    K=dict(cloth=(.030,.62,'knit'),nylon=(.026,.52,'weave'),velcro=(.013,.72,'fuzz'),web=(.030,.45,'ribs'),mask=(.028,.62,'knit'),rubber=(.020,.55,'fuzz'),metal=(.035,.30,None),white=(.86,.6,None),body=(.030,.60,'knit'))
    for n,(c,r,b) in K.items():
        m=bpy.data.materials.get(n)
        if not m: continue
        m.use_nodes=True; t=m.node_tree; N=t.nodes; L=t.links; p=N['Principled BSDF']; p.inputs['Base Color'].default_value=(c,c*.985,c*.98,1); p.inputs['Roughness'].default_value=r; p.inputs['Specular IOR Level'].default_value=.45
        if n in('cloth','mask','body'): p.inputs['Sheen Weight'].default_value=.25; p.inputs['Sheen Roughness'].default_value=.45
        co=N.new('ShaderNodeTexCoord'); bump=N.new('ShaderNodeBump'); bump.inputs['Distance'].default_value=.0006; h=None
        if b=='knit':
            a=N.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=420; a.inputs['Detail'].default_value=2; L.new(co.outputs['Object'],a.inputs['Vector']); h=a.outputs['Fac']; bump.inputs['Strength'].default_value=.22
        elif b=='fuzz':
            a=N.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=700; L.new(co.outputs['Object'],a.inputs['Vector']); h=a.outputs['Fac']; bump.inputs['Strength'].default_value=.6
        elif b in('weave','ribs'):
            a=N.new('ShaderNodeTexWave'); a.inputs['Scale'].default_value=130 if b=='weave' else 150; a.bands_direction='Z' if b=='ribs' else 'DIAGONAL'; L.new(co.outputs['Object'],a.inputs['Vector']); h=a.outputs['Fac']; bump.inputs['Strength'].default_value=.30
        if h: L.new(h,bump.inputs['Height']); L.new(bump.outputs['Normal'],p.inputs['Normal'])
        if n=='body':      # keep the folds and seams the picture gave us, as creases in one even cloth
            im=N.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(WK+'detail.png'); im.image.colorspace_settings.name='Non-Color'; u=N.new('ShaderNodeUVMap'); u.uv_map='old'; L.new(u.outputs[0],im.inputs[0])
            f=N.new('ShaderNodeAttribute'); f.attribute_name='flat'; bt=N.new('ShaderNodeAttribute'); bt.attribute_name='boot'
            mx=N.new('ShaderNodeMix'); mx.data_type='FLOAT'; L.new(f.outputs['Fac'],mx.inputs[0]); L.new(im.outputs[0],mx.inputs[2]); mx.inputs[3].default_value=.5
            mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=2*c; L.new(mx.outputs[0],mu.inputs[0]); L.new(mu.outputs[0],p.inputs['Base Color'])
            b2=N.new('ShaderNodeBump'); b2.inputs['Distance'].default_value=.009; b2.inputs['Strength'].default_value=.55; L.new(mx.outputs[0],b2.inputs['Height']); L.new(bump.outputs['Normal'],b2.inputs['Normal']); L.new(b2.outputs['Normal'],p.inputs['Normal'])
            mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.0,.75,1.7); mp.inputs['Rotation'].default_value=(.5,.3,.4); L.new(co.outputs['Object'],mp.inputs['Vector'])
            w1=N.new('ShaderNodeTexNoise'); w1.noise_type='RIDGED_MULTIFRACTAL'; w1.inputs['Scale'].default_value=9; w1.inputs['Detail'].default_value=2.5; w1.inputs['Distortion'].default_value=.9; L.new(mp.outputs[0],w1.inputs['Vector'])
            sx=N.new('ShaderNodeSeparateXYZ'); L.new(co.outputs['Object'],sx.inputs[0]); mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.245; mr.inputs[2].default_value=.265; mr.inputs[3].default_value=.24; mr.inputs[4].default_value=0; L.new(sx.outputs['Z'],mr.inputs[0])
            cb=N.new('ShaderNodeMath'); cb.operation='MULTIPLY'; inv=N.new('ShaderNodeMath'); inv.operation='SUBTRACT'; inv.inputs[0].default_value=1; L.new(bt.outputs['Fac'],inv.inputs[1]); L.new(inv.outputs[0],cb.inputs[0]); L.new(mr.outputs[0],cb.inputs[1])
            b3=N.new('ShaderNodeBump'); b3.inputs['Distance'].default_value=.02; L.new(cb.outputs[0],b3.inputs['Strength']); L.new(w1.outputs[0],b3.inputs['Height']); L.new(b2.outputs['Normal'],b3.inputs['Normal']); L.new(b3.outputs['Normal'],p.inputs['Normal'])
            r2=N.new('ShaderNodeMapRange'); r2.inputs[3].default_value=r; r2.inputs[4].default_value=.46; L.new(bt.outputs['Fac'],r2.inputs[0]); L.new(r2.outputs[0],p.inputs['Roughness'])
    def area(at,size,e,col=(1,1,1)):
        l=bpy.data.lights.new('a','AREA'); l.shape='DISK'; l.size=size; l.energy=e; l.color=col; o=bpy.data.objects.new('a',l); S.collection.objects.link(o); o.location=at; o.rotation_euler=(Vector((0,0,.4))-Vector(at)).to_track_quat('-Z','Y').to_euler()
    area((-1.2,-1.4,1.9),1.1,34); area((1.7,-.7,1.2),1.0,13,(.86,.9,1)); area((1.0,1.6,1.5),1.2,20); area((-1.6,.9,1.0),1.0,12,(1,.92,.86)); area((0,0,2.4),1.4,11)
    bpy.ops.mesh.primitive_plane_add(size=6,location=(0,0,-.006)); g=bpy.context.object; g.name='floor'; m=bpy.data.materials.new('fl'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.35,.35,.36,1); g.data.materials.append(m)
