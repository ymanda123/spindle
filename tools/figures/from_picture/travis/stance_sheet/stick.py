"""The loose strap between the hands came out as a stick: it goes, its hole is closed."""
import trimesh,numpy as np
m=trimesh.load('out/bd_1.ply',process=False); V=np.asarray(m.vertices); a,b=np.array([-.047,-.307,-.015]),np.array([.015,-.202,.204]); d=b-a; t=((V-a)@d)/(d@d); e=np.linalg.norm(V-a-t[:,None]*d,axis=1); f=m.faces
g=f[~((np.abs(t-.97)<.03)&(e<.03))[f].any(1)]; cc=trimesh.graph.connected_component_labels(trimesh.Trimesh(V,g,process=False).face_adjacency,node_count=len(g)); g=g[cc==np.bincount(cc).argmax()]
E=np.r_[g[:,[0,1]],g[:,[1,2]],g[:,[2,0]]]; k=set(map(tuple,E)); bd=[(x,y) for x,y in k if (y,x) not in k]; n=len(V); c=V[[x for x,_ in bd]].mean(0); print('hole',len(bd),c.round(3)); g=np.r_[g,[(y,x,n) for x,y in bd]]; trimesh.Trimesh(np.r_[V,[c]],g,process=False).export('out/bd_2.ply')
