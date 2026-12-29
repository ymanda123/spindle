import numpy as np,trimesh; D=np.load('sculpt.npz'); trimesh.Trimesh(D['V'],D['F'],process=False).export('out/full.ply')
