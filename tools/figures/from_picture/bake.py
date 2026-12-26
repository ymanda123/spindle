"""Make the app-sized model: fewer triangles, its own texture sheet, the picture on the front and the painted views everywhere else."""
import sys,json,time,numpy as np,trimesh,cv2,xatlas,fast_simplification as fs
from PIL import Image
from scipy.spatial import cKDTree
from scipy import ndimage as nd
from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
from paint import AZ,EL,frame,norm
from over import rot,shoot,hit
t0=time.time(); o=lambda *a:print(round(time.time()-t0),*a,flush=True)
n=sys.argv[1]; DIR='out/lit' if 'lit' in sys.argv else 'out'; TS=4096; HB=2.0; FACES=90000
M=trimesh.load(f'out/{n}_1234.ply',process=False); p=json.load(open(f'out/{n}_cam.json'))
M.merge_vertices(); trimesh.smoothing.filter_taubin(M,iterations=6); r=RI(M)
V=np.asarray(M.vertices); H=V[:,1].max()-V[:,1].min(); top=V[:,1].max()
# the head keeps more triangles and more of the sheet than the rest
hc=V[V[:,1]>top-.30*H].mean(0); 
def big(q): 
    w=np.clip((q[:,1]-(top-.36*H))/(.05*H),0,1)[:,None]; return q*(1+HB*w)
fc=M.triangles_center[:,1]>top-.34*H
a=fs.simplify(V.astype(np.float32),np.asarray(M.faces),target_count=int(FACES*1.8),agg=3)
m=trimesh.Trimesh(*a,process=False); keep=m.triangles_center[:,1]>top-.34*H; o('first pass',len(m.faces),'head',keep.sum())
# second pass on a copy with the head blown up, so the head's triangles count as larger and survive
b=fs.simplify(big(np.asarray(m.vertices)).astype(np.float32),np.asarray(m.faces),target_count=FACES,agg=3,return_collapses=False); bv=b[0]
yy=bv[:,1]; g=np.linspace(V[:,1].min(),top,4000); G=big(np.stack([0*g,g,0*g],1))[:,1]; w=1+HB*np.clip((np.interp(yy,np.sort(G),g[np.argsort(G)])-(top-.36*H))/(.05*H),0,1); m=trimesh.Trimesh(bv/w[:,None],b[1],process=False); m.merge_vertices(); m.update_faces(m.nondegenerate_faces()); m.remove_unreferenced_vertices(); o('mesh',len(m.vertices),len(m.faces))
q=big(np.asarray(m.vertices)); at=xatlas.Atlas(); at.add_mesh(q.astype(np.float32),m.faces.astype(np.uint32)); co=xatlas.ChartOptions(); co.max_iterations=2; co.max_cost=4.; po=xatlas.PackOptions(); po.resolution=TS; po.padding=5; po.create_image=False; po.bruteForce=False
at.generate(co,po); vm,F,uv=at[0]; o('sheet',at.width,at.height,'charts',at.chart_count,'pages',at.atlas_count)
s=max(at.width,at.height); uv=uv*np.array([at.width,at.height])/s if uv.max()<=1.001 else uv/s
P=np.asarray(m.vertices)[vm]; N=np.asarray(M.vertex_normals)[cKDTree(V).query(P)[1]]
# where each texel sits on the body
tid=np.full((TS,TS),-1,np.int32); UV=(uv*TS)
for i,t in enumerate(UV[F]): cv2.fillConvexPoly(tid,np.round((t-.5)*16).astype(np.int32),i,shift=4)
y,x=np.nonzero(tid>=0); f=tid[y,x]; T=UV[F[f]]; c=np.stack([x+.5,y+.5],1); v0,v1,v2=T[:,1]-T[:,0],T[:,2]-T[:,0],c-T[:,0]; d=v0[:,0]*v1[:,1]-v1[:,0]*v0[:,1]; d=np.where(np.abs(d)<1e-9,1e-9,d); b1=(v2[:,0]*v1[:,1]-v1[:,0]*v2[:,1])/d; b2=(v0[:,0]*v2[:,1]-v2[:,0]*v0[:,1])/d; B=np.clip(np.stack([1-b1-b2,b1,b2],1),0,1); B/=B.sum(1,keepdims=True)
X=(P[F[f]]*B[...,None]).sum(1); NN=(N[F[f]]*B[...,None]).sum(1); NN/=np.linalg.norm(NN,axis=1,keepdims=True)+1e-9; del T,v0,v1,v2; o('texels',len(X))
X=X.astype(np.float32); NN=NN.astype(np.float32)
def seen(D,far):  # D: unit vectors towards the camera
    out=np.zeros(len(X),bool); fr=(NN*D).sum(1)>.05; i=np.nonzero(fr)[0]
    for j in np.array_split(i,max(1,len(i)//2000000)): 
        t=r.intersects_any(X[j]+NN[j]*.006+D[j]*.004,D[j]); out[j]=~t
    return out
def samp(img,u): return cv2.remap(img,u[:,0].astype(np.float32).reshape(-1,1024) if len(u)%1024==0 else u[:,0].astype(np.float32)[None].reshape(1,-1),u[:,1].astype(np.float32).reshape(1,-1),cv2.INTER_LINEAR)
def sample(img,u):
    k=30000; out=np.zeros((len(u),)+img.shape[2:],np.float32)
    for i in range(0,len(u),k): z=u[i:i+k].astype(np.float32); out[i:i+k]=cv2.remap(img,z[None,:,0],z[None,:,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[0]
    return out
def clear(depth,u,own,near,k):  # 0..1: how far a texel is from the edge of something in front of it (depth grows away from the camera)
    lo=nd.minimum_filter(depth,k); a=sample(cv2.GaussianBlur(lo.astype(np.float32),(0,0),k/6),u); return np.clip(1-(own-a-near)/near,0,1)
def ortho(rt,up,bk,S=1024):
    g=(np.arange(S)+.5)/S-.5; gx,gy=np.meshgrid(g*1.2,-g*1.2); O=((gx[...,None]*rt+gy[...,None]*up+bk*2).reshape(-1,3))/k+ce; t=r.intersects_first(O,np.tile(-bk,(len(O),1))); h=t>=0; T=M.triangles[t[h]]; nf=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); d=((T[:,0]-O[h])*nf).sum(1)/(nf@-bk+1e-12); z=np.full(S*S,9.); z[h]=d; return z.reshape(S,S)
ce,k=norm(V); col=np.zeros((len(X),3),np.float32); wt=np.zeros(len(X),np.float32); W=[1.,.35,.6,.35,.08,.02]
for i,(az,el) in enumerate(zip(AZ,EL)):
    rt,up,bk=frame(az,el); q=(X-ce)*k; import os; vf=f'{DIR}/{n}_v{i}_up.png'; vf=vf if os.path.exists(vf) else f'{DIR}/{n}_v{i}.png'; im=np.asarray(Image.open(vf).convert('RGB').resize((2048,2048),Image.LANCZOS)).astype(np.float32); u=np.stack([(q@rt/1.2+.5)*1024-.5,(.5-q@up/1.2)*1024-.5],1); cs=np.clip(NN@bk,0,1); ok=(cs>.2)&seen(np.tile(bk.astype(np.float32),(len(X),1)),0); dm=ortho(rt,up,bk); g=np.where(ok,W[i]*cs**4*(.0005+clear(dm,u,2/k-(X-ce)@bk,.05,15)),0).astype(np.float32); col+=sample(im,u*2+.5)*g[:,None]; wt+=g; o('view',i,ok.mean().round(2))
has=wt>1e-4; col[has]/=wt[has,None]
R=rot(p); kk,ss,tx,ty=p[3:]; cam=(np.array([0,0,1/kk])@R).astype(np.float32); q=X@R.T; w=1/(1-kk*q[:,2]); u=np.stack([(.5+ss*q[:,0]*w+tx)*1024-.5,(.5-ss*q[:,1]*w+ty)*1024-.5],1)
D=cam-X; D/=np.linalg.norm(D,axis=1,keepdims=True); cs=(NN*D).sum(1); vis=(cs>.12)&seen(D.astype(np.float32),0)
np.savez('/tmp/g3d/out/%s_bake%s.npz'%(n,'L' if 'lit' in sys.argv else ''),X=X,NN=NN,x=x.astype(np.int16),y=y.astype(np.int16),col=col.astype(np.float32),has=has,u=u.astype(np.float32),cs=cs.astype(np.float32),vis=vis,P=P,N=N,F=F,uv=uv); o('saved')
