"""How far every spot of the dense shape stands out from its surroundings: the locs, seams and folds as light and dark."""
import trimesh,numpy as np; from scipy.spatial import cKDTree
m=trimesh.load('out/full.ply',process=False); V=np.asarray(m.vertices); N=np.asarray(m.vertex_normals); r=np.random.default_rng(0); s=r.choice(len(V),250000,False); t=cKDTree(V[s]); out=np.zeros(len(s)); 
d,j=t.query(V[s],k=70,workers=4); ok=(np.einsum('ijk,ik->ij',N[s][j],N[s])>.2)&(d<.03); D=((V[s][j]-V[s][:,None])*N[s][:,None]).sum(2); h=-(D*ok).sum(1)/ok.sum(1); np.savez('relief.npz',X=V[s],h=h.astype(np.float32),N=N[s]); print(np.quantile(h,[.02,.1,.5,.9,.98]))
