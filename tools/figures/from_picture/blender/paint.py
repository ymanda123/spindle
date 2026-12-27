"""The picture itself on every spot it shows; the studio-lit cloth, matched to the picture's tones, everywhere else."""
import os; WK=os.path.join(os.path.abspath(os.environ.get('WORK','work')),'')
from cam import *; from scipy.spatial import cKDTree; from scipy import ndimage as nd; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
W=np.load(WK+'warp.npz'); p=W['p']; low=float(open(WK+'low.txt').read()); D=np.load(WK+'baked.npz'); V=D['V']-[0,low,0]; N=D['N']; F=D['lv'].reshape(-1,3); U=D['uv'][D['ll']].reshape(-1,3,2).copy(); U[...,1]=1-U[...,1]; Z=2048; S0=D['sheet'].astype(np.float32); mat=D['mat']; names=[str(x) for x in D['names']]
Vc=V@RT; Nc=N@RT     # the way the picture's camera sees it
tid=np.full((Z,Z),-1,np.int32)
for i,t in enumerate(U*Z): cv2.fillConvexPoly(tid,np.round((t-.5)*16).astype(np.int32),i,shift=4)
y,x=np.nonzero(tid>=0); f=tid[y,x]; T=U[f]*Z; c=np.stack([x+.5,y+.5],1); v0,v1,v2=T[:,1]-T[:,0],T[:,2]-T[:,0],c-T[:,0]; d=v0[:,0]*v1[:,1]-v1[:,0]*v0[:,1]; d=np.where(np.abs(d)<1e-9,1e-9,d); b1=(v2[:,0]*v1[:,1]-v1[:,0]*v2[:,1])/d; b2=(v0[:,0]*v2[:,1]-v2[:,0]*v0[:,1])/d; B=np.clip(np.stack([1-b1-b2,b1,b2],1),0,1); B/=B.sum(1,keepdims=True)
X=(Vc[F[f]]*B[...,None]).sum(1); NN=(Nc[F[f]]*B[...,None]).sum(1); NN/=np.linalg.norm(NN,axis=1,keepdims=True)+1e-9; m=mat[f]; bk=S0[y,x]
A=axes(p); eye=np.array([0,0,1/p[3]])@A; tov=eye-X; L=np.linalg.norm(tov,axis=1,keepdims=True); tov/=L; nv=(NN*tov).sum(1); print('texels',len(X))
r=RI(trimesh.Trimesh(Vc,F,process=False)); seen=np.zeros(len(X),bool); fr=np.nonzero(nv>.05)[0]
for j in np.array_split(fr,8): seen[j]=~r.intersects_any(X[j]+NN[j]*.004+tov[j]*.003,tov[j])
im,al=pic(); q=proj(p,X)[:,:2]*1024-.5; mp=lambda a,i=cv2.INTER_LINEAR:np.concatenate([cv2.remap(a,k[:,0].astype(np.float32)[None],k[:,1].astype(np.float32)[None],i)[0] for k in np.array_split(q,len(q)//30000+1)])
a=np.asarray(Image.open(WK+'ye_in.png'))[...,3]; e=cv2.distanceTransform((a>200).astype(np.uint8),cv2.DIST_L2,5); e=cv2.GaussianBlur(e,(0,0),1); fill=nd.distance_transform_edt(e<3,return_distances=False,return_indices=True); im=im[fill[0],fill[1]]     # colours run a little past the outline
P=(mp(im.astype(np.float32))/255)**(1/.55); P=P.mean(1,keepdims=True)+(P-P.mean(1,keepdims=True))*.22; P=P*[.985,.992,1.03]
g4=cv2.resize(im.mean(-1).astype(np.float32),None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC); g4=cv2.GaussianBlur(g4,(0,0),2.2); yy,xx=np.mgrid[:4096,:4096]; g4=np.where((xx>4*440)&(xx<4*605)&(yy>4*335)&(yy<4*410),np.clip((g4-168)/22+.5,0,1),0).astype(np.float32); LT=np.concatenate([cv2.remap(g4,((k[:,0]+.5)*4-.5).astype(np.float32)[None],((k[:,1]+.5)*4-.5).astype(np.float32)[None],cv2.INTER_LINEAR)[0] for k in np.array_split(q,len(q)//30000+1)]); lin=lambda s:np.where(s<.04045,s/12.92,((s+.055)/1.055)**2.4); srgb=lambda l:np.where(l<.0031308,l*12.92,1.055*np.maximum(l,1e-9)**(1/2.4)-.055)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); gear=~np.isin(m,[names.index(k) for k in('body','mask','rubber')]); w=seen*np.where(gear,ss(.04,.16,nv),np.where(m==names.index('mask'),ss(.28,.6,nv),ss(.36,.64,nv)))*ss(2,8,mp(e))
# parts of the vest that only just hide from the picture (edges of straps) take the colour right beside them
hid=gear&(w<.6)&(nv>-.35)&(NN[:,2]>-.2); kv=np.nonzero(gear&(w>.95))[0]; dh,ih=cKDTree(X[kv]).query(X[hid],workers=4); near=dh<.012; hi_=np.nonzero(hid)[0][near]
# seen-ness smoothed along the skin itself, never across the cuts in the sheet
soft=np.nonzero(~gear&(nv>0))[0]; vis=seen.astype(np.float32); pk=np.random.default_rng(5).choice(soft,min(len(soft),150000),False); k1=cKDTree(np.c_[X[pk],.01*NN[pk]]); mv=vis[pk][k1.query(np.c_[X[pk],.01*NN[pk]],k=24,workers=4)[1]].mean(1); d5,i5=k1.query(np.c_[X[soft],.01*NN[soft]],k=5,workers=4); w5=1/(d5+3e-4); vis[soft]=np.clip(((mv[i5]*w5).sum(1)/w5.sum(1)-.55)/.4,0,1)
w=np.where(gear,w,vis*np.where(m==names.index('mask'),ss(.12,.72,nv),ss(.34,.62,nv))*ss(2,8,mp(e)))
P[hi_]=P[kv[ih[near]]]; LTk=LT*(w>.5); fl=(np.concatenate([cv2.remap(cv2.GaussianBlur(im,(0,0),9).astype(np.float32),k[:,0].astype(np.float32)[None],k[:,1].astype(np.float32)[None],1)[0] for k in np.array_split(q,len(q)//30000+1)])/255)**(1/.55)*.62; P=np.where(gear[:,None],np.maximum(P,fl*.45),np.maximum(P,fl)); w[hi_]=1
# tones: the studio light is mapped onto the picture's, cloth by cloth
ok=np.zeros((Z,Z),np.float32); ok[y,x]=1
sm2=np.zeros((Z,Z),np.float32); l0=srgb(np.clip(bk,0,1)).mean(1); sm2[y,x]=l0; base=(cv2.GaussianBlur(sm2,(0,0),3)/np.maximum(cv2.GaussianBlur(ok,(0,0),3),1e-3))[y,x]; det=np.clip(l0/np.maximum(base,.02),.6,1.35)**np.where(gear,.55,.6)
s=srgb(np.clip(bk,0,1)); l=base; lp=P.mean(1); Y=V[F[f]][:,0,1]; grp=np.where(np.isin(m,[names.index('body')])&(Y<.265),1,np.where(np.isin(m,[names.index('body')]),2,np.where(m==names.index('mask'),3,np.where(m==names.index('rubber'),4,np.where(False,5,0))))); out=s.copy()
for k in range(6):
    i=grp==k; o=i&(w>.8)&(l>.004)
    if k==4: o=(grp==1)&(w>.8)
    if not i.any() or o.sum()<500: print('few',k,i.sum(),o.sum()); continue
    qs=np.linspace(.04,.96,24); a,b=np.quantile(l[(i if k==4 else o)&(l>.004)],qs),np.quantile(lp[o],qs); 
    if k==4: b=b*.62
    a=np.maximum.accumulate(a+np.arange(24)*1e-6); nl=np.interp(l,np.r_[0,a,1],np.r_[0,b,max(b[-1],1) if k==5 else b[-1]*1.25]); hue=(P[o]/np.maximum(lp[o,None],1e-3)).mean(0); hue/=hue.mean(); nl=nl*(np.where(NN[:,2]<0,.66,1) if k==0 else 1); out[i]=((nl*det)[:,None]*hue)[i]; print(k,'picture',np.quantile(lp[o],[.05,.5,.95]).round(3),'hue',hue.round(2))
# near the picture's edge, carry its local brightness on around the body
o=np.nonzero(np.where(grp==3,(w>.55)&(nv>.3),(w>.9)&(nv>.45))&(grp!=5)&(l>.004))[0]; o=np.random.default_rng(0).choice(o,min(len(o),40000),False); lo=np.log(np.maximum(P[o].mean(1),.004)/np.maximum(out[o].mean(1),.004)); kd=cKDTree(np.c_[X[o],.02*NN[o]]); sm=np.random.default_rng(1).choice(len(X),60000,False); dd,ii=kd.query(np.c_[X[sm],.02*NN[sm]],k=60,workers=4); W2=np.exp(-(dd/.03)**2)+1e-12; r_=(lo[ii]*W2).sum(1)/W2.sum(1)*np.exp(-(dd[:,0]/.10)**2); d2,i2=cKDTree(np.c_[X[sm],.02*NN[sm]]).query(np.c_[X,.02*NN],k=6,workers=4); W3=1/(d2+1e-3)**2; gain=np.exp(np.clip((r_[i2]*W3).sum(1)/W3.sum(1),-.3,np.where(grp==3,.5,.22))); gain[grp==5]=1; out=out*gain[:,None]
out=np.where((gear&(NN[:,2]>-.3))[:,None],np.maximum(out,.062),out); res=P*w[:,None]+out*(1-w[:,None]); 
res=res*(1-LTk[:,None])+.93*LTk[:,None]     # crisp letters
# a little of the weave on top, so it holds up close
hf=np.zeros((Z,Z),np.float32); hf[y,x]=l; ok[...]=0; ok[y,x]=1; bl=cv2.GaussianBlur(hf,(0,0),2.5)/np.maximum(cv2.GaussianBlur(ok,(0,0),2.5),1e-3); hh=np.clip(hf/np.maximum(bl,.01),.75,1.3)[y,x]; res=res*(1+(hh-1)*.45*w*(grp!=5))[:,None]
Iw=np.zeros((Z,Z,3),np.float32); Iw[y,x]=res; h=np.zeros((Z,Z),bool); h[y,x]=True; j=nd.distance_transform_edt(~h,return_distances=False,return_indices=True); Iw=Iw[j[0],j[1]]
GA=float(sys.argv[1]) if len(sys.argv)>1 else 1.1; Image.fromarray((np.clip(Iw*GA,0,1)*255).astype(np.uint8)).save(WK+'sheet.png'); print('from the picture: %.0f%%'%(100*(w>.5).mean()))
