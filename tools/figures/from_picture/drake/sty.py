import trimesh; m=trimesh.load('out/hd_1.ply',process=False); m.vertices=m.vertices*[1,1.05,1]; m.export('out/hd_1y.ply')
