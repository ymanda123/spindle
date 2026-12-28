"""Every picture onto the side it shows; the sharpest view of each spot wins, seams between views are softened."""
import sys; from see import *; from scipy.spatial import cKDTree; from scipy import ndimage as nd; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
D=np.load('thin.npz'); V,F,N=D['V'].astype(float),D['F'],D['N'].astype(float); T0=np.load('uv.npz'); F=T0['lv'].reshape(-1,3); U=T0['uv'].reshape(-1,3,2).copy(); U[...,1]=1-U[...,1]; Z=2048; C=json.load(open('cams.json')); FL=np.load('flow.npz'); HD=np.load('head.npz'); S=960
tid=np.full((Z,Z),-1,np.int32)
for i,t in enumerate(U*Z): cv2.fillConvexPoly(tid,np.round((t-.5)*16).astype(np.int32),i,shift=4)
y,x=np.nonzero(tid>=0); f=tid[y,x]; T=U[f]*Z; c=np.stack([x+.5,y+.5],1); v0,v1,v2=T[:,1]-T[:,0],T[:,2]-T[:,0],c-T[:,0]; d=v0[:,0]*v1[:,1]-v1[:,0]*v0[:,1]; d=np.where(np.abs(d)<1e-9,1e-9,d); b1=(v2[:,0]*v1[:,1]-v1[:,0]*v2[:,1])/d; b2=(v0[:,0]*v2[:,1]-v2[:,0]*v0[:,1])/d; B=np.clip(np.stack([1-b1-b2,b1,b2],1),0,1); B/=B.sum(1,keepdims=True)
X=(V[F[f]]*B[...,None]).sum(1); NN=(N[F[f]]*B[...,None]).sum(1); NN/=np.linalg.norm(NN,axis=1,keepdims=True)+1e-9; print('texels',len(X),'of the sheet %.0f%%'%(100*len(X)/Z/Z))
ry=RI(trimesh.Trimesh(V,F,process=False)); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def mp(a,qx,qy,i=cv2.INTER_LINEAR): return np.concatenate([cv2.remap(a,k[None,:,0],k[None,:,1],i,borderMode=cv2.BORDER_REPLICATE)[0] for k in np.array_split(np.c_[qx,qy].astype(np.float32),len(qx)//30000+1)])
pad=lambda im:cv2.copyMakeBorder(im[:S,:S],0,S-min(S,im.shape[0]),0,S-min(S,im.shape[1]),cv2.BORDER_REPLICATE)
def run_over(im,a,er):      # colours of the figure run a little past its outline
    e=cv2.distanceTransform((a>160).astype(np.uint8),cv2.DIST_L2,5); j=nd.distance_transform_edt(e<er,return_distances=False,return_indices=True); return im[j[0],j[1]],e
P=[];W=[];Q=[];names=[]; bias=dict(front=1.25,back=1.25,left=1.,right=1.,q=.55,qb=.55,top=.6,head=2.2); lo=dict(q=.45,qb=.45,top=.6)
for k in list(C):
    p=np.array(C[k]); A=axes(p); eye=np.array([0,0,1/p[3]])@A; tv=eye-X; tv/=np.linalg.norm(tv,axis=1,keepdims=True); nv=(NN*tv).sum(1); vis=np.zeros(len(X),bool); fr=np.nonzero(nv>.05)[0]
    for j in np.array_split(fr,8): vis[j]=~ry.intersects_any(X[j]+NN[j]*.006+tv[j]*.004,tv[j])
    q=proj(p,X); u,w_=q[:,0]*S,q[:,1]*S
    zb=np.full((S//2,S//2),-9.); i=np.nonzero(vis)[0]; np.maximum.at(zb,((w_[i]/2).astype(int).clip(0,S//2-1),(u[i]/2).astype(int).clip(0,S//2-1)),q[i,2]); zb=cv2.dilate(zb.astype(np.float32),np.ones((3,3))); R_=41 if k in('left','right') else 9; near=cv2.dilate(zb,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(R_,R_)))     # stay clear of things standing in front
    clear=1-ss(.05,.14,mp(near,u/2-.5,w_/2-.5)-q[:,2]); fl=FL[k].astype(np.float32); qx=u-.5+mp(fl[...,0],u-.5,w_-.5); qy=w_-.5+mp(fl[...,1],u-.5,w_-.5)
    im,e=run_over(pad(np.asarray(Image.open(k+'_u.png').convert('RGB'))),mask(k),5); c=mp(im.astype(np.float32),qx,qy)/255; Q.append(mp(cv2.GaussianBlur(im.astype(np.float32),(0,0),11),qx,qy)/255); lo_=lo.get(k,.12); w=vis*clear*ss(lo_,lo_+.45,nv)*np.clip(nv,0,1)**2*bias[k]*(.12+.88*ss(1,9,mp(e,qx,qy)))*ss(-3,2,mp(e,qx,qy))
    if k in('left','right'): w*=1-.93*ss(.28,.36,X[:,1])*(1-ss(.62,.68,X[:,1]))*ss(.24,.30,np.abs(X[:,0]))
    if k=='q': w*=1+3*(X[:,0]<-.1)*ss(.1,.25,X[:,2])*(1-ss(-.25,-.15,X[:,1]))
    if k=='right': w*=1-.95*(X[:,0]<-.1)*ss(.1,.25,X[:,2])*(1-ss(-.25,-.15,X[:,1]))*(X[:,1]>-.8)*(np.abs(X[:,0])<.62)
    if k=='top': w*=1-ss(.05,.25,X[:,2])*(X[:,1]<.55)      # its own small copy of the letters stays out
    P.append(c);W.append(w);names.append(k)
    if k=='front':
        hm,ha=np.asarray(Image.open('head_u.png').convert('RGB')),np.asarray(Image.open('head_a.png')); hi,he=run_over(hm,ha,9); hx,hy=mp(HD['mx'],qx,qy),mp(HD['my'],qx,qy); P.append(mp(hi.astype(np.float32),hx,hy)/255); Q.append(mp(cv2.GaussianBlur(hi.astype(np.float32),(0,0),38),hx,hy)/255); W.append(w*bias['head']/bias['front']*(1-ss(1120,1185,hy))*ss(8,60,hx)*(1-ss(1332-60,1332-8,hx))); names.append('head')
P=np.array(P); W=np.array(W); mn=P.mean(-1,keepdims=True); sk=ss(.02,.05,P[...,:1]-P[...,2:])*((X[:,1]>.42)&(X[:,1]<.66)&(np.abs(X[:,0])<.17))[None,:,None]; P=mn+(P-mn)*(.22+.33*sk); Q=np.array(Q); qn=Q.mean(-1,keepdims=True); Q=qn+(Q-qn)*.22; P=(P+.012)/(Q+.012); kn_=lambda v,a,b:np.where(v>a,a+(b-a)*(1-np.exp(-(v-a)/(b-a))),v); ql=Q.mean(-1); vest=(np.abs(X[:,0])<.33)&(X[:,1]>.0)&(X[:,1]<.45); Q*=np.where(vest,1,kn_(ql,.17,.23)/np.maximum(ql,1e-4))[...,None]; P=np.where(vest[None,:,None],P,kn_(P,1.15,1.45))
# bring the views to one brightness, spot by spot, wide and gentle; the front and back set the tone
r=np.random.default_rng(0); s=r.choice(len(X),50000,False); K=cKDTree(X[s]); L=np.log(Q.mean(-1)+.02); ref=(np.where(W>.02,W,0)*L).sum(0)/np.maximum(np.where(W>.02,W,0).sum(0),1e-6); nn=cKDTree(X[s]); d4,i4=nn.query(X,k=4,workers=4); w4=1/(d4+.004); w4/=w4.sum(1,keepdims=True)
for k in range(len(P)):
    ok=W[k][s]>.02; 
    if ok.sum()<100: continue
    t=cKDTree(X[s][ok]); dd,ii=t.query(X[s],k=48,workers=4); g=((ref-L[k])[s][ok][ii]*np.exp(-(dd/.12)**2)).sum(1)/(np.exp(-(dd/.12)**2).sum(1)+1e-3); Q[k]*=np.exp(np.clip((g[i4]*w4).sum(1),-.6,.6))[:,None]
w=W**5; tot=w.sum(0); conf=ss(.01,.08,W.max(0)); det=np.exp((np.log(P.clip(.02))*w[...,None]).sum(0)/np.maximum(tot,1e-12)[:,None])
wl=(W**2.5)[:,s]; dd,ii=nn.query(X[s],k=60,workers=4); kn=np.exp(-(dd/.055)**2)*(np.einsum('ij,ikj->ik',NN[s],NN[s][ii])>.2); wl=np.array([(q_[ii]*kn).sum(1) for q_ in wl])/kn.sum(1)
wl=np.array([(q_[i4]*w4).sum(1) for q_ in wl])*(W>1e-4)+1e-9*W+1e-14; low=(Q*wl[...,None]).sum(0)/wl.sum(0)[:,None]; 
ax=np.abs(X[:,0]); arm=ss(.34,.40,ax)*ss(-.42,-.30,X[:,1]); med=np.median(low[arm>.9],0); low=low*(1-.5*arm[:,None])+.5*arm[:,None]*np.sqrt(low.clip(1e-3)*med); det=det**(1-.4*arm)[:,None]; hw=w[names.index('head')]/np.maximum(tot,1e-12); det=det**(1-.55*ss(.62,.68,X[:,1])*(1-hw))[:,None]
res=(det*(low+.012)-.012).clip(0)
print({n:'%.0f%%'%(100*((W.argmax(0)==i)&(W.max(0)>.1)).mean()) for i,n in enumerate(names)},'unseen %.0f%%'%(100*(conf<.5).mean()))
# unseen spots: the colours around them on the body, darkened by how closed-in they are
o=r.choice(np.nonzero(conf>.95)[0],60000,False); lp=res[o]; wh=lp.mean(1)<.45; o,lp=o[wh],lp[wh]; sm=r.choice(len(X),60000,False); dd,ii=cKDTree(np.c_[X[o],.06*NN[o]]).query(np.c_[X[sm],.06*NN[sm]],k=40,workers=4); ww=np.exp(-(dd/(dd[:,:1]+.03))**2*2); fc=(np.log(lp[ii]+.01)*ww[...,None]).sum(1)/ww.sum(1)[:,None]
dr=r.normal(size=(40,3)); dr/=np.linalg.norm(dr,axis=1,keepdims=True); ao=np.zeros(len(sm))
for q_ in dr: dv=q_+NN[sm]*1.02; ao+=~ry.intersects_any(X[sm]+NN[sm]*.008,dv)
ao=ao/40; d5,i5=cKDTree(np.c_[X[sm],.05*NN[sm]]).query(np.c_[X,.05*NN],k=8,workers=4); w5=1/(d5+.004)**2; w5/=w5.sum(1,keepdims=True); fill=np.exp((fc[i5]*w5[...,None]).sum(1))-.01; fill*=(.35+.65*(ao[i5]*w5).sum(1))[:,None]
res=res*conf[:,None]+fill.clip(0)*(1-conf[:,None]); np.savez('texels.npz',w=W.argmax(0).astype(np.int8),conf=conf)
# the hands hide the right thigh in every picture that faces it: it takes the left one, mirrored
m_=ss(.10,.18,-X[:,0])*ss(-.22,-.12,X[:,2])*(1-ss(-.22,-.12,X[:,1])); hand=(ax>.62)&(X[:,1]>-.75); m_[hand]=0; i=np.nonzero(m_>0)[0]; src=np.nonzero((X[:,0]>.05)&(X[:,1]<-.05)&(X[:,2]>-.35)&~hand)[0]; Mx=[-1,1,1]; dd,ii=cKDTree(np.c_[X[src],.05*NN[src]]).query(np.c_[X[i]*Mx,.05*NN[i]*Mx],k=3,workers=4); ww=1/(dd+1e-4)**2; ww/=ww.sum(1,keepdims=True); res[i]=res[i]*(1-m_[i,None])+(res[src][ii]*ww[...,None]).sum(1)*m_[i,None]
# weave, so it holds up close
rn=r.normal(size=(Z,Z)).astype(np.float32); rn=cv2.GaussianBlur(rn,(0,0),.7); rn/=rn.std(); res*=(1+.035*rn[y,x])[:,None]
I=np.zeros((Z,Z,3),np.float32); I[y,x]=res; h=np.zeros((Z,Z),bool); h[y,x]=True; j=nd.distance_transform_edt(~h,return_distances=False,return_indices=True); I=I[j[0],j[1]]; G=float(sys.argv[1]) if len(sys.argv)>1 else 1.25; Image.fromarray((np.clip(I*G,0,1)*255).astype(np.uint8)).save('sheet.png')
