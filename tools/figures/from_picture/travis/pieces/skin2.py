import numpy as np,trimesh
m=trimesh.load('out/full.ply',process=False); J=np.load('join.npz'); V=(np.asarray(m.vertices)-J['t'])@J['R']/float(J['s']); hd=J['part']>.5; F=m.faces[hd[m.faces].all(1)]; u=np.unique(F); mp=np.full(len(V),-1); mp[u]=np.arange(len(u)); np.savez('skin2.npz',V=V[u],F=mp[F])
