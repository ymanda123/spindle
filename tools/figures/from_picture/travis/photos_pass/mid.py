"""The middle of the body on its own, for the belt and bracelets to rest on. Out: mid.npz"""
import numpy as np,trimesh
m=trimesh.load('out/full.ply',process=False); V=np.asarray(m.vertices); k=((V[:,1]>-.35)&(V[:,1]<.3))[m.faces].all(1); F=m.faces[k]; u=np.unique(F); mp=np.full(len(V),-1); mp[u]=np.arange(len(u)); np.savez('mid.npz',V=V[u],F=mp[F])
