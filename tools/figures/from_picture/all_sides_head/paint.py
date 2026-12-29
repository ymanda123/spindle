import sys; sys.path.insert(0,'/tmp/wz/body')
"""Every picture onto the side it shows; the sharpest view of each spot wins, seams between views are softened."""
import sys; from see import *; from scipy.spatial import cKDTree; from scipy import ndimage as nd; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
D=np.load('thin.npz'); V,F,N=D['V'].astype(float),D['F'],D['N'].astype(float); T0=np.load('uv.npz'); F=T0['lv'].reshape(-1,3); U=T0['uv'].reshape(-1,3,2).copy(); U[...,1]=1-U[...,1]; Z=2048; J=np.load('join.npz') ; S=960
tid=np.full((Z,Z),-1,np.int32)
for i,t in enumerate(U*Z): cv2.fillConvexPoly(tid,np.round((t-.5)*16).astype(np.int32),i,shift=4)
y,x=np.nonzero(tid>=0); f=tid[y,x]; T=U[f]*Z; c=np.stack([x+.5,y+.5],1); v0,v1,v2=T[:,1]-T[:,0],T[:,2]-T[:,0],c-T[:,0]; d=v0[:,0]*v1[:,1]-v1[:,0]*v0[:,1]; d=np.where(np.abs(d)<1e-9,1e-9,d); b1=(v2[:,0]*v1[:,1]-v1[:,0]*v2[:,1])/d; b2=(v0[:,0]*v2[:,1]-v2[:,0]*v0[:,1])/d; B=np.clip(np.stack([1-b1-b2,b1,b2],1),0,1); B/=B.sum(1,keepdims=True)
X=(V[F[f]]*B[...,None]).sum(1); NN=(N[F[f]]*B[...,None]).sum(1); NN/=np.linalg.norm(NN,axis=1,keepdims=True)+1e-9; print('texels',len(X),'of the sheet %.0f%%'%(100*len(X)/Z/Z))
ry=RI(trimesh.Trimesh(V,F,process=False)); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def mp(a,qx,qy,i=cv2.INTER_LINEAR): return np.concatenate([cv2.remap(a,k[None,:,0],k[None,:,1],i,borderMode=cv2.BORDER_REPLICATE)[0] for k in np.array_split(np.c_[qx,qy].astype(np.float32),len(qx)//30000+1)])
pad=lambda im:cv2.copyMakeBorder(im[:S,:S],0,S-min(S,im.shape[0]),0,S-min(S,im.shape[1]),cv2.BORDER_REPLICATE)
def run_over(im,a,er):      # colours of the figure run a little past its outline
    e=cv2.distanceTransform((a>160).astype(np.uint8),cv2.DIST_L2,5); j=nd.distance_transform_edt(e<er,return_distances=False,return_indices=True); return im[j[0],j[1]],e

# where every spot was before the head was bent onto the body, and in the head's own space
jk=cKDTree(J['V'][J['part']>0]); jb=J['back'][J['part']>0]; dj,ij=jk.query(X,k=3,workers=4); wj=1/(dj+1e-4); off=(jb[ij]*wj[...,None]).sum(1)/wj.sum(1)[:,None]*np.exp(-(dj[:,:1]/.03)**2); Xh=(X+off-J['t'])@J['R']/J['s']; Nh=NN@J['R']; lo_y=float(J['lo']); HW=ss(lo_y+.0,lo_y+.05,X[:,1])*(1-ss(.006,.014,dj[:,0]))
P=[];W=[];Q=[];ED=[];names=[]; bias=dict(bfront=1,bback=.9,bleft=.55,bright=.55,hfront=1.15,hback=.8,hleft=.38,hright=.38)
for d_ in('body','head'):
    C=json.load(open(d_+'/cams.json')); FL=np.load(d_+'/flow.npz'); SC=json.load(open(d_+'/scale.json')); XX,NX=(X,NN) if d_=='body' else (Xh,Nh)
    for k in C:
        nm=d_[0]+k; p=np.array(C[k]); A=axes(p); eye=np.array([0,0,1/p[3]])@A; tv=eye-XX; tv/=np.linalg.norm(tv,axis=1,keepdims=True); nv=(NX*tv).sum(1); tb=tv if d_=='body' else tv@J['R'].T; vis=np.zeros(len(X),bool); gate=(1-HW if d_=='body' else HW)>.001; fr=np.nonzero((nv>.03)&gate)[0]
        for j in np.array_split(fr,8): vis[j]=~ry.intersects_any(X[j]+NN[j]*.004+tb[j]*.003,tb[j])
        q=proj(p,XX); u,w_=q[:,0]*S,q[:,1]*S; zb=np.full((S,S),-9.); i=np.nonzero(vis)[0]; np.maximum.at(zb,(w_[i].astype(int).clip(0,S-1),u[i].astype(int).clip(0,S-1)),q[i,2]); zb=cv2.dilate(zb.astype(np.float32),np.ones((3,3))); R_=5 if k in('front','back') else 11; near=cv2.dilate(zb,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(R_,R_)))
        un=1 if d_=='body' else 1/float(J['s']); clear=1-.95*ss(.02*un,.06*un,mp(near,u-.5,w_-.5)-q[:,2]); fl=FL[k].astype(np.float32); qx=u-.5+mp(fl[...,0],u-.5,w_-.5); qy=w_-.5+mp(fl[...,1],u-.5,w_-.5); H=SC[k]
        im=np.asarray(Image.open(f'{d_}/{k}_h.png').convert('RGB')); a=np.asarray(Image.open(f'{d_}/{k}_ha.png')); im,e=run_over(im,a,3*H); hx,hy=(qx+.5)*H-.5,(qy+.5)*H-.5; im=im.astype(np.float32); P.append(mp(im,hx,hy)/255); f4=max(1,H)*1.; sm=cv2.resize(cv2.GaussianBlur(cv2.resize(im,(im.shape[1]//4,im.shape[0]//4),interpolation=cv2.INTER_AREA),(0,0),(7 if d_=='body' else 16)*H/4),im.shape[1::-1]); Q.append(mp(sm,hx,hy)/255); e=mp(e,hx,hy)/H*(1 if d_=='body' else .4); inside=(hy>2)&(hy<im.shape[0]-3)&(hx>2)&(hx<im.shape[1]-3); ED.append(e)
        W.append(vis*inside*clear*ss(.05,.5,nv)*np.clip(nv,0,1)*(.1+.9*ss(1,7,e))*ss(-3,1,e)*bias[nm]*(1-HW if d_=='body' else HW)); names.append(nm); del im,sm
P=np.array(P); W=np.array(W); Q=np.array(Q); r=np.random.default_rng(0); s=r.choice(len(X),60000,False); nn=cKDTree(X[s]); d4,i4=nn.query(X,k=4,workers=4); w4=1/(d4+.004); w4/=w4.sum(1,keepdims=True); ix=names.index
print({n:round(float((W[i]>.05).mean()),2) for i,n in enumerate(names)})
def spread(v): return (v[i4]*(w4[...,None] if v.ndim>1 else w4)).sum(1)
# light along the outlines comes off
for k in range(len(P)):
    e=ED[k]; inn=np.nonzero((W[k]>.05)&(e>14))[0]; inn=r.choice(inn,min(60000,len(inn)),False); c=np.log(Q[k][inn]+.02); dd,ii=cKDTree(np.c_[X[inn],.03*NN[inn]]).query(np.c_[X[s],.03*NN[s]],k=40,workers=4); g=np.exp(-((dd-dd[:,:1])/.03)**2); t_=(c[ii]*g[...,None]).sum(1)/g.sum(1)[:,None]; own=np.log(Q[k][s]+.02); df=t_-own; lum=df.mean(1,keepdims=True); df=(df-lum)+np.clip(lum,-1.1,.15); df*=(1-ss(7,22,e[s]))[:,None]*np.exp(-(dd[:,:1]/.12)**2); dn,jn=nn.query(X[s],k=12,workers=4); g_=np.exp(spread(df[jn].mean(1))); P[k]=(P[k]+.02)*g_-.02; Q[k]=(Q[k]+.02)*g_-.02
# every other picture is brought to the colours of the front body picture and the close-up where they overlap
order=[('bback','bfront'),('bleft','bfront'),('bright','bfront'),('hleft','hfront'),('hright','hfront'),('hback','hfront')]
skin=lambda q:(q[...,0]>1.35*q[...,2])&(q.mean(-1)>.12)
for a_,b_ in [('hfront','bfront')]+order:
    ia,ib=ix(a_),ix(b_); sa,sb=skin(Q[ia]),skin(Q[ib]); reg=(X[:,1]>.16)
    va=np.median(Q[ia][sa&reg&(W[ia]>.15)],0); vb=np.median(Q[ib][sb&reg&(W[ib]>.15)],0); g=vb/np.maximum(va,.01); g=np.clip(g,.55,1.8); print(a_,'skin',va.round(2),'->',vb.round(2)); g=g*0+1 if a_=='hback' else g; t_=ss(1.15,1.5,Q[ia][:,0]/np.maximum(Q[ia][:,2],.01))*ss(.06,.14,Q[ia].mean(1)); g=1+(g-1)*(.8 if a_!='hfront' else .5); P[ia]=P[ia]*(1+(g-1)*t_[:,None]); Q[ia]=Q[ia]*(1+(g-1)*t_[:,None])
    if a_[0]=='b':
        da=(X[:,1]<.0)&(X[:,1]>-.75); qa=np.median(Q[ia][da&(W[ia]>.15)&~sa],0); qb=np.median(Q[ib][da&(W[ib]>.15)&~sb],0); g=np.clip(qb/np.maximum(qa,.01),.6,1.7); t_=(X[:,1]<.1)*(1-ss(1.15,1.4,Q[ia][:,0]/np.maximum(Q[ia][:,2],.01)))*(1-ss(.3,.45,Q[ia].mean(1))); P[ia]=P[ia]*(1+(g-1)*t_[:,None]); Q[ia]=Q[ia]*(1+(g-1)*t_[:,None]); print('   denim',qa.round(2),qb.round(2))
# lilac light on the skin goes back to skin colour
for k in range(len(P)):
    ql=Q[k]; lum=ql.mean(1); br=ql[:,2]/np.maximum(ql[:,0],.01); sel=(X[:,1]>.17)&(lum>.17)&(br<.62)&(W[k]>.1); 
    if sel.sum()<500: continue
    sk=np.median(ql[sel]/lum[sel,None],0); pl=P[k].mean(1); t_=ss(.60,.78,br)*ss(.12,.19,lum)*ss(.16,.2,X[:,1])*(1-ss(.62,.75,pl))*(pl>.05)*(1-ss(.80,.84,X[:,1])); P[k]=P[k]*(1-t_)[:,None]+(pl*(1-.18*ss(.2,.4,pl)))[:,None]*sk*t_[:,None]
for k in range(len(P)):
    if names[k]=='hfront' or names[k]=='bfront': continue
    ql=Q[k]; lum=ql.mean(1); sk_=ss(1.25,1.6,ql[:,0]/np.maximum(ql[:,2],.01))*(X[:,1]>.12); mx_=.36; g=np.where(lum>mx_,(mx_+(lum-mx_)*.25)/np.maximum(lum,.01),1); P[k]=P[k]*(1+(g-1)*sk_)[:,None]
# the note in the pocket comes from the front picture only
k=ix('bleft'); lum=P[k].mean(1); nt=ss(.2,.32,cv2.GaussianBlur(lum[None].astype(np.float32),(1,1),0)[0])*(X[:,1]<.0)*(X[:,1]>-.25)*(X[:,0]>0); hot=cKDTree(X[(nt>.5)&(W[k]>.05)]); nd_=hot.query(X,workers=4)[0]; nt=np.exp(-(nd_/.008)**2)*(X[:,1]<.0)*(X[:,1]>-.25)*(Q[k][:,0]<1.9*Q[k][:,2]); dn_=np.array([.075,.09,.125]); P[k]=P[k]*(1-nt)[:,None]+dn_*nt[:,None]; print('note spots',(nt>.5).sum())
w=W**4; tot=w.sum(0); conf=ss(.003,.03,W.max(0)); res=np.exp((np.log(P.clip(0)+.02)*w[...,None]).sum(0)/np.maximum(tot,1e-16)[:,None])-.02
print({n:'%.0f%%'%(100*((W.argmax(0)==i)&(W.max(0)>.02)).mean()) for i,n in enumerate(names)},'unseen %.0f%%'%(100*(conf<.5).mean()))
# spots no picture shows: what lies beside them at the same height, a little darker where closed in
o=r.choice(np.nonzero(W.max(0)>.12)[0],120000,False); sc=np.array([1,1.6,1]); t=cKDTree(np.c_[X[o]*sc,.05*NN[o]]); un=np.nonzero(conf<.999)[0]; sm=r.choice(un,min(70000,len(un)),False); dd,ii=t.query(np.c_[X[sm]*sc,.05*NN[sm]],k=24,workers=4); ww=np.exp(-(dd/(dd[:,:1]+.012))**2*3); lr=np.log(res[o][ii].clip(0)+.02); md=np.median(lr[:,:15],1,keepdims=True); ww=ww*np.exp(-np.clip(lr.mean(2)-md.mean(2),0,9)/.25); fc=(lr*ww[...,None]).sum(1)/ww.sum(1)[:,None]
dr=r.normal(size=(32,3)); dr/=np.linalg.norm(dr,axis=1,keepdims=True); ao=np.zeros(len(sm))
for q_ in dr: ao+=~ry.intersects_any(X[sm]+NN[sm]*.006,q_+NN[sm]*1.02)
ao/=32; d5,i5=cKDTree(np.c_[X[sm],.05*NN[sm]]).query(np.c_[X[un],.05*NN[un]],k=5,workers=4); w5=1/(d5+.002)**2; w5/=w5.sum(1,keepdims=True); mx=np.percentile(res[o],75); fill=(np.exp((fc[i5]*w5[...,None]).sum(1))-.02)*(.45+.55*(ao[i5]*w5).sum(1))[:,None]; res[un]=res[un]*conf[un,None]+fill.clip(0)*(1-conf[un,None])
lab=np.where(conf[s]<.5,99,W[:,s].argmax(0)); sc=np.array([1,2.0,1]); t=cKDTree(X[s]*sc); d,j=t.query(X[s]*sc,k=90,workers=4); mix=(lab[j[:,:8]]!=lab[:,None]).mean(1)>.2; db=cKDTree(X[s][mix]).query(X[s],workers=4)[0]; lg=np.log(res[s].clip(0)+.02); sim=np.einsum('ijk,ik->ij',NN[s][j],NN[s]).clip(0,1); f_=lambda sg:(lg[j]*(np.exp(-(d/sg)**2)*sim+1e-9)[...,None]).sum(1)/(np.exp(-(d/sg)**2)*sim+1e-9).sum(1)[:,None]
hd_=np.zeros(len(s)); hd_[:]=X[s][:,1]>lo_y+.06; g=np.clip(f_(.05)-f_(.012),-.6,.6)*np.exp(-(db/.04)**2)[:,None]*np.where(hd_>0,.35,1)[:,None]; g=g[j[:,:14]].mean(1); res=((res+.02)*np.exp(spread(g))-.02).clip(0)
np.savez('texels.npz',X=X.astype(np.float32),res=res.astype(np.float32),W=W.max(0),lab=W.argmax(0))
R=np.load('relief.npz'); dd,ii=cKDTree(R['X']).query(X,k=4,workers=4); ww=1/(dd+5e-4); rl=(R['h'][ii]*ww).sum(1)/ww.sum(1); hair=ss(.0,1,(X[:,1]-.66)/.06)*(res.mean(1)<.22); skn=((X[:,1]>.15)|(res[:,0]>1.35*res[:,2]))&(hair<.5)&(X[:,1]>-.2); k_=((1-conf)*(.55+.45*hair)+.25*hair*conf)*np.where(skn,.2,1); res*=np.exp(np.clip(rl/np.where(hair>.5,.0022,.003),-1.3,.8)*k_)[:,None]
g2=cv2.GaussianBlur(r.normal(size=(Z,Z)).astype(np.float32),(0,0),1.3); g2/=g2.std(); res*=(1+np.where(skn,.015,.07)*g2[y,x]*(1-conf))[:,None]
rn=r.normal(size=(Z,Z)).astype(np.float32); rn=cv2.GaussianBlur(rn,(0,0),.7); rn/=rn.std(); res*=(1+.02*rn[y,x])[:,None]
I=np.zeros((Z,Z,3),np.float32); I[y,x]=res; h=np.zeros((Z,Z),bool); h[y,x]=True; j=nd.distance_transform_edt(~h,return_distances=False,return_indices=True); I=I[j[0],j[1]]; mI=I.mean(-1,keepdims=True); I=mI+(I-mI)*np.where(I[...,:1]>1.2*I[...,2:],.76,.92); I*=np.where(I[...,:1]>1.2*I[...,2:],.9,1); G=float(sys.argv[1]) if len(sys.argv)>1 else 1.1; Image.fromarray((np.clip(I*G,0,1)*255).astype(np.uint8)).save('sheet.png')
