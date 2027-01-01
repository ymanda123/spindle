"""Spots read off the pictures by hand (x,y in the picture, x,y on the straight view of the raw shape). The head's depth is set from the two side pictures, then every camera follows from the spots."""
from lmv import *; from scipy.optimize import least_squares; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
PIN=dict(
front=[337,508,480,530, 285,495,430,515, 390,495,530,515, 245,560,378,572, 430,560,575,572, 337,632,480,648, 337,540,480,548, 337,718,480,738, 200,220,305,265, 160,300,255,335, 140,385,245,420, 548,262,645,270, 560,322,680,335, 575,400,690,420, 350,82,480,110, 335,215,480,240],
left=[62,492,162,505, 100,525,187,540, 92,552,183,562, 103,628,190,625, 130,690,225,700, 180,722,260,738, 425,420,490,458, 375,555,455,590, 455,465,530,480, 128,235,235,240, 95,370,185,380, 320,370,320,405, 465,370,520,400, 250,720,335,735, 400,80,500,108],
right=[658,500,798,505, 615,528,770,540, 632,560,775,562, 620,640,770,625, 595,690,735,700, 545,722,700,738, 300,420,465,460, 345,550,500,588, 268,475,432,480, 585,235,725,240, 628,372,775,380, 400,375,615,410, 258,370,420,395, 475,715,625,737, 320,80,460,108],
back=[275,155,400,195, 430,155,550,195, 268,260,400,300, 430,260,560,300, 270,345,400,395, 430,345,550,395, 355,75,480,110, 105,300,195,305, 615,300,755,305])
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
    q=np.hypot(V2[:,0]/.27,(V2[:,1]+.27)/.17); k=(np.clip(1.25-q,0,.35)/.35)[:,None]*(V2[:,2]>.25)[:,None]
    for _ in range(90): V2=V2+k*.6*(W_@V2-V2)
    k=np.clip(1.5-np.hypot(V2[:,0]/.33,(V2[:,1]+.24)/.25),0,.5)[:,None]/.5*(V2[:,2]>.2)[:,None]
    for _ in range(20): V2=V2+k*.5*(W_@V2-V2)
    trimesh.Trimesh(V2,F,process=False).export('../out/hd_2w.ply'); out={}; LM={}
    for k,X in P3.items():
        X=X.copy(); X=bend(X,V); q=np.array(PIN[k],float).reshape(-1,4)[:,:2]/960; f=lambda p:np.r_[((proj(p,X)[:,:2]-q)*100).ravel(),(p[0]-Y0[k])*4,(p[1]-.05)*4,p[2]*6,(p[3]-.11)*120]
        r=least_squares(f,[Y0[k],.05,0,.12,.45,0,0],loss='soft_l1'); p=r.x; e=np.linalg.norm(proj(p,X)[:,:2]-q,axis=1)*960; print(k,p.round(3),'off by',e.round(0)); out[k]=p.tolist(); LM[k]=np.c_[q*960,proj(p,X)[:,:2]*960].round(1).ravel().tolist()
    from trimesh import load; M2=load('../out/hd_2.ply',process=False); r2=RI(M2); pf=np.array(out['front']); Af=axes(pf); o=np.array([0,0,1/pf[3]])@Af
    for k,sd,px in(('left',(430,560),(184,566)),('left',(462,575),(212,566)),('left',(390,495),(118,520)),('right',(245,560),(540,566)),('right',(215,575),(512,566)),('right',(290,495),(604,520))):
        q=np.array(sd,float)/960; d=np.array([(q[0]-.5-pf[5])/pf[4],(.5+pf[6]-q[1])/pf[4],-1/pf[3]]); d=(d/np.linalg.norm(d))@Af; X=r2.intersects_location(o[None],d[None],multiple_hits=False)[0][:1]; e=proj(np.array(out[k]),X)[0,:2]*960; print(k,'mouth',px,'->',e.round()); LM[k]+=[*map(float,px),*e.round(1).tolist()]
    json.dump(out,open('cams.json','w')); json.dump(LM,open('pins.json','w'))
