"""Last touches on the painted sheet: stage light off the arms, clean denim behind the hands, the shaved sides dark."""
import sys,numpy as np,cv2; from PIL import Image; from scipy.spatial import cKDTree; from scipy import ndimage as nd
D=np.load('texels.npz'); X,Xh,res,HW,NN,x,y,Z=[D[k] for k in('X','Xh','res','HW','N','x','y','Z')]; isb,hb=D['isb'],D['hb']; Z=int(Z); res=res.astype(float); r=np.random.default_rng(0)
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1)); L=lambda q:q.mean(-1); ax=np.abs(X[:,0])

def base(m,R=.05,k=120,n=30000,q=45):
    """the usual colour around each spot: a median over neighbours that face the same way"""
    i=np.nonzero(m)[0]; s=r.choice(i,min(n,len(i)),False); t=cKDTree(np.c_[X[s],.05*NN[s]]); d,j=t.query(np.c_[X[s],.05*NN[s]],k=k,distance_upper_bound=R,workers=4); ok=j<len(s); v=np.where(ok[...,None],res[s][np.minimum(j,len(s)-1)],np.nan); md=np.nanpercentile(v,q,axis=1); d,j=t.query(np.c_[X[i],.05*NN[i]],k=6,workers=4); w=1/(d+.003); w/=w.sum(1,keepdims=True); return i,(md[j]*w[...,None]).sum(1)
body=~isb&(HW<.5)&((X[:,1]>.17)|((ax>.27)&(X[:,1]>.04))|((X[:,2]>.12)&(X[:,1]>.04)))&~((X[:,1]>.45)&(ax<.24)&(X[:,2]>.0)); isskin=lambda c:c[:,0]>1.3*c[:,2]
# stage light on arms and shoulders
i,b=base(body,.09,300); k=ss(1.15,1.35,b[:,0]/np.maximum(b[:,2],.01))*(X[i,1]>.04); f=np.ones(len(i)); lim=1.12*L(b); l=L(res[i]); over=l>lim; tgt=lim+(l-lim)*.12; w=k*over*ss(.17,.21,X[i,1]+9*(ax[i]>.27)+9*(X[i,2]>.12)); keep=res[i]*(tgt/np.maximum(l,.01))[:,None]; hue=b*(tgt/np.maximum(L(b),.01))[:,None]; mixh=ss(1.15,1.6,l/np.maximum(L(b),.01))[:,None]; new=keep*(1-mixh)+hue*mixh; res[i]+=(new-res[i])*w[:,None]
# the wide tone steps between two pictures
i,b=base((body|((HW<.5)&(X[:,1]>.35)))&(X[:,1]>.04),.05,200); g=np.log(L(b)+.02); s=r.choice(len(i),12000,False); d,j=cKDTree(X[i[s]]).query(X[i],k=160,workers=4); wide=np.median(g[s][j],1); res[i]*=np.exp(np.clip(wide-g,-.45,.3)*.8*ss(1.15,1.35,b[:,0]/np.maximum(b[:,2],.01)))[:,None]
# shoulder tops sit right under the app's lamp
up_=~isb&(HW<.5)&(X[:,1]>.30); i,b=base(up_,.05,200); top=np.zeros(len(X)); top[i]=ss(1.2,1.5,b[:,0]/np.maximum(b[:,2],.01)); top*=ss(.33,.42,X[:,1])*ss(.2,.9,NN[:,1]); res*=(1-(.40+.18*(X[:,2]>-.2))*top)[:,None]
# denim behind the hands
z=(HW<.5)&(ax<.17)&(X[:,1]<.035)&(X[:,1]>-.30)&(X[:,2]<.03-.2*X[:,1]); den=(HW<.5)&(ax<.30)&(X[:,1]<-.12)&(X[:,1]>-.45)&(X[:,2]>-.1)&(res[:,0]<1.15*res[:,2])&(L(res)<.2); c=np.median(res[den],0); print('denim',c.round(3),z.sum()); bad=ss(1.02,1.2,res[:,0]/np.maximum(res[:,2],.01))+ss(.16,.24,L(res)); bad=np.where(X[:,1]>-.01,ss(1.25,1.45,res[:,0]/np.maximum(res[:,2],.01))*(L(res)>.05),bad); bad=np.clip(bad,0,1)*z; t=cKDTree(X[z]); q=np.nonzero(z)[0]; d,j=t.query(X[z],k=40,workers=4); bad[q]=np.clip(bad[q][j].mean(1)*2.2,0,1); res=res*(1-bad[:,None])+c*(.85+.3*np.clip(L(res)/.2,0,1))[:,None]*bad[:,None]
# partings on the back
h=HW>.5
bk=h*ss(.05,-.1,Xh[:,2]) if False else h*(1-ss(-.15,.05,Xh[:,2])); l=L(res); up=bk*ss(-.1,.0,Xh[:,1])*(l>.09); n=.09+(l-.09)*.38; res*=(1+up*(n/np.maximum(l,.01)-1))[:,None]
nk=bk*(1-ss(-.1,.0,Xh[:,1]))*ss(1.35,1.6,res[:,0]/np.maximum(res[:,2],.01)); l=L(res); cap=.24; n=np.where(l>cap,cap+(l-cap)*.15,l); res*=(1+nk*(n/np.maximum(l,.01)-1))[:,None]
ear=(Xh[:,2]>-.04)&(Xh[:,2]<.21)&(Xh[:,1]>-.12)&(Xh[:,1]<.32)&(np.abs(Xh[:,0])<.56); thin=(HW>.5)&(D['thk']<.09)&((Xh[:,1]>-.20)|((np.abs(Xh[:,0])>.42)&(Xh[:,1]>-.42)))&~ear&(Xh[:,2]<.68)&~((Xh[:,1]<.32)&(Xh[:,2]>.45)); q=np.nonzero(thin|((HW>.5)&(np.abs(Xh[:,0])>.24)&(Xh[:,1]>-.42)))[0]; t=cKDTree(X[q]); d,j=t.query(X[q],k=24,workers=4); w=np.zeros(len(X)); w[q]=ss(.35,.7,thin[q][j].mean(1)); l=L(res).clip(.004); n=np.minimum(l,.02+.35*l.clip(0,.12)); res=res*(1-w[:,None])+w[:,None]*n[:,None]*np.array([1.08,1,.95])
fh=(HW>.5)*ss(.32,.5,Xh[:,1])*ss(.45,.65,Xh[:,2]); res*=(1-.18*fh)[:,None]
sh=(HW>.5)&(Xh[:,1]<-.35)&(Xh[:,2]<.45); i,b=base(sh,.05,150); w=np.where(HW[i]>.5,np.maximum(ss(.36,.44,np.abs(Xh[i,0])),ss(-.66,-.74,Xh[i,1])),1)*ss(1.2,1.5,b[:,0]/np.maximum(b[:,2],.01))*ss(.2,.9,NN[i,1]); w=np.where(HW[i]>.5,np.maximum(ss(.36,.44,np.abs(Xh[i,0])),ss(-.66,-.74,Xh[i,1])),1)*ss(1.2,1.5,b[:,0]/np.maximum(b[:,2],.01)); res[i]*=(1+w*((.17/np.maximum(L(b),.02))**.8-1).clip(-.6,0))[:,None]
# silver grills: the stones show instead of plain white
tt=(HW>.5)&(np.abs(Xh[:,0])<.17)&(Xh[:,1]<-.07)&(Xh[:,1]>-.36)&(Xh[:,2]>.35); l=L(res); w=tt*ss(.30,.45,l)*(1-ss(1.10,1.20,res[:,0]/np.maximum(res[:,2],.01))); n=.62*(l/.72).clip(0,1.15)**2.0; res=res*(1-w[:,None])+w[:,None]*n[:,None]*np.array([.98,1,1.03])
# cold studio light on the neck
rp=lambda a,b,c,d,v: ss(a,b,v)*(1-ss(c,d,v)); zn=rp(-.75,-.6,-.12,.05,Xh[:,1])*(1-ss(.18,.40,Xh[:,2]))*(D['thk']>.10); zt=rp(.30,.36,.74,.82,Xh[:,1])*rp(.28,.38,.72,.80,Xh[:,2])*ss(.12,.2,np.abs(Xh[:,0]))
for zz_,lo,cap in((zn,.13,.17),(zt,.17,.21)):
    # the light is judged on the skin around each spot, so ink stays darker than its surroundings
    i,b=base((HW>.5)&(zz_>.02),.22 if zz_ is zn else .075,500 if zz_ is zn else 300,n=9000 if zz_ is zn else 30000,q=70 if zz_ is zn else 55); lb=L(b); rb=b[:,0]/np.maximum(b[:,2],.01); w=zz_[i]*(1-ss(1.45,1.85,rb)); t_=np.minimum(lb,cap+.35*(lb-cap).clip(0))[:,None]*np.array([1.38,.91,.71]); gain=np.exp(np.log((t_+.01)/(b+.01)).clip(-1.4,.5)*w[:,None]); rel=L(res[i])/np.maximum(lb,.02); res[i]=res[i]*gain; hot=w*ss(1.05,1.35,rel); res[i]=res[i]*(1-hot[:,None])+t_*1.05*hot[:,None]; ink=w*(1-ss(.62,.92,rel)); res[i]*=(1-.22*ink)[:,None]
# shoulders and chest around the chain: cloudy patches out
near=cKDTree(X[(HW>.5)&(Xh[:,1]<-.35)]).query(X,distance_upper_bound=.1,workers=4)[0]; sh=~isb&(((HW>.5)&(Xh[:,1]<-.35)&(Xh[:,2]<.45))|((HW<=.5)&(X[:,1]>.38)&(X[:,2]>-.12)&(near<.07))); i,b=base(sh,.10,300); w=np.where(HW[i]>.5,np.maximum(ss(.36,.44,np.abs(Xh[i,0])),ss(-.66,-.74,Xh[i,1])),1)*ss(1.2,1.5,b[:,0]/np.maximum(b[:,2],.01))*ss(1.15,1.4,res[i,0]/np.maximum(res[i,2],.01))*.6*np.where(HW[i]>.5,1,1-ss(.03,.07,near[i]))*ss(.6,.9,L(res[i])/np.maximum(L(b),.02)); res[i]=res[i]*(1-w[:,None])+b*w[:,None]
v=ss(.35,1.0,hb[isb]); c=(.010+.075*v**1.5)*np.exp(.22*r.normal(size=v.shape)); res[isb]=c[:,None]*np.array([1.06,1,.97])
# the skin under the chains takes the colour of the skin around it, and runs into it without a line
zn=D['zn']&~isb; rb=res[:,0]/np.maximum(res[:,2],.01); src=np.nonzero(~isb&~zn&(rb>1.35)&(L(res)>.07)&(D['thk']>.1)&(X[:,1]>.25)&(X[:,1]<.85))[0]; src=r.choice(src,min(60000,len(src)),False); t=cKDTree(X[src]); ed=cKDTree(X[r.choice(np.nonzero(zn)[0],30000)]).query(X,distance_upper_bound=.09,workers=4)[0]; near=~isb&(zn|(ed<.08))&(rb>1.2); i=np.nonzero(near)[0]; s_=r.choice(i,min(30000,len(i)),False); d,j=t.query(X[s_],k=500,workers=4); w=np.exp(-(d/(d[:,:1]+.045))**2); c=np.exp((np.log(res[src][j]+.02)*w[...,None]).sum(1)/w.sum(1)[:,None])-.02; d,j=cKDTree(X[s_]).query(X[i],k=8,workers=4); w=1/(d+.004); c=(c[j]*w[...,None]).sum(1)/w.sum(1)[:,None]
i2,b=base(near,.05,200); g=np.where(zn[i],1.,.75*(1-ss(.015,.08,ed[i])))*np.where(HW[i]>.5,np.where(zn[i],1,0),1); fine=np.clip(res[i]/np.maximum(b,.02),.75,1.25); res[i]=res[i]*(1-g[:,None])+c*np.where(zn[i][:,None],1.,fine)*g[:,None]; zz=np.nonzero(zn&~near)[0]; res[zz]=c[cKDTree(X[i]).query(X[zz],workers=4)[1]] if len(zz) else res[zz]
# where the chains touch, they shade the skin
nr=np.nonzero(~isb&(D['dc']<.10))[0]; T_=np.load('thin.npz'); import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI; ry=RI(trimesh.Trimesh(T_['V'],T_['F'][int(T_['nb']):],process=False)); q=r.normal(size=(40,3)); q/=np.linalg.norm(q,axis=1,keepdims=True); oc=np.zeros(len(nr))
for k_ in q: oc+=ry.intersects_any(X[nr]+NN[nr]*.0012,k_+NN[nr]*1.05)
res[nr]*=(1-.80*(oc/40)**.8)[:,None]
rn=r.normal(size=(Z,Z)).astype(np.float32); rn=cv2.GaussianBlur(rn,(0,0),.7); rn/=rn.std(); res*=(1+.02*rn[y,x])[:,None]
I=np.zeros((Z,Z,3),np.float32); I[y,x]=res; h=np.zeros((Z,Z),bool); h[y,x]=True; j=nd.distance_transform_edt(~h,return_distances=False,return_indices=True); I=I[j[0],j[1]]; 
# the chains' two tiles: set stones, and one bright cut stone
yy,xx=np.mgrid[:102,:2048].astype(float); y0=Z-102; cx,cy=xx%10-5+(yy//9%2)*0,yy%9-4.5; cx=(xx+5*(yy//9%2))%10-5; rr=np.hypot(cx,cy); hv=np.random.default_rng(3).random((40,420)); fl=hv[(yy//9).astype(int),((xx+5*(yy//9%2))//10).astype(int)]; pv=.34+.66*fl**.8*(1-ss(2.2,5,rr))+.55*np.exp(-((cx+1.3)**2+(cy+1.3)**2)/1.6)*(fl>.45); pv=np.where(xx<400,pv,.50+.5*np.clip(1-np.abs(((np.arctan2(yy-51,xx-450)*4/np.pi)%1)-.5)*1.6,0,1)); I[y0:]=(pv[...,None]*np.array([.93,.96,1.])).clip(0,1); G=float(sys.argv[1]) if len(sys.argv)>1 else 1.1; Image.fromarray((np.clip(I*G,0,1)*255).astype(np.uint8)).save('sheet.png')