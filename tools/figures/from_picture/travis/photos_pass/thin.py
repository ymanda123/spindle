"""Dense shape -> light mesh with the dense shape's own normals. The head keeps far more of its triangles than the body. Braids and chains join as they are."""
import trimesh,fast_simplification as f,numpy as np; from scipy.spatial import cKDTree
m=trimesh.load('out/full.ply',process=False); J=np.load('join.npz'); R,s,t=J['R'],float(J['s']),J['t']; hd=J['part']>.5; Vs,Fs,Ns=[],[],[]; n0=0
for part,keep,it in((False,38000,6),(True,56000,3)):
    F=m.faces[(hd==part)[m.faces].all(1)]; u=np.unique(F); mp=np.full(len(m.vertices),-1); mp[u]=np.arange(len(u)); q=trimesh.Trimesh(m.vertices[u],mp[F],process=False); trimesh.smoothing.filter_taubin(q,lamb=.5,nu=.52,iterations=it); v,tr=f.simplify(np.asarray(q.vertices,np.float32),q.faces,1-keep/len(q.faces),agg=2); d,i=cKDTree(q.vertices).query(v,k=5,workers=4); n=np.asarray(q.vertex_normals)[i].mean(1); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; Vs.append(v); Fs.append(tr+n0); Ns.append(n); n0+=len(v); print(part,len(v),len(tr))

# the face makes room for the glasses
W_=np.load('wrap.npz'); q=(Vs[1]-t)@R/s; a=np.abs(q[:,0]-float(W_['xc'])); base=W_['c'][0]+W_['c'][1]*a**2+W_['c'][2]*a**4+float(W_['k']); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); k=(1-ss(.35,.40,a))*ss(.105,.135,q[:,1])*(1-ss(.305,.335,q[:,1]))*(q[:,2]>.4)*ss(.045,.10,a+.5*(q[:,1]-.19).clip(0)); over=(q[:,2]-(base-.012)).clip(0); q[:,2]-=over*k; Vs[1]=(s*q@R.T+t).astype(np.float32); print('pressed',(over*k).max().round(3))
# the old legs go where the leather sits
B=np.concatenate(Vs); FF=np.concatenate(Fs); P=np.load('pants.npz'); x,y,z=B.T; arm=((z>.02)&(y>-.23)&(z>.045+.6*np.clip(-.12-y,0,1)*(np.abs(x)>.18)))|((y>.0)&(z>-.005))|((np.abs(x)>.13+.9*np.clip(-z,0,1))&(z>-.115)&(y>.03))
an=np.arctan2(x,z+.2); belt=.079-.013*np.cos(an); d=cKDTree(P['U']).query(B)[0]; gone=(d<.035)&(y<belt+.004)&(y>-.815)&~arm; FF=FF[~gone[FF].all(1)]; print('legs out',gone.sum()); u=np.unique(FF); mp=np.full(len(B),-1); mp[u]=np.arange(len(u)); Vs=[B[u]]; Ns=[np.concatenate(Ns)[u]]; Fs=[mp[FF]]; n0=len(u)
nm=len(FF); nv=n0; b=np.load('braids.npz'); c=np.load('chains.npz'); h=np.load('bits_head.npz'); w=np.load('bits_body.npz')
pv,pf=f.simplify(P['V'].astype(np.float32),P['F'],1-34000/len(P['F']),agg=2); d,i=cKDTree(P['V']).query(pv,k=3); pn=P['N'][i].mean(1); pn/=np.linalg.norm(pn,axis=1,keepdims=True)
H=lambda q:s*q@R.T+t; o=nv; parts=[(b['V'],b['F'],b['N'],b['h'],None,-1),(pv,pf,pn,None,None,-2),(H(c['V']),c['F'],c['N']@R.T,None,c['uv'],c['kind']),(H(h['V']),h['F'],h['N']@R.T,None,h['uv'],h['kind']),(w['V'],w['F'],w['N'],None,w['uv'],w['kind'])]; HH,CU,KD=[np.zeros(nv)],[np.zeros((nv,2))],[np.full(nv,-1)]; cnt=[nm]
for V_,F_,N_,h_,u_,k_ in parts: n=len(V_); Vs.append(V_); Fs.append(F_+o); Ns.append(N_); HH.append(np.zeros(n) if h_ is None else h_); CU.append(np.zeros((n,2)) if u_ is None else u_); KD.append(np.full(n,k_) if np.isscalar(k_) else k_); o+=n; cnt.append(cnt[-1]+len(F_))
neck=np.concatenate([np.full(len(q[0]),int(i==2)) for i,q in enumerate(parts)]); wr=w['V'][(w['kind']==1)|((w['kind']==0)&(w['V'][:,2]>.0)&(w['V'][:,0]>.05))]
np.savez('thin.npz',V=np.concatenate(Vs),F=np.concatenate(Fs),N=np.concatenate(Ns),main=nm,nv=nv,np0=cnt[1],nb=cnt[2],h=np.concatenate(HH),cuv=np.concatenate(CU),kind=np.concatenate(KD),neck=np.r_[np.zeros(nv),neck],wrist=wr); print('all',cnt)
