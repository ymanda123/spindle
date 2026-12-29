import trimesh,fast_simplification as f,numpy as np
for t,o in(('bd_2','body/out/light.ply'),('hd_2','head/out/light.ply')):
    m=trimesh.load(f'out/{t}.ply',process=False); v,g=f.simplify(np.asarray(m.vertices,np.float32),m.faces,1-30000/len(m.faces),agg=5); trimesh.Trimesh(v,g,process=False).export(o)
