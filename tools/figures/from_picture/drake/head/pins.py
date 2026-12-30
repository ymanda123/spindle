"""Spots read off the pictures by hand (x,y in the picture, x,y on the straight view of the raw shape). The head's depth is set from the two side pictures, then every camera follows from the spots."""
from lmv import *; from scipy.optimize import least_squares; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
PIN=dict(
front=[383,560,480,548, 383,607,480,590, 297,570,413,553, 460,570,545,553, 248,428,356,432, 512,428,604,432, 383,703,480,658, 255,705,362,670, 490,705,598,670, 383,765,480,738, 383,918,480,885, 75,405,180,400, 700,400,785,400, 103,600,215,598, 675,600,740,598, 260,45,362,25, 520,45,596,25, 78,290,180,295, 705,290,778,295],
left=[55,520,72,545, 105,570,125,578, 125,402,138,388, 205,418,205,420, 103,663,130,655, 98,632,108,615, 104,690,113,690, 200,868,210,870, 115,780,130,790, 565,395,535,397, 510,605,485,605, 615,470,583,460, 515,495,490,490, 850,330,888,330, 500,15,480,10, 190,155,180,155],
right=[893,545,887,545, 830,590,825,578, 832,410,822,390, 735,435,755,420, 848,675,830,655, 858,645,852,615, 845,705,845,690, 740,893,735,872, 833,800,825,790, 370,405,430,397, 418,615,477,605, 308,480,378,460, 425,520,468,500, 83,330,68,330, 430,22,450,10],
back=[85,452,170,397, 725,458,790,397, 140,658,215,605, 660,668,745,605, 260,45,355,30, 545,45,593,30, 400,850,480,740])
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
    out={}; LM={}
    for k,X in P3.items():
        X=X.copy(); q=np.array(PIN[k],float).reshape(-1,4)[:,:2]/960; f=lambda p:np.r_[((proj(p,X)[:,:2]-q)*100).ravel(),(p[0]-Y0[k])*4,(p[1]-(.35 if k=='back' else .05))*4,p[2]*6,(p[3]-.12)*15]
        r=least_squares(f,[Y0[k],.35 if k=='back' else .05,0,.12,.45,0,0],loss='soft_l1'); p=r.x; e=np.linalg.norm(proj(p,X)[:,:2]-q,axis=1)*960; print(k,p.round(3),'off by',e.round(0)); out[k]=p.tolist(); LM[k]=np.c_[q*960,proj(p,X)[:,:2]*960].round(1).ravel().tolist()
    json.dump(out,open('cams.json','w')); json.dump(LM,open('pins.json','w'))
