import sys; sys.path.insert(0,'/tmp/tr/body')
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
hd1=(J['part']>.5)&(J['part']<1.5); jk=cKDTree(J['V'][hd1]); jb=J['back'][hd1]; dj,ij=jk.query(X,k=3,workers=4); wj=1/(dj+1e-4); off=(jb[ij]*wj[...,None]).sum(1)/wj.sum(1)[:,None]*np.exp(-(dj[:,:1]/.03)**2); Xh=(X+off-J['t'])@J['R']/J['s']; Nh=NN@J['R']; lo_y=float(J['lo']); jwx=(J['jw'][hd1][ij]*wj).sum(1)/wj.sum(1); HW=np.maximum(ss(lo_y+.0,lo_y+.05,X[:,1]),ss(.1,.4,jwx))*(1-ss(.006,.014,dj[:,0]))
k2=cKDTree(J['V'][J['part']>1.5]); b2=J['back'][J['part']>1.5]; d2,i2=k2.query(X,k=3,workers=4); w2=1/(d2+1e-4); o2=(b2[i2]*w2[...,None]).sum(1)/w2.sum(1)[:,None]*np.exp(-(d2[:,:1]/.02)**2); Xw=(X+o2-J['t2'])@J['R2']/J['s2']; Nw=NN@J['R2']; T1,B1=float(J['T1']),float(J['B1']); WW=ss(T1,T1-.05,X[:,1])*ss(B1,B1+.05,X[:,1])*(1-ss(.006,.014,d2[:,0]))
P=[];W=[];Q=[];ED=[];names=[]; bias=dict(bfront=1,bback=.9,bleft=.55,bright=.55,hfront=1.15,hback=.8,hleft=.38,hright=.38,wfront=1.15,wback=.9,wleft=.45,wright=.45)
for d_ in('body','head','hand'):
    C=json.load(open(d_+'/cams.json')); FL=np.load(d_+'/flow.npz'); SC=json.load(open(d_+'/scale.json')); XX,NX=dict(body=(X,NN),head=(Xh,Nh),hand=(Xw,Nw))[d_]; GT=dict(body=(1-HW)*(1-WW),head=HW,hand=WW)[d_]; RR,SS_=(J['R2'],float(J['s2'])) if d_=='hand' else (J['R'],float(J['s']))
    for k in C:
        nm=dict(body='b',head='h',hand='w')[d_]+k; p=np.array(C[k]); A=axes(p); eye=np.array([0,0,1/p[3]])@A; tv=eye-XX; tv/=np.linalg.norm(tv,axis=1,keepdims=True); nv=(NX*tv).sum(1); tb=tv if d_=='body' else tv@RR.T; vis=np.zeros(len(X),bool); gate=GT>.001; fr=np.nonzero((nv>.03)&gate)[0]
        for j in np.array_split(fr,8): vis[j]=~ry.intersects_any(X[j]+NN[j]*.004+tb[j]*.003,tb[j])
        q=proj(p,XX); u,w_=q[:,0]*S,q[:,1]*S; zb=np.full((S,S),-9.); i=np.nonzero(vis)[0]; np.maximum.at(zb,(w_[i].astype(int).clip(0,S-1),u[i].astype(int).clip(0,S-1)),q[i,2]); zb=cv2.dilate(zb.astype(np.float32),np.ones((3,3))); R_=5 if k in('front','back') else 11; near=cv2.dilate(zb,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(R_,R_)))
        un=1 if d_=='body' else 1/SS_; clear=1-.95*ss(.02*un,.06*un,mp(near,u-.5,w_-.5)-q[:,2]); fl=FL[k].astype(np.float32); qx=u-.5+mp(fl[...,0],u-.5,w_-.5); qy=w_-.5+mp(fl[...,1],u-.5,w_-.5); H=SC[k]
        im=np.asarray(Image.open(f'{d_}/{k}_h.png').convert('RGB')); a=np.asarray(Image.open(f'{d_}/{k}_ha.png')); im,e=run_over(im,a,3*H); hx,hy=(qx+.5)*H-.5,(qy+.5)*H-.5; im=im.astype(np.float32); P.append(mp(im,hx,hy)/255); f4=max(1,H)*1.; sm=cv2.resize(cv2.GaussianBlur(cv2.resize(im,(im.shape[1]//4,im.shape[0]//4),interpolation=cv2.INTER_AREA),(0,0),(16 if d_=='head' else 7 if d_=='body' else 14)*H/4),im.shape[1::-1]); Q.append(mp(sm,hx,hy)/255); e=mp(e,hx,hy)/H*(1 if d_=='body' else .4); inside=(hy>2)&(hy<im.shape[0]-3)&(hx>2)&(hx<im.shape[1]-3); ED.append(e)
        W.append(vis*inside*clear*ss(.05,.5,nv)*np.clip(nv,0,1)*(.1+.9*ss(1,7,e))*ss(-3,1,e)*bias[nm]*GT); names.append(nm); del im,sm
P=np.array(P); W=np.array(W); Q=np.array(Q)
SV=np.array([ss(.36,.22,(p_.max(1)-p_.min(1))/np.maximum(p_.max(1),.02))*ss(.26,.40,p_.mean(1))*(ss(5,11,e_) if n_ in('bfront','hfront','wfront') else ss(13,22,e_)) for p_,e_,n_ in zip(P,ED,names)]); P0=P.copy(); r=np.random.default_rng(0); s=r.choice(len(X),60000,False); nn=cKDTree(X[s]); d4,i4=nn.query(X,k=4,workers=4); w4=1/(d4+.004); w4/=w4.sum(1,keepdims=True); ix=names.index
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
    va=np.median(Q[ia][sa&reg&(W[ia]>.15)],0); vb=np.median(Q[ib][sb&reg&(W[ib]>.15)],0); g=vb/np.maximum(va,.01); g=np.clip(g,.55,1.8); print(a_,'skin',va.round(2),'->',vb.round(2)); g=g*0+1 if a_=='hback' else g; gs=1+(g-1)*(.8 if a_!='hfront' else .5)
    for iq in [ia]+([ix('w'+a_[1:])] if a_[0]=='b' else []): t_=ss(1.15,1.5,Q[iq][:,0]/np.maximum(Q[iq][:,2],.01))*ss(.06,.14,Q[iq].mean(1)); P[iq]=P[iq]*(1+(gs-1)*t_[:,None]); Q[iq]=Q[iq]*(1+(gs-1)*t_[:,None])
    if a_[0]=='b':
        da=(X[:,1]<.0)&(X[:,1]>-.75); qa=np.median(Q[ia][da&(W[ia]>.15)&~sa],0); qb=np.median(Q[ib][da&(W[ib]>.15)&~sb],0); g=np.clip(qb/np.maximum(qa,.01),.6,1.7); gw=g
        for iq in (ia,ix('w'+a_[1:])): t_=(X[:,1]<.1)*(1-ss(1.15,1.4,Q[iq][:,0]/np.maximum(Q[iq][:,2],.01)))*(1-ss(.3,.45,Q[iq].mean(1))); P[iq]=P[iq]*(1+(gw-1)*t_[:,None]); Q[iq]=Q[iq]*(1+(gw-1)*t_[:,None])
        print('   denim',qa.round(2),qb.round(2))
# lilac light on the skin goes back to skin colour
for k in range(len(P)):
    if names[k][0]=='h': continue
    ql=Q[k]; lum=ql.mean(1); br=ql[:,2]/np.maximum(ql[:,0],.01); sel=(X[:,1]>.17)&(lum>.17)&(br<.62)&(W[k]>.1); 
    if sel.sum()<500: continue
    sk=np.median(ql[sel]/lum[sel,None],0); pl=P[k].mean(1); t_=ss(.60,.78,br)*ss(.12,.19,lum)*ss(.16,.2,X[:,1])*(1-ss(.62,.75,pl))*(pl>.05)*(1-ss(.80,.84,X[:,1])); P[k]=P[k]*(1-t_)[:,None]+(pl*(1-.18*ss(.2,.4,pl)))[:,None]*sk*t_[:,None]
for k in range(len(P)):
    if names[k]=='hfront' or names[k]=='bfront': continue
    ql=Q[k]; lum=ql.mean(1); sk_=ss(1.25,1.6,ql[:,0]/np.maximum(ql[:,2],.01))*(X[:,1]>.12); mx_=.36; g=np.where(lum>mx_,(mx_+(lum-mx_)*.25)/np.maximum(lum,.01),1); P[k]=P[k]*(1+(g-1)*sk_)[:,None]
w=W**4; tot=w.sum(0); conf=ss(.003,.03,W.max(0)); res=np.exp((np.log(P.clip(0)+.02)*w[...,None]).sum(0)/np.maximum(tot,1e-16)[:,None])-.02
print({n:'%.0f%%'%(100*((W.argmax(0)==i)&(W.max(0)>.02)).mean()) for i,n in enumerate(names)},'unseen %.0f%%'%(100*(conf<.5).mean()))
xm_=np.median(X[X[:,1]>.75,0]); zone=np.maximum(ss(.33,.37,X[:,1])*(1-ss(.72,.74,X[:,1]))*(1-ss(.115,.135,np.abs(X[:,0]-xm_))),ss(-.45,-.40,X[:,1])*(1-ss(.11,.14,X[:,1]))); silv=((SV*w).sum(0)/np.maximum(tot,1e-16)); silv=ss(.2,.6,silv)*zone*(1-ss(.0,-.2,NN[:,2])*(1-ss(.645,.665,X[:,1]))*(X[:,1]>.2)); g0=np.exp((np.log(P0.mean(-1).clip(0)+.02)*w).sum(0)/np.maximum(tot,1e-16))-.02; g0=np.maximum(.47*(g0/.60).clip(0,1.35)**1.7,.17*HW)[:,None]*np.array([.97,1.,1.05]); res=res*(1-silv)[:,None]+g0*silv[:,None]
# a chain painted on bare shoulder, where the shape has none, becomes skin
sh_=ss(.105,.125,np.abs(X[:,0]-xm_))*ss(.55,.58,X[:,1])*(1-ss(.70,.72,X[:,1]))*(1-HW); sh_=np.maximum(sh_,ss(.12,.15,X[:,1])*(1-ss(.50,.55,X[:,1]))*ss(.13,.16,np.abs(X[:,0]-xm_))); bs_=np.median(res[(np.abs(X[:,0]-xm_)>.12)&(X[:,1]>.5)&(X[:,1]<.66)&(res[:,0]>1.5*res[:,2])],0); lm_=res.mean(1); bad=sh_*np.maximum(ss(1.32,1.18,res[:,0]/np.maximum(res[:,2],.01))*ss(.24,.32,lm_),np.maximum(ss(.50,.58,lm_),ss(.15,.09,lm_)*ss(.54,.57,X[:,1]))); near=cKDTree(X[bad>.5][::3]).query(X,workers=4)[0]; bad=np.maximum(bad,sh_*np.exp(-(near/.006)**2)); print('shoulder',bs_.round(2),(bad>.5).mean().round(4))
gd=r.choice(np.nonzero((sh_>.3)&(bad<.05)&(W.max(0)>.1)&(res[:,0]>1.5*res[:,2])&(res.mean(1)>.26))[0],9000); bi=np.nonzero(bad>.01)[0]; dg,jg=cKDTree(X[gd]).query(X[bi],k=60,workers=4); wg=1/(dg+.01)**2; fl_=(res[gd][jg]*wg[...,None]).sum(1)/wg.sum(1)[:,None]; res[bi]=res[bi]*(1-bad[bi])[:,None]+fl_*bad[bi][:,None]
# spots no picture shows: what lies beside them at the same height, a little darker where closed in
o=r.choice(np.nonzero(W.max(0)>.12)[0],120000,False); sc=np.array([1,1.6,1]); t=cKDTree(np.c_[X[o]*sc,.05*NN[o]]); un=np.nonzero(conf<.999)[0]; sm=r.choice(un,min(70000,len(un)),False); dd,ii=t.query(np.c_[X[sm]*sc,.05*NN[sm]],k=24,workers=4); ww=np.exp(-(dd/(dd[:,:1]+.012))**2*3); lr=np.log(res[o][ii].clip(0)+.02); md=np.median(lr[:,:15],1,keepdims=True); ww=ww*np.exp(-np.clip(lr.mean(2)-md.mean(2),0,9)/.25); fc=(lr*ww[...,None]).sum(1)/ww.sum(1)[:,None]
dr=r.normal(size=(32,3)); dr/=np.linalg.norm(dr,axis=1,keepdims=True); ao=np.zeros(len(sm))
for q_ in dr: ao+=~ry.intersects_any(X[sm]+NN[sm]*.006,q_+NN[sm]*1.02)
ao/=32; d5,i5=cKDTree(np.c_[X[sm],.05*NN[sm]]).query(np.c_[X[un],.05*NN[un]],k=5,workers=4); w5=1/(d5+.002)**2; w5/=w5.sum(1,keepdims=True); mx=np.percentile(res[o],75); fill=(np.exp((fc[i5]*w5[...,None]).sum(1))-.02)*(.45+.55*(ao[i5]*w5).sum(1))[:,None]; res[un]=res[un]*conf[un,None]+fill.clip(0)*(1-conf[un,None])
lab=np.where(conf[s]<.5,99,W[:,s].argmax(0)); sc=np.array([1,2.0,1]); t=cKDTree(X[s]*sc); d,j=t.query(X[s]*sc,k=90,workers=4); mix=(lab[j[:,:8]]!=lab[:,None]).mean(1)>.2; db=cKDTree(X[s][mix]).query(X[s],workers=4)[0]; lg=np.log(res[s].clip(0)+.02); sim=np.einsum('ijk,ik->ij',NN[s][j],NN[s]).clip(0,1); f_=lambda sg:(lg[j]*(np.exp(-(d/sg)**2)*sim+1e-9)[...,None]).sum(1)/(np.exp(-(d/sg)**2)*sim+1e-9).sum(1)[:,None]
hd_=np.zeros(len(s)); hd_[:]=X[s][:,1]>lo_y+.06; g=np.clip(f_(.05)-f_(.012),-.6,.6)*np.exp(-(db/.04)**2)[:,None]*np.where(X[s][:,1]>.70,.35,1)[:,None]; g=g[j[:,:14]].mean(1); res=((res+.02)*np.exp(spread(g))-.02).clip(0)
# braids: whatever stands out like a cord is hair, whatever lies flat on cheek, forehead and neck is skin
CH=json.load(open('head/cams.json')); w_=W.argmax(0); seen=W.max(0)>.02; front_=np.isin(w_,[ix('hfront'),ix('bfront')])&seen
R0=np.load('relief.npz'); dd,ii=cKDTree(R0['X']).query(X,k=4,workers=4); ww=1/(dd+5e-4); rlh=(R0['h'][ii]*ww).sum(1)/ww.sum(1)
def inp(k,polys): q=proj(np.array(CH[k]),Xh); m=np.zeros((S,S),np.uint8); [cv2.fillPoly(m,[np.int32(a).reshape(-1,2)],1) for a in polys]; m=cv2.GaussianBlur(m.astype(np.float32),(0,0),3); return mp(m,q[:,0]*S-.5,q[:,1]*S-.5)*((Nh@axes(np.array(CH[k])).T)[:,2]>-.15)
arm=np.maximum(inp('left',[[185,358,285,342,285,372,185,388],[338,335,480,308,484,345,338,360],[112,360,150,360,185,400,185,475,115,465]]),inp('right',[[480,298,605,322,605,350,480,340],[652,325,738,340,738,372,652,352],[775,320,830,320,830,450,775,450]])); ear=np.maximum(inp('left',[[392,322,480,318,490,420,440,490,392,502]]),inp('right',[[488,330,592,330,585,440,548,468,488,425]]))
fsk=np.maximum(inp('left',[[180,380,392,365,392,500,480,500,500,640,560,700,400,830,330,690,180,690,130,560,180,480],[120,175,290,185,290,345,180,352]]),inp('right',[[600,350,780,380,800,560,740,620,600,600,560,760,450,640,480,440,560,470],[640,185,800,180,800,330,640,315]]))
hy=Xh[:,1]; cn=np.load('cord.npz'); dc,ic=cKDTree(cn['V']).query(Xh,k=5,workers=4); cord=ss(.30,.60,cn['c'][ic].mean(1))*(1-ss(.3,.7,np.maximum(np.maximum(arm,ear),inp('front',[[300,335,665,335,665,447,300,447],[405,380,555,380,560,500,400,500]]))))*(HW>.5)*ss(-.50,-.44,hy); mc_=np.load('mouth.npz'); mc_=mc_['nV'][mc_['loop']]; dm_=cKDTree(mc_).query(Xh,workers=4)[0]; cord*=ss(.10,.20,dm_)
base_sk=np.median(res[(fsk>.8)&(w_==ix('hfront'))&(res.mean(1)>.15)],0); print('skin',base_sk.round(2),'cord',(cord>.5).mean().round(3)); lum=res.mean(1); drk=fsk*(1-cord)*(1-front_)*(1-np.maximum(arm,ear))*(1-ss(.10,.19,lum))*(HW>.5); res=res*(1-drk)[:,None]+base_sk*.72*drk[:,None]
pat=.80+.45*np.sin(hy*210+np.arctan2(Nh[:,2],Nh[:,0])*2)*.5; hcol=np.array([.074,.069,.068])*(pat*np.exp(np.clip(rlh/.004,-1,1)*.5))[:,None]; res=res*(1-cord)[:,None]+hcol*cord[:,None]
# skin a little lighter, ink a little darker
sl=ss(1.35,1.6,res[:,0]/np.maximum(res[:,2],.01))*(X[:,1]>-.2)*(1-HW*.6); lq=res.mean(1); res=res*(1+sl*(-.03+.13*ss(.11,.27,lq)))[:,None]
# the front of the neck: even skin under the chin, with the cross and the letters from the close pictures
yj=np.quantile(X[jwx>.6,1],.01); zc=np.median(X[(X[:,1]>.6)&(X[:,1]<.66),2]); nk_=(1-ss(.1,.35,jwx))*ss(.555,.575,X[:,1])*(1-ss(yj+.05,yj+.07,X[:,1]))*(1-ss(.066,.082,np.abs(X[:,0]-xm_)))*ss(-.1,.25,NN[:,2])*(1-ss(.10,.35,silv)); print('chin at',yj.round(3),'neck',(nk_>.5).mean().round(4))
nl_=res.mean(1); ok_=(nk_>.5)&(res[:,0]>1.35*res[:,2])&(nl_>.10); nt_=np.quantile(res[ok_],.60,axis=0); print('neck skin',nt_.round(2)); sh2=(.70+.30*ss(yj+.02,yj-.06,X[:,1]))*(.72+.28*ss(0,.8,NN[:,2])); nk2=nk_*np.where(ok_,.75,1.); res=res*(1-nk2)[:,None]+(nt_*1.12*sh2[:,None])*nk2[:,None]
tx=np.zeros((400,800),np.uint8); cv2.putText(tx,'DUKE',(300,245),cv2.FONT_HERSHEY_TRIPLEX,2.1,255,6,cv2.LINE_AA); cv2.line(tx,(190,15),(192,190),255,9,cv2.LINE_AA); cv2.line(tx,(145,70),(235,66),255,9,cv2.LINE_AA); tx=cv2.GaussianBlur(tx.astype(np.float32)/255,(0,0),1.6); u_=((X[:,0]-xm_)/.13+.5)*800; v_=((yj-.004)-X[:,1])/.065*400; tk=mp(tx,np.clip(u_,0,799),np.clip(v_,0,399))*(u_>0)*(u_<799)*(v_>0)*(v_<399)*nk_; res*=np.exp(-.85*tk)[:,None]
# under the chin: no scribbles left over from the letters in the close picture
ch_=np.nonzero((X[:,1]>yj-.012)&(X[:,1]<yj+.045)&(np.abs(X[:,0]-xm_)<.075)&(NN[:,2]>-.3)&(silv<.3))[0]; sb_=ch_[::max(1,len(ch_)//6000)]; ii_=cKDTree(X[sb_]).query(X[ch_],k=260,workers=4)[1]; md_=np.concatenate([np.quantile(res[sb_][q],.6,axis=1) for q in np.array_split(ii_,40)]); w_=ss(yj-.012,yj-.004,X[ch_,1])*(1-ss(yj+.022,yj+.045,X[ch_,1]))*(1-ss(.055,.075,np.abs(X[ch_,0]-xm_)))*.9; res[ch_]=res[ch_]*(1-w_)[:,None]+md_*w_[:,None]
# the flanks, which the arms used to hide: plain skin
fx=np.abs(X[:,0]-xm_-.012); fl=ss(.095,.115,fx)*(1-ss(.176,.186,fx))*ss(.110,.116,X[:,1])*(1-ss(.50,.57,X[:,1]))*(1-ss(.72,.95,np.abs(NN[:,2]))); fi=np.nonzero(fl>.01)[0]; g_s=(X[:,1]>.17)&(X[:,1]<.45)&(fx>.09)&(fx<.165)&(res[:,0]>1.3*res[:,2])&(res.mean(1)>.1); base=np.median(res[g_s],0); print('flank',len(fi),base.round(2)); res[fi]=res[fi]*(1-.88*fl[fi])[:,None]+(base*(.92+.16*(X[fi,1]-.1)/.4)[:,None])*(.88*fl[fi])[:,None]
# the hands: skin all round, no leather, no loose white, two small rings
CW=json.load(open('hand/cams.json')); qf=proj(np.array(CW['front']),Xw); qi=np.stack([(qf[:,1]*S/4).astype(int).clip(0,S//4-1),(qf[:,0]*S/4).astype(int).clip(0,S//4-1)]); ins=WW>.3; zt=np.full((S//4,S//4),-9.); np.maximum.at(zt,(qi[0][ins],qi[1][ins]),qf[ins,2]); zt=nd.maximum_filter(zt,3)
def wp(polys): m=np.zeros((S,S),np.uint8); [cv2.fillPoly(m,[np.int32(a).reshape(-1,2)],1) for a in polys]; m=cv2.GaussianBlur(m.astype(np.float32),(0,0),4); return mp(m,qf[:,0]*S-.5,qf[:,1]*S-.5)
HP=wp([[165,430,245,352,345,385,430,468,442,550,412,583,290,583,215,545],[478,565,535,425,640,325,722,345,735,440,705,560,600,590,500,588]])*ss(.26,.18,zt[qi[0],qi[1]]-qf[:,2])*ins; rg_=np.maximum(np.exp(-(np.hypot(qf[:,0]*S-270,qf[:,1]*S-545)/13)**4),np.exp(-(np.hypot(qf[:,0]*S-655,qf[:,1]*S-550)/13)**4))*(W[ix('wfront')]>.1)
hs_=np.median(res[(HP>.8)&(W[ix('wfront')]>.4)&(res[:,0]>1.4*res[:,2])],0); lh=res.mean(1); uns=ss(.10,.03,W[ix('wfront')]); print('hands',hs_.round(2),(HP>.5).mean().round(4))
tgt=hs_*(np.clip(lh/hs_.mean(),.42,2.4)[:,None]*(1-uns)[:,None]+.80*uns[:,None]); lh=np.where(lh>.24,.24+(lh-.24)*.45,lh); res=res*(1+(lh/np.maximum(res.mean(1),.01)-1)*HP*(1-rg_))[:,None]; tgt=hs_*(np.clip(lh/hs_.mean(),.42,2.4)[:,None]*(1-uns)[:,None]+.80*uns[:,None]); bad=np.maximum(uns,ss(1.6,1.25,res[:,0]/np.maximum(res[:,2],.01)))*HP*(1-rg_); res=res*(1-bad)[:,None]+tgt*bad[:,None]
# broad bright patches of skin are held back: the app's own light comes on top
bs=skin(res[s])&(X[s][:,1]>.12)&(HW[s]<.5); tt=cKDTree(X[s][bs]); lv=res[s][bs].mean(1); d6,i6=tt.query(X[s],k=50,workers=4); w6=np.exp(-(d6/.022)**2)+1e-9; bl=spread((lv[i6]*w6).sum(1)/w6.sum(1)); sq=np.where(bl>.37,(.37+(bl-.37)*.3)/bl,1); rs=ss(1.25,1.45,res[:,0]/np.maximum(res[:,2],.01))*(X[:,1]>.12)*(1-HW); res=res*(1+(sq-1)*rs)[:,None]; sc_=np.median(res[s][bs]/res[s][bs].mean(1)[:,None],0); ch=res[s][bs]/np.maximum(res[s][bs].mean(1),.02)[:,None]; bc=spread((ch[i6]*w6[...,None]).sum(1)/w6.sum(1)[:,None]); lq=res.mean(1); pull=(sc_/np.maximum(bc,.05)); rt=res*(1+(pull-1)*.95); rt*=(lq/np.maximum(rt.mean(1),.01))[:,None]; res=res*(1-rs)[:,None]+rt*rs[:,None]
# muscle: the soft shading of chest, belly, back and arms gets the depth of the close pictures
lm2=np.log(res.mean(1).clip(0)+.02); tm=cKDTree(X[s][bs]); d7,i7=tm.query(X[s],k=40,workers=4); w7=np.exp(-(d7/.012)**2)+1e-9; nr=(np.where(1,lm2[s][bs][i7],0)*w7).sum(1)/w7.sum(1); d8,i8=tm.query(X[s],k=300,workers=4); w8=np.exp(-(d8/.035)**2)+1e-9; fr_=(lm2[s][bs][i8]*w8).sum(1)/w8.sum(1); df=np.clip(nr-fr_,-.5,.35); res=res*np.exp(spread(df)*.45*rs)[:,None]
# leather: the dusty print on the pants goes to dark brown-black, folds stay, the brown wear stays as a hint; shiny highlights come from the app's light
lum=res.mean(1); sknp=ss(1.45,1.8,res[:,0]/np.maximum(res[:,2],.01))*ss(.13,.2,lum); lea=(1-ss(.1,.4,HP))*(X[:,1]<.09)*ss(-.90,-.86,X[:,1])*(1-sknp)*(1-ss(.26,.42,lum)); 
s3=r.choice(len(X),60000,False); t3=cKDTree(X[s3]); base=t3.query(X[s3],k=30,workers=4)[1]; lb=np.log(lum[s3].clip(0)+.02)[base].mean(1); d3,i3=t3.query(X,k=4,workers=4); lb=lb[i3].mean(1); det=np.log(lum.clip(0)+.02)-lb; m0=np.median(lb[lea>.5]); nl=np.exp(np.log(.072)+.55*(lb-m0)+1.25*det); tint=np.array([1.10,1.0,.90]); col=res/np.maximum(lum,.01)[:,None]; col=.55*col+.45*tint; lcol=nl[:,None]*col; res=res*(1-lea)[:,None]+lcol*lea[:,None]; np.savez('leather.npz',X=X[::7].astype(np.float32),lea=lea[::7].astype(np.float32)); print('leather',(lea>.5).mean().round(2))
np.savez('texels.npz',X=X.astype(np.float32),res=res.astype(np.float32),W=W.max(0),lab=W.argmax(0))
R=np.load('relief.npz'); dd,ii=cKDTree(R['X']).query(X,k=4,workers=4); ww=1/(dd+5e-4); rl=(R['h'][ii]*ww).sum(1)/ww.sum(1); hair=ss(.0,1,(X[:,1]-.66)/.06)*(res.mean(1)<.22); skn=((X[:,1]>.15)|(res[:,0]>1.35*res[:,2]))&(hair<.5)&(X[:,1]>-.2); k_=((1-conf)*(.55+.45*hair)+.25*hair*conf)*np.where(skn,.2,1); res*=np.exp(np.clip(rl/np.where(hair>.5,.0022,.003),-1.3,.8)*k_)[:,None]
g2=cv2.GaussianBlur(r.normal(size=(Z,Z)).astype(np.float32),(0,0),1.3); g2/=g2.std(); res*=(1+np.where(skn,.015,.07)*g2[y,x]*(1-conf))[:,None]
rn=r.normal(size=(Z,Z)).astype(np.float32); rn=cv2.GaussianBlur(rn,(0,0),.7); rn/=rn.std(); res*=(1+.02*rn[y,x])[:,None]
I=np.zeros((Z,Z,3),np.float32); I[y,x]=res; h=np.zeros((Z,Z),bool); h[y,x]=True; j=nd.distance_transform_edt(~h,return_distances=False,return_indices=True); I=I[j[0],j[1]]; mI=I.mean(-1,keepdims=True); I=mI+(I-mI)*np.where(I[...,:1]>1.2*I[...,2:],.76,.92); I*=np.where(I[...,:1]>1.2*I[...,2:],.9,1); G=float(sys.argv[1]) if len(sys.argv)>1 else 1.1; I=np.clip(I*G,0,1)
# three small swatches in empty corners of the sheet, for the pieces that no picture paints: grills, mouth, hair
rs_=np.random.default_rng(5); sz=[96,48,96,96,64]; fr=(~h).astype(np.uint8); fr[:4]=fr[-4:]=0; fr[:,:4]=fr[:,-4:]=0; box=[]
for q_ in sz:
    e_=cv2.erode(np.pad(fr,1),np.ones((q_+4,q_+4)))[1:-1,1:-1]; ys_,xs_=np.nonzero(e_); assert len(ys_),q_; o_=np.argmax(ys_+xs_*.01); cy,cx=ys_[o_],xs_[o_]; y0_,x0_=cy-q_//2,cx-q_//2; box.append((int(x0_),int(y0_),q_)); fr[y0_-2:y0_+q_+2,x0_-2:x0_+q_+2]=0
g_=lambda n:np.stack(np.meshgrid((np.arange(n)+.5)/n,(np.arange(n)+.5)/n),-1)
a=g_(96); st=np.zeros((96,96)); 
for yy_ in range(9):
    for xx_ in range(9): c_=np.array([(xx_+.5+.5*(yy_%2))/9.5,(yy_+.5)/9]); d_=np.hypot(*(a-c_).transpose(2,0,1)); st=np.maximum(st,np.clip(1-d_/.062,0,1)**.6*rs_.uniform(.55,1.)); 
edge=np.clip(np.minimum(np.minimum(a[...,0],1-a[...,0]),np.minimum(a[...,1],1-a[...,1]))/.09,0,1); T0=((.36+.64*st)*(.32+.68*edge))[...,None]*np.array([.98,1.,1.03])
b_=g_(48)[...,1:]; lip=np.array([.52,.27,.25]); T1_=np.where(b_<.35,lip+(np.array([.36,.13,.14])-lip)*(b_/.35),np.array([.36,.13,.14])+(np.array([.05,.012,.016])-np.array([.36,.13,.14]))*np.clip((b_-.35)/.4,0,1))
a=g_(96); ln=cv2.GaussianBlur(rs_.normal(size=(96,96)).astype(np.float32),(0,0),sigmaX=.8,sigmaY=9); ln/=ln.std(); T2=(np.clip(.085+.11*np.exp(-((a[...,0]-.62)/.22)**2)+.028*ln,.03,.4)*(.55+.45*np.sin(np.pi*a[...,1])))[...,None]*np.array([1.04,1.,.97])
sk_=(X[:,1]>.17)&(X[:,1]<.30)&(np.abs(X[:,0]-xm_)>.11)&(np.abs(X[:,0]-xm_)<.165)&(res[:,0]>1.3*res[:,2])&(res.mean(1)>.1); print('side skin',sk_.sum()); T4=np.tile(np.median(I[y[sk_],x[sk_]],0),(64,64,1))
T3=np.clip(.075+.02*cv2.GaussianBlur(rs_.normal(size=(96,96)).astype(np.float32),(0,0),sigmaX=7,sigmaY=2.2)*13,.03,.2)[...,None]*np.array([1.03,1.,.95])
for (x0_,y0_,q_),t_ in zip(box,(T0,T1_,T2,T3,T4)): I[y0_:y0_+q_,x0_:x0_+q_]=t_.clip(0,1); 
json.dump(box,open('patch.json','w')); print('swatches',box); Image.fromarray((I*255).astype(np.uint8)).save('sheet.png')
