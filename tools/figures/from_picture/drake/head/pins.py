"""Spots read off the pictures by hand (x,y in the picture, x,y on the straight view of the raw shape). The head's depth is set from the two side pictures, then every camera follows from the spots."""
from lmv import *; from scipy.optimize import least_squares; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
PIN=dict(
front=[317,548,480,590, 317,645,482,658, 320,697,482,706, 215,650,365,660, 420,650,597,660, 247,525,412,562, 390,525,548,560, 200,397,350,453, 440,395,610,447, 195,338,345,402, 445,338,602,394, 45,392,185,410, 80,575,235,598, 595,390,765,410, 558,572,712,598, 318,850,480,857, 228,30,385,35, 405,30,567,35, 110,105,275,118, 530,105,685,118, 45,265,190,290, 588,265,765,290],
left=[28,515,78,545, 125,530,168,560, 66,603,122,628, 150,640,198,660, 80,668,138,690, 90,770,138,770, 90,365,137,388, 165,402,205,442, 490,380,530,408, 458,580,487,603, 543,450,585,480, 440,490,470,520, 450,15,500,30, 765,300,863,330, 100,250,150,260, 150,140,190,150, 200,838,230,855, 295,835,350,852],
right=[845,515,880,545, 748,530,792,560, 808,600,838,625, 725,640,763,655, 797,668,822,688, 787,765,822,770, 783,365,825,390, 705,405,755,442, 385,380,430,408, 415,580,475,603, 322,440,377,470, 440,15,460,30, 113,320,97,345, 765,230,808,255, 730,140,770,150, 660,838,700,855, 590,835,605,855],
back=[60,390,195,405, 605,388,765,405, 95,585,238,598, 560,583,705,598, 240,25,390,35, 420,25,570,35, 115,100,275,118, 545,100,685,118, 58,260,190,290, 608,260,770,290, 330,530,480,540, 265,540,390,540, 395,540,562,540])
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
