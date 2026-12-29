import sys; sys.path.insert(0,"/tmp/ub/body")
"""Every picture onto the side it shows; the sharpest view of each spot wins, seams between views are softened."""
import sys; from see import *; from scipy.spatial import cKDTree; from scipy import ndimage as nd; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
D=np.load('thin.npz'); V,F,N=D['V'].astype(float),D['F'],D['N'].astype(float); T0=np.load('uv.npz'); F=T0['lv'].reshape(-1,3); U=T0['uv'].reshape(-1,3,2).copy(); U[...,1]=1-U[...,1]; Z=2048; J=np.load('join.npz') ; S=960
tid=np.full((Z,Z),-1,np.int32)
for i,t in enumerate(U*Z): cv2.fillConvexPoly(tid,np.round((t-.5)*16).astype(np.int32),i,shift=4)
y,x=np.nonzero(tid>=0); f=tid[y,x]; T=U[f]*Z; c=np.stack([x+.5,y+.5],1); v0,v1,v2=T[:,1]-T[:,0],T[:,2]-T[:,0],c-T[:,0]; d=v0[:,0]*v1[:,1]-v1[:,0]*v0[:,1]; d=np.where(np.abs(d)<1e-9,1e-9,d); b1=(v2[:,0]*v1[:,1]-v1[:,0]*v2[:,1])/d; b2=(v0[:,0]*v2[:,1]-v2[:,0]*v0[:,1])/d; B=np.clip(np.stack([1-b1-b2,b1,b2],1),0,1); B/=B.sum(1,keepdims=True)
X=(V[F[f]]*B[...,None]).sum(1); NN=(N[F[f]]*B[...,None]).sum(1); NN/=np.linalg.norm(NN,axis=1,keepdims=True)+1e-9; print('texels',len(X),'of the sheet %.0f%%'%(100*len(X)/Z/Z))
ry=RI(trimesh.Trimesh(V,F[:int(D['main'])],process=False)); isb=f>=int(D['main']); isc=f>=int(D['nb']); isp=(f>=int(D['np0']))&~isc; hb=(D['h'][F[f]]*B).sum(1); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def mp(a,qx,qy,i=cv2.INTER_LINEAR): return np.concatenate([cv2.remap(a,k[None,:,0],k[None,:,1],i,borderMode=cv2.BORDER_REPLICATE)[0] for k in np.array_split(np.c_[qx,qy].astype(np.float32),len(qx)//30000+1)])
pad=lambda im:cv2.copyMakeBorder(im[:S,:S],0,S-min(S,im.shape[0]),0,S-min(S,im.shape[1]),cv2.BORDER_REPLICATE)
def run_over(im,a,er):      # colours of the figure run a little past its outline
    e=cv2.distanceTransform((a>160).astype(np.uint8),cv2.DIST_L2,5); j=nd.distance_transform_edt(e<er,return_distances=False,return_indices=True); return im[j[0],j[1]],e

# where every spot was before the two pieces were eased together, and in the head's own space
kj=cKDTree(J['V']); dj,ij=kj.query(X,k=4,workers=4); wj=1/(dj+1e-4); wj/=wj.sum(1,keepdims=True); pt=(J['part'][ij]*wj).sum(1); hd=pt>.5; same=(J['part'][ij]==hd[:,None]); wj=wj*(same+1e-9); wj/=wj.sum(1,keepdims=True); off=(J['back'][ij]*wj[...,None]).sum(1); Xo=X+off; Xh=(Xo-J['t'])@J['R']/J['s']; Nh=NN@J['R']; HW=ss(.35,.65,pt); HW[isb]=0; pt[isb]=0; HWp=HW*(1-ss(-.60,-.68,Xh[:,1])*ss(-.05,.08,Xh[:,2])*(1-ss(.34,.42,np.abs(Xh[:,0]))))
P=[];W=[];Q=[];ED=[];names=[]; bias=dict(bfront=1,bback=.95,bleft=.80,bright=.80,hfront=1.35,hback=.85,hleft=1.0,hright=1.0)
for d_ in('body','head'):
    C=json.load(open(d_+'/cams.json')); FL=np.load(d_+'/flow.npz'); SC=json.load(open(d_+'/scale.json')); XX,NX=dict(body=(Xo,NN),head=(Xh,Nh))[d_]; GT=dict(body=(1-.97*HWp)*~isb,head=HWp)[d_]; RR,SS_=J['R'],float(J['s'])
    for k in C:
        nm=d_[0]+k; p=np.array(C[k]); A=axes(p); eye=np.array([0,0,1/p[3]])@A; tv=eye-XX; tv/=np.linalg.norm(tv,axis=1,keepdims=True); nv=(NX*tv).sum(1); tb=tv if d_=='body' else tv@RR.T; vis=np.zeros(len(X),bool); gate=GT>.001; fr=np.nonzero((nv>.03)&gate)[0]
        for j in np.array_split(fr,8): vis[j]=~ry.intersects_any(X[j]+NN[j]*.004+tb[j]*.003,tb[j])
        q=proj(p,XX); u,w_=q[:,0]*S,q[:,1]*S; zb=np.full((S,S),-9.); i=np.nonzero(vis)[0]; np.maximum.at(zb,(w_[i].astype(int).clip(0,S-1),u[i].astype(int).clip(0,S-1)),q[i,2]); zb=cv2.dilate(zb.astype(np.float32),np.ones((3,3))); R_=5 if k in('front','back') else 11; near=cv2.dilate(zb,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(R_,R_)))
        un=1 if d_=='body' else 1/SS_; clear=1-.95*ss(.02*un,.06*un,mp(near,u-.5,w_-.5)-q[:,2]); fl=FL[k].astype(np.float32); qx=u-.5+mp(fl[...,0],u-.5,w_-.5); qy=w_-.5+mp(fl[...,1],u-.5,w_-.5); H=SC[k]
        im=np.asarray(Image.open(f'{d_}/{k}_h.png').convert('RGB')); a=np.asarray(Image.open(f'{d_}/{k}_ha.png')); im,e=run_over(im,a,3*H); hx,hy=(qx+.5)*H-.5,(qy+.5)*H-.5; im=im.astype(np.float32); P.append(mp(im,hx,hy)/255); f4=max(1,H)*1.; sm=cv2.resize(cv2.GaussianBlur(cv2.resize(im,(im.shape[1]//4,im.shape[0]//4),interpolation=cv2.INTER_AREA),(0,0),(16 if d_=='head' else 7)*H/4),im.shape[1::-1]); Q.append(mp(sm,hx,hy)/255); e=mp(e,hx,hy)/H*(1 if d_=='body' else .4); inside=(hy>2)&(hy<im.shape[0]-3)&(hx>2)&(hx<im.shape[1]-3); ED.append(e)
        W.append(vis*inside*clear*ss(.05,.5,nv)*np.clip(nv,0,1)*(.1+.9*ss(1,7,e))*ss(-3,1,e)*bias[nm]*GT*(1-.93*ss(238,250,qx)*(1-ss(650,662,qx))*ss(248,258,qy)*(1-ss(360,372,qy)) if nm=='hfront' else 1)*((1-.95*ss(.25,.31,np.abs(Xh[:,0]))*ss(.28,.36,Xh[:,1])) if nm=='hfront' else 1)); names.append(nm); del im,sm
P=np.array(P); W=np.array(W); Q=np.array(Q)
# the pictures show the chains; the skin under the modelled ones must not
zn=(J['zone'][ij]*wj).sum(1)>.3; W[:,zn&~isb]=0; Cn=D['V'][D['neck']>0]; dall=cKDTree(D['V'][D['kind']>=0]).query(X,distance_upper_bound=.06,workers=4)[0]; dw=cKDTree(D['wrist']).query(X,distance_upper_bound=.05,workers=4)[0]; dc=cKDTree(Cn).query(X,distance_upper_bound=.13,workers=4)[0]
for i in range(len(P)):
    L_=P[i].mean(1); bad=(dc<.085)&~isb&(W[i]>0)&(L_>.27)&(P[i][:,0]<1.28*P[i][:,2]); 
    bad|=(dw<.022)&~isb&(W[i]>0)&(L_>.36)&(P[i][:,0]<1.25*P[i][:,2])
    gl=(HW>.5)&~isb&(Xh[:,2]>.10)&(Xh[:,1]>.10)&(Xh[:,1]<.297)&~((np.abs(Xh[:,0])<.12)&(Xh[:,1]<.165))&~((np.abs(Xh[:,0]+.02)<.085)&(Xh[:,1]>.262))&((Xh[:,2]>.42)|(Xh[:,1]>.215))&(np.abs(Xh[:,0])<.43)&(P[i][:,0]<1.42*P[i][:,2]); bad|=gl&(W[i]>0)
    if bad.any(): W[i][(cKDTree(X[bad]).query(X,distance_upper_bound=.012,workers=4)[0]<.011)&~isb]=0
r=np.random.default_rng(0); s=r.choice(len(X),60000,False); nn=cKDTree(X[s]); d4,i4=nn.query(X,k=4,workers=4); w4=1/(d4+.004); w4/=w4.sum(1,keepdims=True); ix=names.index
print({n:round(float((W[i]>.05).mean()),2) for i,n in enumerate(names)})
def spread(v): return (v[i4]*(w4[...,None] if v.ndim>1 else w4)).sum(1)
# light along the outlines comes off
for k in range(len(P)):
    e=ED[k]; inn=np.nonzero((W[k]>.05)&(e>14))[0]; inn=r.choice(inn,min(60000,len(inn)),False); c=np.log(Q[k][inn]+.02); dd,ii=cKDTree(np.c_[X[inn],.03*NN[inn]]).query(np.c_[X[s],.03*NN[s]],k=40,workers=4); g=np.exp(-((dd-dd[:,:1])/.03)**2); t_=(c[ii]*g[...,None]).sum(1)/g.sum(1)[:,None]; own=np.log(Q[k][s]+.02); df=t_-own; lum=df.mean(1,keepdims=True); df=(df-lum)+np.clip(lum,-1.1,.15); df*=(1-ss(7,22,e[s]))[:,None]*np.exp(-(dd[:,:1]/.12)**2); dn,jn=nn.query(X[s],k=12,workers=4); g_=np.exp(spread(df[jn].mean(1))); P[k]=(P[k]+.02)*g_-.02; Q[k]=(Q[k]+.02)*g_-.02
skin=lambda q:(q[...,0]>1.30*q[...,2])&(q.mean(-1)>.10)
for a_,b_ in [('hfront','bfront'),('bback','bfront'),('bleft','bfront'),('bright','bfront'),('hleft','hfront'),('hright','hfront'),('hback','bback')]:
    ia,ib=ix(a_),ix(b_); both=(W[ia]>.10)&(W[ib]>.10); sa,sb=skin(Q[ia]),skin(Q[ib]); m1=both&sa&sb
    if m1.sum()>1500: va,vb=np.median(Q[ia][m1],0),np.median(Q[ib][m1],0)
    else: va=np.median(Q[ia][sa&(W[ia]>.15)],0); vb=np.median(Q[ib][sb&(W[ib]>.15)],0)
    g=np.clip(vb/np.maximum(va,.01),.6,1.6); print(a_,m1.sum(),'skin',va.round(2),'->',vb.round(2)); t_=ss(1.1,1.4,Q[ia][:,0]/np.maximum(Q[ia][:,2],.01))*ss(.05,.12,Q[ia].mean(1)); gs=1+(g-1)*(.4 if a_=='hfront' else .85); f_=(1+(gs-1)*t_[:,None]); P[ia]*=f_; Q[ia]*=f_
    if a_[0]=='b':
        m2=both&~sa&~sb&(X[:,1]<0)&(X[:,1]>-.8)
        if m2.sum()>1500: g=np.clip(np.median(Q[ib][m2],0)/np.maximum(np.median(Q[ia][m2],0),.01),.6,1.7); t_=(X[:,1]<.12)*(1-ss(1.1,1.4,Q[ia][:,0]/np.maximum(Q[ia][:,2],.01)))*(1-ss(.35,.5,Q[ia].mean(1))); f_=1+(g-1)*t_[:,None]; P[ia]*=f_; Q[ia]*=f_; print('   denim',g.round(2))
w=W**np.where(HW>.5,9-5.5*ss(.25,.40,Xh[:,1]),4); tot=w.sum(0); conf=ss(.003,.03,W.max(0)); res=np.exp((np.log(P.clip(0)+.02)*w[...,None]).sum(0)/np.maximum(tot,1e-16)[:,None])-.02
print({n:'%.0f%%'%(100*((W.argmax(0)==i)&(W.max(0)>.02)).mean()) for i,n in enumerate(names)},'unseen %.0f%%'%(100*(conf<.5).mean())); lo_y=.7
# spots no picture shows: what lies beside them at the same height, a little darker where closed in
o=r.choice(np.nonzero(W.max(0)>.12)[0],120000,False); sc=np.array([1,1.6,1]); t=cKDTree(np.c_[X[o]*sc,.05*NN[o]]); un=np.nonzero(conf<.999)[0]; sm=r.choice(un,min(70000,len(un)),False); dd,ii=t.query(np.c_[X[sm]*sc,.05*NN[sm]],k=24,workers=4); ww=np.exp(-(dd/(dd[:,:1]+.012))**2*3); lr=np.log(res[o][ii].clip(0)+.02); md=np.median(lr[:,:15],1,keepdims=True); ww=ww*np.exp(-np.clip(lr.mean(2)-md.mean(2),0,9)/.25); fc=(lr*ww[...,None]).sum(1)/ww.sum(1)[:,None]
dr=r.normal(size=(32,3)); dr/=np.linalg.norm(dr,axis=1,keepdims=True); ao=np.zeros(len(sm))
for q_ in dr: ao+=~ry.intersects_any(X[sm]+NN[sm]*.006,q_+NN[sm]*1.02)
ao/=32; d5,i5=cKDTree(np.c_[X[sm],.05*NN[sm]]).query(np.c_[X[un],.05*NN[un]],k=5,workers=4); w5=1/(d5+.002)**2; w5/=w5.sum(1,keepdims=True); mx=np.percentile(res[o],75); fill=(np.exp((fc[i5]*w5[...,None]).sum(1))-.02)*(.45+.55*(ao[i5]*w5).sum(1))[:,None]; res[un]=res[un]*conf[un,None]+fill.clip(0)*(1-conf[un,None])
lab=np.where(conf[s]<.5,99,W[:,s].argmax(0)); sc=np.array([1,2.0,1]); t=cKDTree(X[s]*sc); d,j=t.query(X[s]*sc,k=90,workers=4); mix=(lab[j[:,:8]]!=lab[:,None]).mean(1)>.2; db=cKDTree(X[s][mix]).query(X[s],workers=4)[0]; lg=np.log(res[s].clip(0)+.02); sim=np.einsum('ijk,ik->ij',NN[s][j],NN[s]).clip(0,1); f_=lambda sg:(lg[j]*(np.exp(-(d/sg)**2)*sim+1e-9)[...,None]).sum(1)/(np.exp(-(d/sg)**2)*sim+1e-9).sum(1)[:,None]
hd_=np.zeros(len(s)); hd_[:]=X[s][:,1]>lo_y+.06; g=np.clip(f_(.05)-f_(.012),-.6,.6)*np.exp(-(db/.04)**2)[:,None]*np.where(X[s][:,1]>.70,.35,1)[:,None]; g=g[j[:,:14]].mean(1); res=((res+.02)*np.exp(spread(g))-.02).clip(0)
fm=__import__("trimesh").load("out/full.ply",process=False); rf=RI(fm); hi=np.nonzero(HW>.5)[0]; o_=X[hi]-NN[hi]*.002; lc,ri,_=rf.intersects_location(o_,-NN[hi],multiple_hits=False); thk=np.full(len(X),9.,np.float32); thk[hi[ri]]=np.linalg.norm(lc-o_[ri],axis=1)/float(J["s"])
np.savez("texels.npz",X=X.astype(np.float32),Xh=Xh.astype(np.float32),res=res.astype(np.float32),W=W.astype(np.float16),HW=HW.astype(np.float32),N=NN.astype(np.float32),x=x,y=y,Z=Z,thk=thk,dc=dc,zn=zn,isc=isc,isp=isp,dall=dall,isb=isb,hb=hb,names=names)
