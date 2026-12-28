"""Dense shape -> light mesh with the dense shape's own normals, standing on the floor."""
import trimesh,fast_simplification as f,numpy as np; from scipy.spatial import cKDTree
m=trimesh.load('out/mv_1.ply',process=False); V=np.asarray(m.vertices,np.float32); L=trimesh.graph.connected_components(m.edges_unique,min_len=2000); print('pieces',[len(x) for x in L])
trimesh.smoothing.filter_taubin(m,lamb=.5,nu=.52,iterations=6); v,t=f.simplify(np.asarray(m.vertices,np.float32),m.faces,1-64000/len(m.faces),agg=3); d,i=cKDTree(m.vertices).query(v,k=6,workers=4); n=np.asarray(m.vertex_normals)[i].mean(1); n/=np.linalg.norm(n,axis=1,keepdims=True); np.savez('thin.npz',V=v,F=t,N=n); print(len(v),len(t))
