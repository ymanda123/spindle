import sys; from pv import *; import trimesh
m=trimesh.load('out/full.ply',process=False); V=np.asarray(m.vertices); N=np.asarray(m.vertex_normals); C=np.full((len(V),3),.9); F=np.asarray(m.faces); B=[float(v) for v in sys.argv[2].split(',')]
r=[np.vstack([ras(V-[0,0,0],N,C,F,q,B,640,.12) for q in g]) for g in((0,3.14),(-.8,2.3),(-1.57,1.57),(.8,-2.3))]
Image.fromarray((np.hstack(r)*255).astype(np.uint8)).save(sys.argv[1])
