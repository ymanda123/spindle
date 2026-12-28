"""The finer head and shoulders set onto the body: bent until the face sits on the picture, then eased into the chest."""
import trimesh,numpy as np; from scipy.spatial import cKDTree; from scipy.interpolate import RBFInterpolator; from fit import *; import see
H=trimesh.load('out/hd_1.ply',process=False); B0=trimesh.load('out/wy_1.ply',process=False); I=np.load('icp.npz'); p=np.array(json.load(open('cams.json'))['front']); V=I['s']*np.asarray(H.vertices)@I['R'].T+I['t']
pr=np.array([[125,73],[190,38],[250,17],[250,50],[172,132],[229,119],[207,150],[212,188],[218,222],[286,155],[215,10],[177,300],[283,300],[438,310],[65,310],[400,270],[95,285],[135,340],[305,340],[207,420]],float)*.64+[80,0]
hd=np.array([[127,95],[183,60],[250,42],[252,75],[165,150],[227,133],[200,170],[207,205],[212,240],[293,155],[200,17],[168,300],[280,300],[405,330],[60,315],[380,295],[90,295],[137,355],[295,352],[212,420]],float)*.64+[80,0]
T=RBFInterpolator(hd,pr-hd,kernel='thin_plate_spline',smoothing=300,degree=1)
def warp(V,f):      # move in the picture's plane, keep the depth
    A=axes(p); q=V@A.T; w=1/(1-p[3]*q[:,2]); u=np.stack([.5+p[4]*q[:,0]*w+p[5],.5-p[4]*q[:,1]*w+p[6]],1)*960; d=f(u)/960; q[:,0]+=d[:,0]/(p[4]*w); q[:,1]-=d[:,1]/(p[4]*w); return q@A
g_=np.stack(np.meshgrid(np.arange(0,97)*10.,np.arange(0,97)*10.),-1).reshape(-1,2); G=np.clip(T(g_),-40,40).reshape(97,97,2).astype(np.float32); rm=lambda u:np.concatenate([cv2.remap(G,(k[None,:,0]/10).astype(np.float32),(k[None,:,1]/10).astype(np.float32),1,borderMode=cv2.BORDER_REPLICATE)[0] for k in np.array_split(u,len(u)//30000+1)]); V=warp(V,rm)
bv=np.asarray(B0.vertices); K=cKDTree(bv); lo,hi=.50,.66; w=1-np.clip((V[:,1]-lo)/(hi-lo),0,1); w=w*w*(3-2*w); i=np.nonzero((w>0)&(V[:,1]>.40))[0]; bn=np.asarray(B0.vertex_normals); rg=np.random.default_rng(0)
for sg in(.06,.035,.02,.012,.012):
    hn=np.asarray(trimesh.Trimesh(V,H.faces,process=False).vertex_normals); s=rg.choice(i,30000,False); d,j=K.query(V[s],k=6,workers=4); D=bv[j].mean(1)-V[s]; D=hn[s]*(D*hn[s]).sum(1,keepdims=True) if sg<.05 else D; ok=((bn[j[:,0]]*hn[s]).sum(1)>.6)&(d[:,0]<.09); s,D=s[ok],D[ok]; t=cKDTree(V[s]); d,k=t.query(V[i],k=80,workers=4); g=np.exp(-(d/sg)**2)+1e-9; F_=(D[k]*g[...,None]).sum(1)/g.sum(1)[:,None]; print(sg,'gap',np.linalg.norm(D,axis=1).mean().round(4)); V[i]+=F_*w[i,None]
h=trimesh.Trimesh(V,H.faces,process=False); h=h.submesh([V[H.faces][:,:,1].min(1)>lo],append=True); b=B0.submesh([bv[B0.faces][:,:,1].max(1)<lo+.012],append=True)
c=h.split(only_watertight=False); h=trimesh.util.concatenate([x for x in c if len(x.faces)>400]); m=trimesh.util.concatenate([b,h]); m.export('out/full.ply'); print(len(b.faces),len(h.faces))
q,f=trimesh.sample.sample_surface(m,4000000,seed=0); N=np.asarray(m.face_normals)[f]; g=lit('front'); z=lambda x:cv2.resize(np.clip(x[0:330,80:400],0,1).astype(np.float32),None,fx=3,fy=3); r=see.rend(p,q,N); p2=p.copy(); p2[0]+=.8; p2[5]=-.27; p3=p.copy(); p3[0]+=2.9; p3[5]=-.27
Image.fromarray((np.hstack([z((g+r)/2),z(r),z(see.rend(p2,q,N)),z(see.rend(p3,q,N))])*255).astype(np.uint8)).save('join.jpg')
