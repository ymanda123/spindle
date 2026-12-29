"""The soft old hands and forearms come off below the elbow; MakeHuman's take their place and grow out of the old arm.
In: sculpt.npz, join.npz (after eyes.py), hands.npz. Out: the same, J['limb'] = 1 on the new skin, J['luv'] = its place on MakeHuman's own skin picture; wrists.json"""
import numpy as np,trimesh,json; from scipy import sparse as sp; from scipy.sparse.csgraph import connected_components as cc; from scipy.spatial import cKDTree; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
from field import ss
J=dict(np.load('join.npz')); D=np.load('sculpt.npz'); V,F=D['V'],D['F']; H=np.load('hands.npz'); C0,AX=H['c'],H['ax']; E0=np.array([.262,.155,-.085]); OW=np.array([.146,-.05,.135]); CUT=.30
body=J['part']<.5; sg=np.where(V[:,0]<0,-1,1); Q=V*np.c_[sg,np.ones((len(V),2))]; ax=OW-E0; Lo=np.linalg.norm(ax); ax/=Lo; u=((Q-E0)@ax)/Lo; d=np.linalg.norm(Q-E0-np.clip(u,0,1.0)[:,None]*Lo*ax,axis=1)
NA=np.array([(H['wr'][1]-E0)/np.linalg.norm(H['wr'][1]-E0),(H['wr'][0]*[-1,1,1]-E0)/np.linalg.norm(H['wr'][0]*[-1,1,1]-E0)]); NL=np.array([np.linalg.norm(H['wr'][1]-E0),np.linalg.norm(H['wr'][0]*[-1,1,1]-E0)]); sd=(V[:,0]<0).astype(int); un_=((Q-E0)*NA[sd]).sum(1)/NL[sd]; fore=(un_>CUT)&(d<.135)&(u<1.2)&(u>.12); hand=(V[:,2]>.135)&(V[:,1]<.03)&(np.abs(V[:,0])<.24)&(V[:,1]>-.30)&(un_>CUT)
c=body&(fore|hand); e=np.r_[F[:,:2],F[:,1:]]; e=e[c[e].all(1)]; n_,lab=cc(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(V),len(V))),False); seed=lab[np.nonzero(c&(V[:,2]>.22)&(V[:,1]<0))[0]]; g=np.bincount(seed).argmax(); out=c&np.isin(lab,np.unique(seed)); print('old hands',out.sum(),'of',c.sum(),V[out].min(0).round(3),V[out].max(0).round(3))
hm=trimesh.Trimesh(V,F[body[F].all(1)],process=False); ry=RI(hm); Vs,Fs,Us,Gs=[],[],[],[]; o=0; wr={}
for i,s in((0,-1),(1,1)):
    # one finer step, keeping MakeHuman's picture coordinates
    m=trimesh.Trimesh(np.asarray(H[f'V{i}']),H[f'F{i}'],process=False); uv=H[f'U{i}']; v2,f2=trimesh.remesh.subdivide_loop(m.vertices,m.faces,1); _,uf=trimesh.remesh.subdivide(m.vertices,m.faces)[:2] if False else (None,None); t=cKDTree(m.vertices); dd,j=t.query(v2,k=3); w=1/(dd+1e-6)**2; near=(np.linalg.norm(uv[j]-uv[j[:,:1]],axis=2)<.05); w=w*near; w/=w.sum(1,keepdims=True); U2=(uv[j]*w[...,None]).sum(1); G2=(H[f'G{i}'][j]*w).sum(1); tg=trimesh.Trimesh(v2,f2,process=False); fn_=tg.vertex_normals; ge=tg.edges_unique; gA=sp.coo_matrix((np.ones(2*len(ge)),(np.r_[ge[:,0],ge[:,1]],np.r_[ge[:,1],ge[:,0]])),(len(v2),)*2).tocsr(); gA=sp.diags(1/np.maximum(np.asarray(gA.sum(1)).ravel(),1))@gA
    for _ in range(8): G2=.5*G2+.5*(gA@G2)
    P=v2+fn_*(.0045*ss(.42,.58,G2))[:,None]
    E1=E0*[s,1,1]; W1=H['wr'][i]; a=W1-E1; L=np.linalg.norm(a); a/=L; 
    # the new forearm starts where the old elbow is: shift and widen it there until it lies on the old arm
    un=((P-E1)@a)/L; top=un<.55; ring=P[(un>CUT-.03)&(un<CUT+.06)]; cen=E1+a*L*CUT; oldc=np.array([]); 
    def centre(uu):
        p=E1+a*L*uu; b1=np.cross(a,[0,1,0]); b1/=np.linalg.norm(b1); b2=np.cross(a,b1); p=p.copy()
        for _ in range(4):
            an=np.linspace(0,2*np.pi,48,endpoint=False); dr=np.cos(an)[:,None]*b1+np.sin(an)[:,None]*b2; loc,ri,_=ry.intersects_location(np.repeat(p[None],48,0),dr,multiple_hits=False); r=np.linalg.norm(loc-p,axis=1); ok=r<.13; p=p+(loc[ok]-p).mean(0)
        return p
    us=np.array([CUT-.11,CUT-.02,CUT+.04,CUT+.10]); oc=np.array([centre(x) for x in us]); print('old arm centre',oc.round(3).tolist())
    nc=np.array([P[np.abs(un-x)<.05].mean(0) for x in us]); 
    k=1-ss(CUT+.02,.80,un); sh=np.stack([np.interp(un,us,(oc-nc)[:,q]) for q in range(3)],1); P=P+sh*k[:,None]
    ce=np.stack([np.interp(un,us,oc[:,q]) for q in range(3)],1); sel=np.nonzero(un<CUT+.22)[0]; r=P[sel]-ce[sel]; r-=(r@a)[:,None]*a; rn=np.linalg.norm(r,axis=1); loc,ri,_=ry.intersects_location(P[sel]-r,r/rn[:,None],multiple_hits=False); ro=rn.copy(); ro[ri]=np.linalg.norm(loc-(P[sel]-r)[ri],axis=1); ro=np.where((ro<.14)&(ro>.03),ro,rn); kk=1-ss(CUT+.04,CUT+.22,un[sel]); P[sel]+=r/rn[:,None]*((ro-rn)*kk)[:,None]
    keep=un>CUT-.11; ff=f2[keep[f2].all(1)]; low=ss(CUT-.02,CUT-.045,un)*0+(un<CUT-.01); rr=P-ce; P=P-np.where(low[:,None],rr*.012,0)
    q=np.unique(ff); mp=np.full(len(P),-1); mp[q]=np.arange(len(q)); Vs.append(P[q]); Us.append(U2[q]); Gs.append(G2[q]); Fs.append(mp[ff]+o); o+=len(q); at=W1-a*.030; wr[str(s)]=[at.tolist(),(a*.1).tolist()]
W=np.concatenate(Vs); Fn=np.concatenate(Fs); U=np.concatenate(Us); tm=trimesh.Trimesh(W,Fn,process=False); 
F0=F[~out[F].any(1)]; used=np.unique(F0); mp=np.full(len(V),-1); mp[used]=np.arange(len(used)); k=len(W)
def ext(a,new): return np.concatenate([a[used],new])
J['back']=ext(J['back'],np.zeros((k,3))); J['zone']=ext(J['zone'],np.zeros(k)); J['part']=ext(J['part'],np.zeros(k)); J['eye']=ext(J['eye'],np.zeros(k)); J['limb']=np.r_[np.zeros(len(used)),np.ones(k)]; J['luv']=np.r_[np.zeros((len(used),2)),U]; J['glove']=np.r_[np.zeros(len(used)),np.concatenate(Gs)]; J['V']=np.r_[V[used],W]; np.savez('join.npz',**J); np.savez('sculpt.npz',V=J['V'],F=np.r_[mp[F0],Fn+len(used)]); json.dump(wr,open('wrists.json','w')); print('new limbs',k,len(Fn),wr)
