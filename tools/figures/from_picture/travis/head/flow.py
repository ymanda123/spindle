"""Bend every picture a little so its outline and its seams fall on the model's."""
from see import *; from scipy.spatial import cKDTree; import trimesh
S=960; m=trimesh.load('out/full.ply',process=False); C=json.load(open('cams.json')); s,f=trimesh.sample.sample_surface(m,3500000,seed=0); N=np.asarray(m.vertex_normals); b=trimesh.triangles.points_to_barycentric(m.triangles[f],s); N=(N[m.faces[f]]*b[...,None]).sum(1); out={}; sheet=[]
def ori(g):
    gx,gy=cv2.Sobel(g,cv2.CV_32F,1,0,ksize=5),cv2.Sobel(g,cv2.CV_32F,0,1,ksize=5); return gx,gy
def smooth(P,D,W,sg):
    A=np.zeros((S//4,S//4,2),np.float32); B=np.zeros((S//4,S//4),np.float32); i,j=(P[:,1]//4).astype(int).clip(0,S//4-1),(P[:,0]//4).astype(int).clip(0,S//4-1); np.add.at(A,(i,j),D*W[:,None]); np.add.at(B,(i,j),W); A,B=cv2.GaussianBlur(A,(0,0),sg/4),cv2.GaussianBlur(B,(0,0),sg/4); w=cv2.GaussianBlur(B,(0,0),1)
    A2,B2=cv2.GaussianBlur(A,(0,0),30),cv2.GaussianBlur(B,(0,0),30); e=1e-5; F=(A+A2*.02+0)/(B+B2*.02+e)[...,None]; return cv2.resize(F,(S,S),interpolation=cv2.INTER_CUBIC)
# points read off by hand: (in the picture, on the shape)
LM=dict(front=[300,430,310,410, 360,462,370,440, 462,405,477,375, 555,462,585,435, 330,358,340,345, 600,360,620,340, 462,505,480,470, 405,520,420,490, 522,520,545,485, 470,625,478,580, 385,620,400,575, 545,620,560,570, 470,680,478,640, 462,755,470,705, 465,150,470,130, 235,850,285,850, 680,820,700,820, 200,560,225,560, 175,720,210,650, 735,620,735,560, 765,690,770,655, 270,330,290,330, 660,330,680,320],
 left=[95,490,88,478, 150,600,140,565, 190,690,180,665, 190,355,185,370, 355,325,400,335, 480,315,465,325, 470,395,430,400, 450,460,420,475, 140,390,145,400, 360,350,312,370, 365,520,318,520, 525,480,515,500, 520,640,530,620, 560,700,560,730, 400,850,420,850, 360,680,330,680],
 right=[818,450,825,415, 780,530,790,505, 735,630,740,605, 515,350,525,385, 500,280,520,335, 530,425,540,450, 790,325,755,350, 600,300,560,325, 715,180,745,200, 730,320,755,330, 440,680,440,700, 560,800,550,790, 590,590,600,590], back=[440,470,440,440])
for k,p in C.items():
    p=np.array(p); n=N@axes(p).T; q=proj(p,s); x=(q[:,0]*S).astype(int).clip(0,S-1); y=(q[:,1]*S).astype(int).clip(0,S-1); ok=np.nonzero(n[:,2]>-.2)[0]; o=ok[np.argsort(q[ok,2])]; I=np.full((S,S),-1); I[y[o],x[o]]=o; M=cv2.morphologyEx((I>=0).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5)))
    from scipy import ndimage as nd; j=nd.distance_transform_edt(I<0,return_distances=False,return_indices=True); I=I[j[0],j[1]]; nm=np.where(M[...,None]>0,n[I],0).astype(np.float32); z=np.where(M>0,q[I,2],-1).astype(np.float32)
    nb=cv2.GaussianBlur(nm,(0,0),1.5); ed=sum(np.hypot(*ori(nb[...,c])) for c in range(3)); ed[cv2.erode(M,np.ones((9,9)))==0]=0; th=np.percentile(ed[M>0],91); pk=(ed>th)&(ed>=cv2.dilate(ed,np.ones((3,3)))*.92)
    def cont(m_): c=max(cv2.findContours(m_,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len)[:,0].astype(np.float32); d=np.roll(c,-6,0)-np.roll(c,6,0); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-6; return c,np.stack([-d[:,1],d[:,0]],1)
    T=(mask(k)>127).astype(np.uint8); g=lit(k); mc,mn=cont(M); tc,tn=cont(T)
    ge=cv2.GaussianBlur(g,(0,0),1.5); gx,gy=ori(ge); E2=np.hypot(gx,gy); E2[cv2.erode(T,np.ones((9,9)))==0]=0; t2=np.percentile(E2[T>0],88); pt=(E2>t2)&(E2>=cv2.dilate(E2,np.ones((3,3)))*.92); ty,tx=np.nonzero(pt); tp=np.c_[tx,ty].astype(np.float32); ta=np.c_[gx[pt],gy[pt]]; ta/=np.linalg.norm(ta,axis=1,keepdims=True); 
    G=sum(np.dstack(ori(nb[...,c]))*np.sign(ori(nb[...,c])[0]*1+1e-9)[...,None] for c in range(3)); my,mx=np.nonzero(pk); mp=np.c_[mx,my].astype(np.float32); ma=G[pk]; ma/=np.linalg.norm(ma,axis=1,keepdims=True)+1e-9
    F=np.zeros((S,S,2),np.float32); K1=cKDTree(np.c_[tc,tn*25]); K2=cKDTree(np.r_[np.c_[tp,ta*18],np.c_[tp,-ta*18]]); at=lambda P:F[P[:,1].astype(int).clip(0,S-1),P[:,0].astype(int).clip(0,S-1)]
    for sg,mxd,we in(((70,60,0),(55,45,0),(45,35,0),(45,25,0),(40,20,0)) if k=='front' else ((70,60,0),(45,45,0),(30,35,0),(30,14,.25),(22,12,.4),(16,9,.4),(12,8,.4),(10,7,.4))):
        q1=mc+at(mc); d,i=K1.query(np.c_[q1,mn*25]); D1=tc[i]-mc; w1=np.exp(-(d/mxd)**2)*1.
        P,D,W=mc,D1,w1
        if we: q2=mp+at(mp); d,i=K2.query(np.c_[q2,ma*18]); i%=len(tp); w2=we*np.exp(-(d/mxd)**2); nn=((tp[i]-q2)*ta[i]).sum(1,keepdims=True)*ta[i]; P=np.r_[mc,mp]; D=np.r_[D1,at(mp)+nn]; W=np.r_[w1,w2]
        if k in LM: a_,b_=np.array(LM[k],np.float32).reshape(-1,2,2).transpose(1,0,2); P=np.r_[P,b_]; D=np.r_[D,a_-b_]; W=np.r_[W,np.full(len(a_),25.*(sg/30)**1)]
        F=smooth(P,D,W,sg)
    yy,xx=np.mgrid[:S,:S].astype(np.float32); wp=cv2.remap(g*T,xx+F[...,0],yy+F[...,1],cv2.INTER_LINEAR); wt=cv2.remap(T,xx+F[...,0],yy+F[...,1],cv2.INTER_NEAREST); print(k,'overlap %.3f -> %.3f'%((T&M).sum()/(T|M).sum(),(wt&M).sum()/(wt|M).sum()),'shift',np.abs(F[M>0]).mean().round(1),flush=True); out[k]=F.astype(np.float16)
    ov=np.dstack([wp]*3); ov[pk]=[1,.1,.1]; ov[cv2.morphologyEx(M,cv2.MORPH_GRADIENT,np.ones((3,3)))>0]=[0,1,.3]; sheet.append(ov)
np.savez('flow.npz',**out); Image.fromarray((cv2.resize(sheet[0][:,:960],(1400,1400))*255).astype(np.uint8)).save('/tmp/ref/hf.jpg'); Image.fromarray((np.hstack(sheet)*255).astype(np.uint8)).save('/tmp/ref/hflow.jpg',quality=90)
