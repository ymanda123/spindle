"""The closed mouth of the finished head shape opens into the yell drawn by yell.py: the lips part along their line, the jaw swings down, and lips, teeth and throat are built."""
import sys; sys.path.insert(0,'/tmp/tr/body'); from fit import *; import see; from scipy.interpolate import RBFInterpolator as RB, griddata; from scipy.spatial import cKDTree
H=trimesh.load('out/hd_old.ply',process=False); V=np.asarray(H.vertices).copy(); N=np.asarray(H.vertex_normals); FO=np.load('/tmp/tr_v2/head/flow.npz'); C=json.load(open('head/cams.json')); SC=json.load(open('head/scale.json')); S=960; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); k=1.379
sm=lambda F,q:np.stack([cv2.remap(F[...,i].astype(np.float32),q[:,0].astype(np.float32).reshape(-1,1)[:30000*0+len(q)].reshape(1,-1)[:, :1] if 0 else (q[:,0]).astype(np.float32).reshape(-1,1).clip(0,959),q[:,1].astype(np.float32).reshape(-1,1).clip(0,959),cv2.INTER_LINEAR) for i in(0,1)],-1) if len(q)<32000 else np.concatenate([sm(F,a) for a in np.array_split(q,len(q)//30000+1)])
p=np.array(C['front']); q=proj(p,V); qc=q[:,:2]*S; D0=sm(FO['front'],qc).reshape(-1,2); pd=(qc+D0+.5)*SC['front']/k      # where every vertex lies in the close-up (d units)
stay=np.float64([300,560,300,420,480,420,660,420,672,560,483,560,415,545,550,545,300,640,664,640,240,560,720,560,240,800,730,800,480,940,300,940,660,940,60,600,900,600,60,60,900,60,483,60,210,700,770,700,410,925,560,925,483,470,420,500,545,500]).reshape(-1,2)
both=[400,650,372,680, 568,650,597,684, 335,705,345,752, 630,705,624,752, 350,640,335,650, 620,640,632,652]
up=[483,610,483,602, 440,620,428,616, 530,620,540,615, 483,655,483,644, 440,655,425,652, 530,655,545,652]; lo=[483,658,483,748, 440,658,425,736, 530,658,545,738, 483,712,483,784, 430,700,415,768, 540,700,555,768, 483,792,483,856, 400,765,405,830, 565,765,560,830]
def field(m): m=np.float64(m).reshape(-1,4); return RB(np.r_[stay,m[:,:2]],np.r_[stay*0,m[:,2:]-m[:,:2]],kernel='thin_plate_spline',smoothing=.5)
U,L=field(both+up),field(both+lo); fr_=np.nonzero(V[:,2]>-.15)[0]; dU,dL=np.zeros((len(V),2)),np.zeros((len(V),2)); dU[fr_]=U(pd[fr_]); dL[fr_]=L(pd[fr_])
x,y=pd.T; seam=np.interp(x,[380,400,440,483,530,568,590],[652,651,655,653,655,651,652]); bey=np.maximum(np.maximum(400-x,x-568),0); wd=.01+bey*1.1; tl=ss(-1,1,(y-seam)/wd); dd=dU*(1-tl)[:,None]+dL*tl[:,None]
ear=.0; w=ss(-.12,.22,V[:,2]); w=w*(1-ss(.03,.10,np.where((N[:,1]<-2),1,0))); un=k/SC['front']/(p[4]*S); A=axes(p); dy=-dd[:,1]*un; dx=dd[:,0]*un; dz=np.where(dy<0,0.65*dy*tl,0)-.35*np.abs(dx)*(np.abs(x-483)>60); chain=ss(-.50,-.62,V[:,1]); w=w*(1-chain)*(1-.92*ss(792,810,pd[:,1])); nV=V+(np.c_[dx,dy,dz]*w[:,None])@A
# cut along the lip line
side=y>seam; f=H.faces; near=(x>400)&(x<568)&(np.abs(y-seam)<30)&(V[:,2]>.2)&(N[:,2]>-2); cr=(side[f].any(1)&~side[f].all(1))&near[f].all(1); zl=np.median(V[near&(np.abs(y-seam)<6),2]); print('cut',cr.sum(),'lip depth',round(zl,3))
# the fold where the lips met goes too: whatever lies deep behind the lip line inside the opening
M=trimesh.Trimesh(nV,f[~cr],process=False); 
ed=M.edges_sorted; u,cnt=np.unique(ed,axis=0,return_counts=True); be=u[cnt==1]; be=be[(near[be]).all(1)]; print('rim edges',len(be),'before',(np.unique(H.edges_sorted,axis=0,return_counts=True)[1]==1).sum())
import networkx as nx
G_=nx.Graph(); G_.add_edges_from(be.tolist()); cs=sorted(nx.connected_components(G_),key=len,reverse=True); print('loops',[len(c) for c in cs][:6]); L0=G_.subgraph(cs[0]).copy(); pos=np.asarray(M.vertices).copy(); idx=np.array(sorted(cs[0]))
nb=[list(L0[i]) for i in idx]
o0=pos.copy()
for it in range(14): pos[idx]=np.array([.4*pos[i]+.6*pos[n].mean(0) for i,n in zip(idx,nb)])
rt=cKDTree(o0[idx]); d_,j_=rt.query(pos,k=8,workers=4); mv_=pos[idx]-o0[idx]; gg=np.exp(-(d_/.012)**2)+1e-12; near_=d_[:,0]<.04; sel=near_&~np.isin(np.arange(len(pos)),idx); pos[sel]+=((mv_[j_]*gg[...,None]).sum(1)/gg.sum(1)[:,None])[sel]*np.exp(-(d_[sel,0]/.015)**2)[:,None]
M=trimesh.Trimesh(pos,M.faces,process=False); nV=pos; d_all=nV-V; M.export('out/hd_1.ply')
cy=nx.cycle_basis(L0); loop=max(cy,key=len); print('rim loop',len(loop))
jw=np.clip(np.linalg.norm(d_all,axis=1)/.05,0,1)*(V[:,2]>.12)*(pd[:,1]<905)*(pd[:,1]>560)*(1-ss(794,806,pd[:,1])); np.savez('mouth.npz',jw=jw,loop=np.array(loop),nV=nV,d=d_all)
# where each picture spot of the new pictures lies on the new shape
out={}; Ys=dict(left=('left',),right=('right',))
src=open('/tmp/y/sides.py').read(); g={}; exec(src[:src.index("cv2.imwrite(f'{n}.png'")]+"return s,d\n"+src[src.index("l=side("):src.index("g=np.zeros")],g)
def fwd(n):
    if n=='front': return None
    s,d=g['l'] if n=='left' else g['r']; return RB(s,d-s,kernel='thin_plate_spline',smoothing=.5)
for n in C:
    if n=='back': out[n]=FO[n]; continue
    pc=np.array(C[n]); a=proj(pc,V)[:,:2]*S; nn=N@axes(pc).T; ok=np.nonzero(nn[:,2]>.05)[0]; ok=ok[(np.linalg.norm(dd,axis=1)[ok]>.2)]; pn=(a[ok]+sm(FO[n],a[ok]).reshape(-1,2)+.5)*SC[n]
    d=dd[ok]*k if n=='front' else fwd(n)(pn)
    b=proj(pc,nV)[ok,:2]*S; pf=(pn+d)/SC[n]-.5; F_=FO[n].astype(np.float32).copy(); yy,xx=np.mgrid[:S:3,:S:3]; G=griddata(b,pf-b,(xx,yy),method='linear'); G=cv2.resize(np.nan_to_num(G,nan=1e6).astype(np.float32),(S,S),interpolation=cv2.INTER_NEAREST); m_=(np.abs(G)<200).all(2)
    # only where the shape moved
    mv=np.zeros((S,S),np.float32); bi=b[np.linalg.norm(dd,axis=1)[ok]>2.5].astype(int).clip(0,S-1); mv[bi[:,1],bi[:,0]]=1; mv=cv2.dilate(mv,np.ones((9,9))); mv=cv2.GaussianBlur(mv,(0,0),6)*m_; F_=F_*(1-mv[...,None])+np.where(m_[...,None],G,0)*mv[...,None]; F_=cv2.GaussianBlur(F_,(0,0),1.5); out[n]=F_.astype(np.float16); print(n,'moved',mv.mean().round(3))
np.savez('head/flow.npz',**out)
