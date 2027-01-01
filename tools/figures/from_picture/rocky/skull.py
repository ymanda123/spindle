"""The rollers come off the head's shape (a ball rolled inside it leaves a clean skull with short hair); mouth and eye band laid smooth."""
import numpy as np,trimesh,cv2; from scipy import ndimage as nd; from skimage import measure; import scipy.sparse as sp
G=np.load('out/hd_1f_g.npy').astype(np.float32); n=G.shape[0]; h=2.02/(n-1); b=nd.binary_fill_holes(G[::2,::2,::2]>0); h2=2*h; R=.33
sd=nd.distance_transform_edt(b)*h2; er=sd>R; op=np.where(er,R+nd.distance_transform_edt(er)*h2,R-nd.distance_transform_edt(~er)*h2).astype(np.float32); op=nd.gaussian_filter(op,4)
S=G>0; so=(nd.distance_transform_edt(S)-nd.distance_transform_edt(~S)).astype(np.float32)*h; so-=np.sign(so)*h/2
gr=np.sqrt(sum(np.gradient(G,h,axis=a)**2 for a in range(3))).astype(np.float32); nr=np.abs(so)<1.6*h; so[nr]=np.clip(G[nr]/np.maximum(gr[nr],1e-3),-2*h,2*h); del gr
op=nd.zoom(op,n/op.shape[0],order=1)[:n,:n,:n]+.05
# which part is hair: seen from the left side (pixels of the ruler pictures)
m=np.zeros((960,960),np.uint8); cv2.fillPoly(m,[np.int32([(200,246),(240,252),(262,262),(285,310),(285,370),(300,385),(306,452),(440,450),(520,452),(545,500),(545,600),(585,645),(950,700),(950,0),(200,0)])],255); m=cv2.GaussianBlur(m,(0,0),9)/255.
c=np.linspace(-1.01,1.01,n); px=((.5-.47*c)*960); w=cv2.remap(m.astype(np.float32),np.tile(px[None].astype(np.float32),(n,1)),np.tile(px[:,None].astype(np.float32),(1,n)),cv2.INTER_LINEAR); w=w[None]  # [y,z]
f=so*(1-w)+np.minimum(op,so+.02)*w; f=nd.gaussian_filter(f,.6)
V,F,_,_=measure.marching_cubes(f,0.); V=V*h-1.01; M=trimesh.Trimesh(V,F[:,::-1],process=False); 
if M.volume<0: M.invert()
cc=trimesh.graph.connected_component_labels(M.face_adjacency,node_count=len(M.faces)); q=np.bincount(cc); M.update_faces(cc==q.argmax()); M.remove_unreferenced_vertices()
V2=np.asarray(M.vertices).copy(); V2[:,0]*=.96; e=M.edges_unique; N=len(V2); W=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(N,N)).tocsr(); W=sp.diags(1/np.maximum(np.asarray(W.sum(1)).ravel(),1))@W
def lay(k,it,V2):
    i=np.nonzero(k>0)[0]; Wi=W[i]
    for _ in range(it): V2[i]+=k[i,None]*.6*(Wi@V2-V2[i])
    return V2
V2=lay((np.clip(1.25-np.hypot(V2[:,0]/.27,(V2[:,1]+.30)/.14),0,.35)/.35)*(V2[:,2]>.25),320,V2)
V2=lay((np.clip(1.5-np.hypot(V2[:,0]/.33,(V2[:,1]+.27)/.22),0,.5)/.5)*(V2[:,2]>.2)*np.clip((-.12-V2[:,1])/.05,0,1),60,V2)
V2=lay(np.clip(1.4-np.hypot((np.abs(V2[:,0])-.20)/.20,(V2[:,1]-.14)/.14),0,.4)/.4*(V2[:,2]>.10)*np.clip((np.abs(V2[:,0])-.05)/.05,0,1),260,V2)
x,y=V2[:,0],V2[:,1]; fr=(V2[:,2]>.3); g=lambda u,c,s_:np.exp(-((u-c)/s_)**2); mw=np.clip(1-(x/.215)**2,0,1)**.7; yc=y-.045*(x/.2)**2   # smile lifts the corners
V2[:,2]+=fr*(.029*g(x,0,.055)*g(y,-.055,.06)+.016*g(np.abs(x),.07,.035)*g(y,-.085,.035)+.028*g(x,0,.04)*g(y,.06,.10)+mw*(.012*g(yc,-.172,.020)-.005*g(yc,-.24,.032)+.014*g(yc,-.325,.026)))
M=trimesh.Trimesh(V2,M.faces,process=False); M.export('out/hd_2.ply'); print(M.vertices.shape,M.bounds.round(2).tolist())
