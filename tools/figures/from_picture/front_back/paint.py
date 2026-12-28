"""Every picture onto the side it shows; the sharpest view of each spot wins, seams between views are softened."""
import sys; from see import *; from scipy.spatial import cKDTree; from scipy import ndimage as nd; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
D=np.load('thin.npz'); V,F,N=D['V'].astype(float),D['F'],D['N'].astype(float); T0=np.load('uv.npz'); F=T0['lv'].reshape(-1,3); U=T0['uv'].reshape(-1,3,2).copy(); U[...,1]=1-U[...,1]; Z=2048; C=json.load(open('cams.json')); FL=np.load('flow.npz'); S=960
tid=np.full((Z,Z),-1,np.int32)
for i,t in enumerate(U*Z): cv2.fillConvexPoly(tid,np.round((t-.5)*16).astype(np.int32),i,shift=4)
y,x=np.nonzero(tid>=0); f=tid[y,x]; T=U[f]*Z; c=np.stack([x+.5,y+.5],1); v0,v1,v2=T[:,1]-T[:,0],T[:,2]-T[:,0],c-T[:,0]; d=v0[:,0]*v1[:,1]-v1[:,0]*v0[:,1]; d=np.where(np.abs(d)<1e-9,1e-9,d); b1=(v2[:,0]*v1[:,1]-v1[:,0]*v2[:,1])/d; b2=(v0[:,0]*v2[:,1]-v2[:,0]*v0[:,1])/d; B=np.clip(np.stack([1-b1-b2,b1,b2],1),0,1); B/=B.sum(1,keepdims=True)
X=(V[F[f]]*B[...,None]).sum(1); NN=(N[F[f]]*B[...,None]).sum(1); NN/=np.linalg.norm(NN,axis=1,keepdims=True)+1e-9; print('texels',len(X),'of the sheet %.0f%%'%(100*len(X)/Z/Z))
ry=RI(trimesh.Trimesh(V,F,process=False)); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def mp(a,qx,qy,i=cv2.INTER_LINEAR): return np.concatenate([cv2.remap(a,k[None,:,0],k[None,:,1],i,borderMode=cv2.BORDER_REPLICATE)[0] for k in np.array_split(np.c_[qx,qy].astype(np.float32),len(qx)//30000+1)])
pad=lambda im:cv2.copyMakeBorder(im[:S,:S],0,S-min(S,im.shape[0]),0,S-min(S,im.shape[1]),cv2.BORDER_REPLICATE)
def run_over(im,a,er):      # colours of the figure run a little past its outline
    e=cv2.distanceTransform((a>160).astype(np.uint8),cv2.DIST_L2,5); j=nd.distance_transform_edt(e<er,return_distances=False,return_indices=True); return im[j[0],j[1]],e
P=[];W=[];Q=[];ED=[];names=list(C); H=4
for k in names:
    p=np.array(C[k]); A=axes(p); eye=np.array([0,0,1/p[3]])@A; tv=eye-X; tv/=np.linalg.norm(tv,axis=1,keepdims=True); nv=(NN*tv).sum(1); vis=np.zeros(len(X),bool); fr=np.nonzero(nv>.03)[0]
    for j in np.array_split(fr,8): vis[j]=~ry.intersects_any(X[j]+NN[j]*.004+tv[j]*.003,tv[j])
    q=proj(p,X); u,w_=q[:,0]*S,q[:,1]*S; zb=np.full((S,S),-9.); i=np.nonzero(vis)[0]; np.maximum.at(zb,(w_[i].astype(int).clip(0,S-1),u[i].astype(int).clip(0,S-1)),q[i,2]); zb=cv2.dilate(zb.astype(np.float32),np.ones((3,3))); near=cv2.dilate(zb,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
    clear=1-.95*ss(.02,.06,mp(near,u-.5,w_-.5)-q[:,2]); fl=FL[k].astype(np.float32); qx=u-.5+mp(fl[...,0],u-.5,w_-.5); qy=w_-.5+mp(fl[...,1],u-.5,w_-.5)
    im=np.asarray(Image.open(k+'_h.png').convert('RGB')); a=np.asarray(Image.open(k+'_a.png').resize(im.shape[1::-1],3)); im,e=run_over(im,a,3*H); hx,hy=(qx+.5)*H-.5,(qy+.5)*H-.5; im=im.astype(np.float32); P.append(mp(im,hx,hy)/255); sm=cv2.resize(cv2.GaussianBlur(cv2.resize(im,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),7),im.shape[1::-1]); Q.append(mp(sm,hx,hy)/255); e=mp(e,hx,hy)/H; ED.append(e)
    W.append(vis*clear*ss(.05,.5,nv)*np.clip(nv,0,1)*(.1+.9*ss(1,7,e))*ss(-3,1,e)*(1. if k=='front' else .85)); del im,sm
P=np.array(P); W=np.array(W); Q=np.array(Q)
r=np.random.default_rng(0); s=r.choice(len(X),60000,False); nn=cKDTree(X[s]); d4,i4=nn.query(X,k=4,workers=4); w4=1/(d4+.004); w4/=w4.sum(1,keepdims=True)
# the blue and white stage light along the outline comes off: colours there are brought to those just inside
for k in range(len(P)):
    e=ED[k]; inn=np.nonzero((W[k]>.1)&(e>17))[0]; inn=r.choice(inn,min(80000,len(inn)),False); c=np.log(Q[k][inn]+.02); dd,ii=cKDTree(np.c_[X[inn],.03*NN[inn]]).query(np.c_[X[s],.03*NN[s]],k=50,workers=4); g=np.exp(-((dd-dd[:,:1])/.03)**2); t_=(c[ii]*g[...,None]).sum(1)/g.sum(1)[:,None]; own=np.log(Q[k][s]+.02); df=t_-own; lum=df.mean(1,keepdims=True); df=(df-lum)+np.clip(lum,-1.1,.15); df*=(1-ss(9,26,e[s]))[:,None]*np.exp(-(dd[:,:1]/.12)**2)
    dn,jn=nn.query(X[s],k=12,workers=4); df=df[jn].mean(1); P[k]=(P[k]+.02)*np.exp((df[i4]*w4[...,None]).sum(1))-.02
# where front and back meet they agree on one brightness, easing out from the seam
lq=np.log(Q[:,s].mean(-1)+.02); lp=np.array([np.log(p_[s].clip(0).mean(-1)+.02) for p_ in P]); bo=np.nonzero(((W[:,s]>.004).all(0))&(lp.min(0)>np.log(.05)))[0]; df=np.median(lp[1][bo][cKDTree(X[s][bo]).query(X[s][bo],k=25)[1]]-lp[0][bo][cKDTree(X[s][bo]).query(X[s][bo],k=25)[1]],axis=1); dd,ii=cKDTree(X[s][bo]).query(X[s],k=20,workers=4); g=np.clip((df[ii]*np.exp(-((dd-dd[:,:1])/.02)**2)).sum(1)/np.exp(-((dd-dd[:,:1])/.02)**2).sum(1),-1,1)*np.exp(-(dd[:,0]/.07)**2); g=(g[i4]*w4).sum(1); print('seam points',len(bo)); P[0]=(P[0]+.02)*np.exp(.5*g)[:,None]-.02; P[1]=(P[1]+.02)*np.exp(-.5*g)[:,None]-.02
# lilac light on the skin goes back to skin colour
for k in range(2):
    ql=Q[k]; lum=ql.mean(1); br=ql[:,2]/np.maximum(ql[:,0],.01); sel=(X[:,1]>.17)&(lum>.17)&(br<.55)&(W[k]>.2); sk=np.median(ql[sel]/lum[sel,None],0); t_=ss(.55,.74,br)*ss(.10,.17,lum)*ss(.13,.18,X[:,1])*(1-ss(.875,.9,X[:,1]))*(1-ss(.62,.75,P[k].mean(1)))*(P[k].mean(1)>.05); own=P[k].mean(1); P[k]=P[k]*(1-t_)[:,None]+(own*(1-.18*ss(.2,.4,own)))[:,None]*sk*t_[:,None]; print('skin',sk.round(2))
w=W**4; tot=w.sum(0); conf=ss(.004,.05,W.max(0)); res=np.exp((np.log(P+.02)*w[...,None]).sum(0)/np.maximum(tot,1e-14)[:,None])-.02
print({n:'%.0f%%'%(100*((W.argmax(0)==i)&(W.max(0)>.05)).mean()) for i,n in enumerate(names)},'unseen %.0f%%'%(100*(conf<.5).mean()))
# spots no picture shows: what lies beside them at the same height, a little darker where closed in
o=r.choice(np.nonzero(W.max(0)>.12)[0],120000,False); sc=np.array([1,1.6,1]); t=cKDTree(np.c_[X[o]*sc,.05*NN[o]]); un=np.nonzero(conf<.999)[0]; sm=r.choice(un,min(70000,len(un)),False); dd,ii=t.query(np.c_[X[sm]*sc,.05*NN[sm]],k=24,workers=4); ww=np.exp(-(dd/(dd[:,:1]+.012))**2*3); lr=np.log(res[o][ii].clip(0)+.02); md=np.median(lr[:,:15],1,keepdims=True); ww=ww*np.exp(-np.clip(lr.mean(2)-md.mean(2),0,9)/.25); fc=(lr*ww[...,None]).sum(1)/ww.sum(1)[:,None]
dr=r.normal(size=(32,3)); dr/=np.linalg.norm(dr,axis=1,keepdims=True); ao=np.zeros(len(sm))
for q_ in dr: ao+=~ry.intersects_any(X[sm]+NN[sm]*.006,q_+NN[sm]*1.02)
ao/=32; d5,i5=cKDTree(np.c_[X[sm],.05*NN[sm]]).query(np.c_[X[un],.05*NN[un]],k=5,workers=4); w5=1/(d5+.002)**2; w5/=w5.sum(1,keepdims=True); mx=np.percentile(res[o],75); fill=(np.exp((fc[i5]*w5[...,None]).sum(1))-.02)*(.45+.55*(ao[i5]*w5).sum(1))[:,None]; res[un]=res[un]*conf[un,None]+fill.clip(0)*(1-conf[un,None])
# places seen badly or not at all: jeans keep to denim, shoes to black cloth over a pale sole
wm=1-ss(.08,.35,W.max(0)); lum=res.mean(1); dn=(X[:,1]<.06)&(X[:,1]>-.8)&(res[:,0]<1.15*res[:,2]); ref_=res[dn&(W.max(0)>.5)]; hue=np.median(ref_/np.maximum(ref_.mean(1,keepdims=True),.01),0); cap=np.percentile(ref_.mean(1),65); t_=wm*dn; res=res*(1-t_)[:,None]+t_[:,None]*hue*np.minimum(lum,cap)[:,None]
low_=X[:,1]+1; toe=ss(.0,.04,X[:,2])*(1-ss(.13,.17,low_)); t_=wm*toe; sole=1-ss(.040,.048,low_); shoe=(np.array([.60,.59,.57])*sole[:,None]+np.array([.075,.075,.08])*(1-sole)[:,None]); res=res*(1-t_)[:,None]+shoe*t_[:,None]
# no hard line where one picture hands over to the other
lab=np.where(conf[s]<.5,2,W[:,s].argmax(0)); sc=np.array([1,2.5,1]); t=cKDTree(X[s]*sc); d,j=t.query(X[s]*sc,k=90,workers=4); mix=(lab[j[:,:8]]!=lab[:,None]).mean(1)>.2; db=cKDTree(X[s][mix]).query(X[s],workers=4)[0]; lg=np.log(res[s].clip(0)+.02); sim=np.einsum('ijk,ik->ij',NN[s][j],NN[s]).clip(0,1); f_=lambda sg:(lg[j]*(np.exp(-(d/sg)**2)*sim+1e-9)[...,None]).sum(1)/(np.exp(-(d/sg)**2)*sim+1e-9).sum(1)[:,None]
g=np.clip(f_(.06)-f_(.012),-.7,.7)*np.exp(-(db/.05)**2)[:,None]; g=g[j[:,:14]].mean(1); res=(res+.02)*np.exp((g[i4]*w4[...,None]).sum(1))-.02; res=res.clip(0)
R=np.load('relief.npz'); dd,ii=cKDTree(R['X']).query(X,k=4,workers=4); ww=1/(dd+5e-4); rl=(R['h'][ii]*ww).sum(1)/ww.sum(1); hair=ss(.0,1,(X[:,1]-.55)/.1)*(res.mean(1)<.22); skn=((X[:,1]>.15)|(res[:,0]>1.35*res[:,2]))&(hair<.5)&(X[:,1]>-.2); k_=((1-conf)*(.55+.45*hair)+.25*hair*conf)*np.where(skn,.2,1); res*=np.exp(np.clip(rl/np.where(hair>.5,.0022,.003),-1.3,.8)*k_)[:,None]
g2=cv2.GaussianBlur(r.normal(size=(Z,Z)).astype(np.float32),(0,0),1.3); g2/=g2.std(); res*=(1+np.where(skn,.015,.07)*g2[y,x]*(1-conf))[:,None]
rn=r.normal(size=(Z,Z)).astype(np.float32); rn=cv2.GaussianBlur(rn,(0,0),.7); rn/=rn.std(); res*=(1+.02*rn[y,x])[:,None]
I=np.zeros((Z,Z,3),np.float32); I[y,x]=res; h=np.zeros((Z,Z),bool); h[y,x]=True; j=nd.distance_transform_edt(~h,return_distances=False,return_indices=True); I=I[j[0],j[1]]; mI=I.mean(-1,keepdims=True); I=mI+(I-mI)*np.where(I[...,:1]>1.2*I[...,2:],.76,.92); I*=np.where(I[...,:1]>1.2*I[...,2:],.9,1); G=float(sys.argv[1]) if len(sys.argv)>1 else 1.1; Image.fromarray((np.clip(I*G,0,1)*255).astype(np.uint8)).save('sheet.png')
