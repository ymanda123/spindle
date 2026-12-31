"""Spots read off the pictures by hand (x,y in the picture, x,y on the straight view of the raw shape). The head's depth is set from the two side pictures, then every camera follows from the spots."""
from lmv import *; from scipy.optimize import least_squares; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
PIN=dict(
front=[268,483,380,483, 472,483,580,483, 366,580,480,588, 366,605,480,605, 315,585,428,590, 415,585,530,590, 292,680,415,655, 440,680,545,655, 366,640,480,622, 366,680,480,655, 366,742,480,702, 366,808,480,785, 330,460,447,455, 405,460,515,455, 215,420,305,430, 530,420,655,430, 366,255,480,278, 135,430,225,400, 607,430,733,400, 165,560,250,580, 578,560,705,580, 366,70,480,32, 205,475,320,478, 530,475,640,478],
left=[155,455,270,470, 55,585,155,580, 140,585,220,590, 185,665,272,660, 105,625,205,630, 160,780,270,775, 205,818,315,798, 440,425,525,392, 425,590,500,585, 490,490,577,470, 415,500,500,490, 85,240,185,240, 680,350,800,350, 430,65,520,30, 600,640,710,600, 70,430,175,420],
right=[555,470,700,470, 655,600,800,580, 575,600,740,590, 520,680,690,662, 620,635,760,625, 520,815,645,798, 240,410,440,395, 270,550,470,585, 205,480,385,480, 265,480,460,490, 640,250,775,250, 345,65,430,30, 40,350,155,330, 130,600,248,600],
back=[325,80,480,32, 75,405,228,400, 583,405,735,400, 145,640,265,585, 535,640,700,585, 320,590,480,580, 75,310,222,290, 585,310,738,290, 325,650,480,630])
WX=.96
def bend(X,V0): O=X.copy(); O[:,0]*=WX; return O
if __name__=='__main__':
    ry=RI(m); P3={}
    for k,v in PIN.items():
        q=np.array(v,float).reshape(-1,4); A=axes(np.array([Y0[k],0,0])); xy=np.c_[(q[:,2]/960-.5)/.47,(.5-q[:,3]/960)/.47,np.full(len(q),3.)]@A; d=np.tile(-A[2],(len(q),1)); loc,ri,_=ry.intersects_location(xy,d,multiple_hits=False); X=np.full((len(q),3),np.nan); X[ri]=loc; bad=np.isnan(X[:,0]); 
        if bad.any(): 
            from scipy.spatial import cKDTree
            pv=proj(np.array([Y0[k],0,0,0,.47,0,0.]),V)[:,:2]*960; front=(V@A.T)[:,2]>-.2; X[bad]=V[front][cKDTree(pv[front]).query(q[bad,2:])[1]]
        P3[k]=X; print(k,'missed',bad.sum())
    V2=bend(V,V)
    # the open mouth came out as ridges: laid smooth, the picture brings lips and teeth
    import scipy.sparse as sp; e=m.edges_unique; n=len(V2); W_=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr(); W_=sp.diags(1/np.maximum(np.asarray(W_.sum(1)).ravel(),1))@W_
    q=np.hypot(V2[:,0]/.21,(V2[:,1]+.42)/.125); k=(np.clip(1.25-q,0,.35)/.35)[:,None]*(V2[:,2]>.25)[:,None]
    for _ in range(22): V2=V2+k*.6*(W_@V2-V2)
    k=np.clip(1.3-np.hypot(V2[:,0]/.3,(V2[:,1]+.36)/.22),0,.4)[:,None]/.4*(V2[:,2]>.2)[:,None]
    for _ in range(0): V2=V2+k*.5*(W_@V2-V2)
    trimesh.Trimesh(V2,F,process=False).export('../out/hd_2.ply'); out={}; LM={}
    for k,X in P3.items():
        X=X.copy(); X=bend(X,V); q=np.array(PIN[k],float).reshape(-1,4)[:,:2]/960; f=lambda p:np.r_[((proj(p,X)[:,:2]-q)*100).ravel(),(p[0]-Y0[k])*4,(p[1]-.05)*4,p[2]*6,(p[3]-.12)*15]
        r=least_squares(f,[Y0[k],.05,0,.12,.45,0,0],loss='soft_l1'); p=r.x; e=np.linalg.norm(proj(p,X)[:,:2]-q,axis=1)*960; print(k,p.round(3),'off by',e.round(0)); out[k]=p.tolist(); LM[k]=np.c_[q*960,proj(p,X)[:,:2]*960].round(1).ravel().tolist()
    json.dump(out,open('cams.json','w')); json.dump(LM,open('pins.json','w'))
