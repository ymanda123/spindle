"""Spots read off the pictures by hand (x,y in the picture, x,y on the straight view of the raw shape). The head's depth is set from the two side pictures, then every camera follows from the spots."""
from lmv import *; from scipy.optimize import least_squares; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
PIN=dict(
front=[447,530,482,487, 380,520,417,478, 512,520,545,478, 362,610,388,588, 535,610,558,590, 447,607,480,588, 447,570,480,549, 447,660,480,638, 447,750,480,704, 265,378,318,368, 275,440,325,410, 410,385,440,365, 485,385,518,368, 632,378,643,365, 622,440,640,405, 447,372,480,351, 200,372,238,342, 700,372,727,342, 220,508,245,494, 668,512,690,492, 447,60,480,46],
left=[130,497,124,462, 172,535,164,489, 178,612,165,590, 240,731,225,702, 545,348,500,341, 487,527,470,497, 598,420,558,385, 477,430,457,420, 503,358,470,351, 480,86,470,34, 716,400,818,400, 345,180,355,176, 318,360,318,348],
right=[808,522,834,458, 783,545,798,490, 725,625,795,590, 690,726,730,702, 410,362,440,341, 457,533,478,497, 373,385,402,380, 470,440,510,430, 473,376,500,351, 430,90,470,34, 211,400,141,400, 613,190,610,172, 615,360,650,348],
back=[385,147,480,52, 127,392,228,344, 152,568,255,488, 594,392,732,344, 566,578,694,485, 350,515,480,478, 352,730,480,672, 205,730,335,662, 500,730,603,655])
CY,CZ=.16,-.055
def outline():
    """Radius of the head's outline around the ear in the two side pictures, by angle (0 = forward, 90 = up, 180 = back)."""
    R=[]; th=np.radians(np.arange(5,216,2.)); 
    for k,(ex,cr,u,sg) in dict(left=(540,82,435,-1),right=(420,85,430,1)).items():
        a=mask(k)>127; a=cv2.morphologyEx(a.astype(np.uint8),cv2.MORPH_OPEN,np.ones((25,25))); ey=cr+(.997-CY)*u; r=np.arange(0,520)[:,None]; x=ex+sg*r*np.cos(th); y=ey-r*np.sin(th); h=a[y.astype(int).clip(0,959),x.astype(int).clip(0,959)]>0; R.append(np.array([np.nonzero(h[:,i])[0].max()/u for i in range(len(th))]))
    return th,np.array(R)
def bend(X,V0):
    th,R=outline(); r_=R.mean(0); r_=np.convolve(np.pad(r_,4,'edge'),np.ones(9)/9,'valid'); y,z=V0[:,1]-CY,V0[:,2]-CZ; t=np.arctan2(y,z); t=np.where(t<-np.pi*.6,t+2*np.pi,t); d=np.hypot(y,z); i=np.round((t-th[0])/(th[1]-th[0])).astype(int); s0=np.array([np.percentile(d[(np.abs(i-j)<=1)],99.8) for j in range(len(th))]); s0=np.convolve(np.pad(s0,4,'edge'),np.ones(9)/9,'valid'); k=r_/s0; print('scale by angle',dict(zip(np.degrees(th[::12]).round().astype(int).tolist(),k[::12].round(2).tolist())))
    ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); y,z=X[:,1]-CY,X[:,2]-CZ; t=np.arctan2(y,z); t=np.where(t<-np.pi*.6,t+2*np.pi,t); td=np.degrees(t); g=np.interp(t,th,k); w=ss(18,42,td)*(1-ss(185,212,td)); low=np.where(z>0,1.06,k[(np.degrees(th)>180)&(np.degrees(th)<200)].mean()); low=1+(low-1)*ss(-.95,-.45,X[:,1]); gz=low*(1-w)+g*w; gy=1*(1-w)+g*w; O=X.copy(); f=ss(0,.35,np.hypot(y,z)); O[:,1]=CY+y*(1+(gy-1)*f); O[:,2]=CZ+z*(1+(gz-1)*f); return O
if __name__=='__main__':
    ry=RI(m); P3={}
    for k,v in PIN.items():
        q=np.array(v,float).reshape(-1,4); A=axes(np.array([Y0[k],0,0])); xy=np.c_[(q[:,2]/960-.5)/.47,(.5-q[:,3]/960)/.47,np.full(len(q),3.)]@A; d=np.tile(-A[2],(len(q),1)); loc,ri,_=ry.intersects_location(xy,d,multiple_hits=False); X=np.full((len(q),3),np.nan); X[ri]=loc; bad=np.isnan(X[:,0]); 
        if bad.any(): 
            from scipy.spatial import cKDTree
            pv=proj(np.array([Y0[k],0,0,0,.47,0,0.]),V)[:,:2]*960; front=(V@A.T)[:,2]>-.2; X[bad]=V[front][cKDTree(pv[front]).query(q[bad,2:])[1]]
        P3[k]=X; print(k,'missed',bad.sum())
    V2=bend(V,V); trimesh.Trimesh(V2,F,process=False).export('../out/hd_2.ply'); out={}; LM={}
    for k,X in P3.items():
        X=X.copy(); X=bend(X,V); q=np.array(PIN[k],float).reshape(-1,4)[:,:2]/960; f=lambda p:np.r_[((proj(p,X)[:,:2]-q)*100).ravel(),(p[0]-Y0[k])*4,(p[1]-.05)*4,p[2]*6,(p[3]-.12)*15]
        r=least_squares(f,[Y0[k],.05,0,.12,.45,0,0],loss='soft_l1'); p=r.x; e=np.linalg.norm(proj(p,X)[:,:2]-q,axis=1)*960; print(k,p.round(3),'off by',e.round(0)); out[k]=p.tolist(); LM[k]=np.c_[q*960,proj(p,X)[:,:2]*960].round(1).ravel().tolist()
    json.dump(out,open('cams.json','w')); json.dump(LM,open('pins.json','w'))
