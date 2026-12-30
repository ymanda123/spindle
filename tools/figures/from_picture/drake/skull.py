"""Rope-like lumps off the hair (a big ball rolled inside the shape leaves the skull), the groove of the glasses eased. The braids come back as woven pieces."""
import numpy as np,trimesh; from scipy import ndimage as nd; from skimage import measure
G=np.load('out/hx_1f_g.npy').astype(np.float32); n=G.shape[0]; h=2.02/(n-1); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
b=G[::2,::2,::2]>0; b=nd.binary_fill_holes(b); h2=2*h; R=.24
sd=nd.distance_transform_edt(b)*h2; er=sd>R; do=nd.distance_transform_edt(~er)*h2; op=(R-do).astype(np.float32); di=nd.distance_transform_edt(er)*h2; op=np.where(er,R+di,op); op=nd.gaussian_filter(op,5)
S=G>0; so=(nd.distance_transform_edt(S)-nd.distance_transform_edt(~S)).astype(np.float32)*h; so-=np.sign(so)*h/2
gr=np.sqrt(sum(np.gradient(G,h,axis=a)**2 for a in range(3))).astype(np.float32); nr=np.abs(so)<1.6*h; so[nr]=np.clip(G[nr]/np.maximum(gr[nr],1e-3),-2*h,2*h); del gr
op=nd.zoom(op,n/op.shape[0],order=1,grid_mode=False)[:n,:n,:n]
c=np.linspace(-1.01,1.01,n,dtype=np.float32); x=np.abs(c)[:,None,None]; y=(c*1.0)[None,:,None]; z=c[None,None,:]
w=np.maximum(np.maximum(ss(.55,.66,y)*np.ones_like(z),1-ss(-.36,-.28,z)*np.ones_like(y)),(1-ss(.44,.56,z))*ss(.25,.33,y))*np.ones_like(x); w=w.astype(np.float32)
op-=.02*ss(.80,1.0,y)
f=so*(1-w)+op*w
g=ss(.30,.36,x)*ss(.06,.10,y)*(1-ss(.20,.24,y))*ss(.06,.12,z)*(1-ss(.62,.70,z)); f=f*(1-g)+nd.gaussian_filter(f,5)*g; f=nd.gaussian_filter(f,.7)
zl=np.interp(y,[-1.1,-.9,-.7,-.49,-.3,-.12,.1,.3],[-1.2,-.85,-.63,-.605,-.65,-.72,-.82,-1.2]).astype(np.float32); pl=(z-zl)*.95; k_=.03; h_=np.clip(.5+.5*(pl-f)/k_,0,1); f=pl*(1-h_)+f*h_-k_*h_*(1-h_)
V,F,_,_=measure.marching_cubes(f,0.); V=V*h-1.01; V[:,0]*=1.03; m=trimesh.Trimesh(V,F[:,::-1],process=False)
if m.volume<0: m.invert()
cc=trimesh.graph.connected_component_labels(m.face_adjacency,node_count=len(m.faces)); q=np.bincount(cc); m.update_faces(cc==q.argmax()); m.remove_unreferenced_vertices(); m.export('out/hd_2.ply'); print(m.vertices.shape,m.bounds)
