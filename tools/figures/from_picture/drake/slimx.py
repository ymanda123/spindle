import trimesh; m=trimesh.load('out/bd_1f.ply',process=False); m.vertices=m.vertices*[.92,1,1]; m.export('out/bd_2.ply'); print(m.bounds)
