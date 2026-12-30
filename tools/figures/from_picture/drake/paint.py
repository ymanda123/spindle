import sys; sys.path.insert(0,"/tmp/dr/body")
"""Every picture onto the side it shows; the sharpest view of each spot wins, seams between views are softened."""
import sys; from see import *; from scipy.spatial import cKDTree; from scipy import ndimage as nd; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
D=np.load('thin.npz'); V,F,N=D['V'].astype(float),D['F'],D['N'].astype(float); T0=np.load('uv.npz'); F=T0['lv'].reshape(-1,3)[:int(D['main'])]; U=T0['uv'].reshape(-1,3,2)[:int(D['main'])].copy(); U[...,1]=1-U[...,1]; Z=2048; J=np.load('join.npz') ; S=960
tid=np.full((Z,Z),-1,np.int32)
for i,t in enumerate(U*Z): cv2.fillConvexPoly(tid,np.round((t-.5)*16).astype(np.int32),i,shift=4)
y,x=np.nonzero(tid>=0); f=tid[y,x]; T=U[f]*Z; c=np.stack([x+.5,y+.5],1); v0,v1,v2=T[:,1]-T[:,0],T[:,2]-T[:,0],c-T[:,0]; d=v0[:,0]*v1[:,1]-v1[:,0]*v0[:,1]; d=np.where(np.abs(d)<1e-9,1e-9,d); b1=(v2[:,0]*v1[:,1]-v1[:,0]*v2[:,1])/d; b2=(v0[:,0]*v2[:,1]-v2[:,0]*v0[:,1])/d; B=np.clip(np.stack([1-b1-b2,b1,b2],1),0,1); B/=B.sum(1,keepdims=True)
X=(V[F[f]]*B[...,None]).sum(1); NN=(N[F[f]]*B[...,None]).sum(1); NN/=np.linalg.norm(NN,axis=1,keepdims=True)+1e-9; print('texels',len(X),'of the sheet %.0f%%'%(100*len(X)/Z/Z))
ry=RI(trimesh.Trimesh(V,F,process=False)); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def mp(a,qx,qy,i=cv2.INTER_LINEAR): return np.concatenate([cv2.remap(a,k[None,:,0],k[None,:,1],i,borderMode=cv2.BORDER_REPLICATE)[0] for k in np.array_split(np.c_[qx,qy].astype(np.float32),len(qx)//30000+1)])
pad=lambda im:cv2.copyMakeBorder(im[:S,:S],0,S-min(S,im.shape[0]),0,S-min(S,im.shape[1]),cv2.BORDER_REPLICATE)
def run_over(im,a,er):      # colours of the figure run a little past its outline
    e=cv2.distanceTransform((a>160).astype(np.uint8),cv2.DIST_L2,5); j=nd.distance_transform_edt(e<er,return_distances=False,return_indices=True); return im[j[0],j[1]],e

# where every spot was before the two pieces were eased together, and in the head's own space
kj=cKDTree(J['V']); dj,ij=kj.query(X,k=4,workers=4); wj=1/(dj+1e-4); wj/=wj.sum(1,keepdims=True); pt=(J['part'][ij]*wj).sum(1); hd=pt>.5; same=(J['part'][ij]==hd[:,None]); wj=wj*(same+1e-9); wj/=wj.sum(1,keepdims=True); off=(J['back'][ij]*wj[...,None]).sum(1); Xo=X+off; Xh=(Xo-J['t'])@J['R']/J['s']; Nh=NN@J['R']; HW=(J['w'][ij]*wj).sum(1)
P=[];W=[];Q=[];ED=[];names=[]; bias=dict(bfront=1,bback=.95,bleft=.55,bright=.75,hfront=1.35,hback=.85,hleft=.60,hright=.60)
for d_ in('body','head'):
    C=json.load(open(d_+'/cams.json')); FL=np.load(d_+'/flow.npz'); SC=json.load(open(d_+'/scale.json')); XX,NX=dict(body=(Xo,NN),head=(Xh,Nh))[d_]; HT=HW; GT=dict(body=1-.97*HT,head=HT)[d_]; RR,SS_=J['R'],float(J['s'])
    for k in C:
        nm=d_[0]+k; p=np.array(C[k]); A=axes(p); eye=np.array([0,0,1/p[3]])@A; tv=eye-XX; tv/=np.linalg.norm(tv,axis=1,keepdims=True); nv=(NX*tv).sum(1); tb=tv if d_=='body' else tv@RR.T; vis=np.zeros(len(X),bool); gate=GT>.001; fr=np.nonzero((nv>.03)&gate)[0]
        for j in np.array_split(fr,8): vis[j]=~ry.intersects_any(X[j]+NN[j]*.004+tb[j]*.003,tb[j])
        q=proj(p,XX); u,w_=q[:,0]*S,q[:,1]*S; zb=np.full((S,S),-9.); i=np.nonzero(vis)[0]; np.maximum.at(zb,(w_[i].astype(int).clip(0,S-1),u[i].astype(int).clip(0,S-1)),q[i,2]); zb=cv2.dilate(zb.astype(np.float32),np.ones((3,3))); R_=5 if k in('front','back') else 11; near=cv2.dilate(zb,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(R_,R_)))
        un=1 if d_=='body' else 1/SS_; clear=1-.95*ss(.02*un,.06*un,mp(near,u-.5,w_-.5)-q[:,2]); fl=FL[k].astype(np.float32); qx=u-.5+mp(fl[...,0],u-.5,w_-.5); qy=w_-.5+mp(fl[...,1],u-.5,w_-.5); H=SC[k]
        im=np.asarray(Image.open(f'{d_}/{k}_h.png').convert('RGB')); a=np.asarray(Image.open(f'{d_}/{k}_ha.png')).copy();
        if nm=='bleft': cv2.fillPoly(a,[np.int32([(440,625),(597,625),(592,760),(520,870),(445,960),(432,1060),(400,1130),(300,1130),(292,1040),(335,930),(395,780)])],0)
        im,e=run_over(im,a,3*H); hx,hy=(qx+.5)*H-.5,(qy+.5)*H-.5; im=im.astype(np.float32); P.append(mp(im,hx,hy)/255); f4=max(1,H)*1.; sm=cv2.resize(cv2.GaussianBlur(cv2.resize(im,(im.shape[1]//4,im.shape[0]//4),interpolation=cv2.INTER_AREA),(0,0),(16 if d_=='head' else 7)*H/4),im.shape[1::-1]); Q.append(mp(sm,hx,hy)/255); e=mp(e,hx,hy)/H*(1 if d_=='body' else .4); inside=(hy>2)&(hy<im.shape[0]-3)&(hx>2)&(hx<im.shape[1]-3); ED.append(e)
        W.append(vis*inside*clear*ss(.05,.5,nv)*np.clip(nv,0,1)*(.1+.9*ss(1,7,e))*ss(-3,1,e)*bias[nm]*GT); names.append(nm); del im,sm
P=np.array(P); W=np.array(W); Q=np.array(Q);
import labs; lab=labs.label(X,HW); armL=lab==1; slv=lab==2; print('raised arm',armL.sum(),'sleeve',slv.sum())
armR=(X[:,0]<-.262)&(X[:,1]<.345)&(X[:,1]>-.2)&(X[:,1]>-.45-X[:,0]*1.0-.2)
rt=P[...,0]/np.maximum(P[...,2],.01); lm=P.mean(-1); isk=(rt>1.32)&(lm<.72)&(lm>.05); nav=(rt<1.02)&(lm<.34); crm=(lm>.40)&(rt<1.45)&(rt>.98)
for i,n in enumerate(names):
    if n[0]=='b':
        W[i]*=np.where(armL&~((rt[i]>1.65)&(lm[i]<.62)),0,1)*np.where(slv&~nav[i],0,1)*np.where((lab==3)&isk[i],0,1)
        qk=Q[i][:,0]/np.maximum(Q[i][:,2],.01); W[i]*=np.where(armL&(qk<1.25),.15,1)
    else: W[i]*=np.where((Xh[:,1]<-.33)&~((Xh[:,2]>.15)&(Xh[:,1]>-1.0)&(np.abs(Xh[:,0])<.5))&((crm[i])|(lm[i]>.62)),0,1)
f_,b_,l_=names.index('bfront'),names.index('bback'),names.index('bleft'); cls=np.where(isk,1,np.where(nav,2,np.where(crm,3,0)))
for o_ in(f_,b_):
    bad=(W[o_]>.04)&(cls[o_]>0)&(cls[l_]!=cls[o_])&(X[:,0]>0)&(X[:,1]>-.08)&(X[:,1]<.75); W[l_][bad]*=.03
r=np.random.default_rng(0); s=r.choice(len(X),60000,False); nn=cKDTree(X[s]); d4,i4=nn.query(X,k=4,workers=4); w4=1/(d4+.004); w4/=w4.sum(1,keepdims=True); ix=names.index
print({n:round(float((W[i]>.05).mean()),2) for i,n in enumerate(names)})
def spread(v): return (v[i4]*(w4[...,None] if v.ndim>1 else w4)).sum(1)
# light along the outlines comes off
for k in range(len(P)):
    e=ED[k]; inn=np.nonzero((W[k]>.05)&(e>14))[0]; inn=r.choice(inn,min(60000,len(inn)),False); c=np.log(Q[k][inn]+.02); dd,ii=cKDTree(np.c_[X[inn],.03*NN[inn]]).query(np.c_[X[s],.03*NN[s]],k=40,workers=4); g=np.exp(-((dd-dd[:,:1])/.03)**2); t_=(c[ii]*g[...,None]).sum(1)/g.sum(1)[:,None]; own=np.log(Q[k][s]+.02); df=t_-own; lum=df.mean(1,keepdims=True); df=(df-lum)+np.clip(lum,-1.1,.15); df*=(1-ss(7,22,e[s]))[:,None]*np.exp(-(dd[:,:1]/.12)**2); dn,jn=nn.query(X[s],k=12,workers=4); g_=np.exp(spread(df[jn].mean(1))); P[k]=(P[k]+.02)*g_-.02; Q[k]=(Q[k]+.02)*g_-.02
skin=lambda q:(q[...,0]>1.30*q[...,2])&(q.mean(-1)>.10)
TONE=np.array([.515,.392,.318])
for a_,b_ in [('hfront','bfront'),('bback','bfront'),('bleft','bfront'),('bright','bfront'),('hleft','hfront'),('hright','hfront'),('hback','bback'),('bfront','bfront')]:
    ia,ib=ix(a_),ix(b_); both=(W[ia]>.10)&(W[ib]>.10); sa,sb=skin(Q[ia]),skin(Q[ib]); m1=both&sa&sb
    lowb=X[:,1]>.12
    va=np.median(Q[ia][sa&lowb&(W[ia]>.15)],0); vb=np.median(Q[ix('bfront')][skin(Q[ix('bfront')])&lowb&(HW<.3)&(W[ix('bfront')]>.15)],0)
    vb=np.median(Q[ix('hfront')][skin(Q[ix('hfront')])&lowb&(W[ix('hfront')]>.15)&(Q[ix('hfront')].mean(1)>.35)],0) if a_=='hfront' else vb0; vb0=vb; va=va if a_[0]=='b' else np.median(Q[ia][sa&lowb&(W[ia]>.15)&(Q[ia].mean(1)>.35)],0); vb=vb*(.86 if a_[0]=='b' else 1); g=np.clip(vb/np.maximum(va,.01),.6,2.1); print(a_,m1.sum(),'skin',va.round(2),'->',vb.round(2)); g=np.ones(3) if a_=='hback' or not np.isfinite(g).all() else g; t_=ss(1.1,1.4,Q[ia][:,0]/np.maximum(Q[ia][:,2],.01))*ss(*((.05,.12) if a_[0]=='b' else (.13,.25)),Q[ia].mean(1))*((X[:,1]>-.3) if a_[0]=='b' else 1); gs=g; f_=(1+(gs-1)*t_[:,None]); P[ia]*=f_; Q[ia]*=f_
    if a_[0]=='b' and a_!='bfront':
        m2=(X[:,1]<0)&(X[:,1]>-.8)
        if m2.sum()>1500: g=np.clip(np.median(Q[ib][m2&~sb&(W[ib]>.15)],0)/np.maximum(np.median(Q[ia][m2&~sa&(W[ia]>.15)],0),.01),.6,1.7); t_=(X[:,1]<.12)*(1-ss(1.1,1.4,Q[ia][:,0]/np.maximum(Q[ia][:,2],.01)))*(1-ss(.35,.5,Q[ia].mean(1))); f_=1+(g-1)*t_[:,None]; P[ia]*=f_; Q[ia]*=f_; print('   denim',g.round(2))
w=W**4; tot=w.sum(0); conf=ss(.003,.03,W.max(0)); res=np.exp((np.log(P.clip(0)+.02)*w[...,None]).sum(0)/np.maximum(tot,1e-16)[:,None])-.02
print({n:'%.0f%%'%(100*((W.argmax(0)==i)&(W.max(0)>.02)).mean()) for i,n in enumerate(names)},'unseen %.0f%%'%(100*(conf<.5).mean())); lo_y=.7
# spots no picture shows: what lies beside them at the same height, a little darker where closed in
o=r.choice(np.nonzero(W.max(0)>.12)[0],120000,False); sc=np.array([1,1.6,1]); lk=(lab==1)*3.+(lab==2)*6.; t=cKDTree(np.c_[X[o]*sc,.05*NN[o],lk[o]]); un=np.nonzero(conf<.999)[0]; sm=r.choice(un,min(70000,len(un)),False); dd,ii=t.query(np.c_[X[sm]*sc,.05*NN[sm],lk[sm]],k=24,workers=4); ww=np.exp(-(dd/(dd[:,:1]+.012))**2*3); lr=np.log(res[o][ii].clip(0)+.02); md=np.median(lr[:,:15],1,keepdims=True); ww=ww*np.exp(-np.clip(lr.mean(2)-md.mean(2),0,9)/.25); fc=(lr*ww[...,None]).sum(1)/ww.sum(1)[:,None]
dr=r.normal(size=(32,3)); dr/=np.linalg.norm(dr,axis=1,keepdims=True); ao=np.zeros(len(sm))
for q_ in dr: ao+=~ry.intersects_any(X[sm]+NN[sm]*.006,q_+NN[sm]*1.02)
ao/=32; d5,i5=cKDTree(np.c_[X[sm],.05*NN[sm],lk[sm]]).query(np.c_[X[un],.05*NN[un],lk[un]],k=5,workers=4); w5=1/(d5+.002)**2; w5/=w5.sum(1,keepdims=True); mx=np.percentile(res[o],75); fill=(np.exp((fc[i5]*w5[...,None]).sum(1))-.02)*(.45+.55*(ao[i5]*w5).sum(1))[:,None]; res[un]=res[un]*conf[un,None]+fill.clip(0)*(1-conf[un,None])
lab=np.where(conf[s]<.5,99,W[:,s].argmax(0)); sc=np.array([1,2.0,1]); t=cKDTree(X[s]*sc); d,j=t.query(X[s]*sc,k=90,workers=4); mix=(lab[j[:,:8]]!=lab[:,None]).mean(1)>.2; db=cKDTree(X[s][mix]).query(X[s],workers=4)[0]; lg=np.log(res[s].clip(0)+.02); sim=np.einsum('ijk,ik->ij',NN[s][j],NN[s]).clip(0,1); f_=lambda sg:(lg[j]*(np.exp(-(d/sg)**2)*sim+1e-9)[...,None]).sum(1)/(np.exp(-(d/sg)**2)*sim+1e-9).sum(1)[:,None]
hd_=np.zeros(len(s)); hd_[:]=X[s][:,1]>lo_y+.06; g=np.clip(f_(.05)-f_(.012),-.6,.6)*np.exp(-(db/.04)**2)[:,None]*np.where(X[s][:,1]>.70,.35,1)[:,None]; g=g[j[:,:14]].mean(1); res=((res+.02)*np.exp(spread(g))-.02).clip(0)
np.savez("texels.npz",X=X.astype(np.float32),Xh=Xh.astype(np.float32),res=res.astype(np.float32),W=W.astype(np.float16),HW=HW.astype(np.float32),N=NN.astype(np.float32),x=x,y=y,Z=Z,names=names)
