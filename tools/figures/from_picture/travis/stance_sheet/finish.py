"""Last touches on the painted sheet: stage light off the arms, clean denim behind the hands, the shaved sides dark."""
import sys,numpy as np,cv2; from PIL import Image; from scipy.spatial import cKDTree; from scipy import ndimage as nd
D=np.load('texels.npz'); X,Xh,res,HW,NN,x,y,Z=[D[k] for k in('X','Xh','res','HW','N','x','y','Z')]; Z=int(Z); res=res.astype(float); r=np.random.default_rng(0)
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1)); L=lambda q:q.mean(-1); ax=np.abs(X[:,0])
def base(m,R=.05,k=120,n=30000,q=45):
    """the usual colour around each spot: a median over neighbours that face the same way"""
    i=np.nonzero(m)[0]; s=r.choice(i,min(n,len(i)),False); t=cKDTree(np.c_[X[s],.05*NN[s]]); d,j=t.query(np.c_[X[s],.05*NN[s]],k=k,distance_upper_bound=R,workers=4); ok=j<len(s); v=np.where(ok[...,None],res[s][np.minimum(j,len(s)-1)],np.nan); md=np.nanpercentile(v,q,axis=1); d,j=t.query(np.c_[X[i],.05*NN[i]],k=6,workers=4); w=1/(d+.003); w/=w.sum(1,keepdims=True); return i,(md[j]*w[...,None]).sum(1)
body=(HW<.5)&((X[:,1]>.17)|((ax>.27)&(X[:,1]>.04))|((X[:,2]>.12)&(X[:,1]>.04)))&~((X[:,1]>.45)&(ax<.24)&(X[:,2]>.0)); isskin=lambda c:c[:,0]>1.3*c[:,2]
# stage light on arms and shoulders
i,b=base(body,.09,300); k=ss(1.15,1.35,b[:,0]/np.maximum(b[:,2],.01))*(X[i,1]>.04); f=np.ones(len(i)); lim=1.12*L(b); l=L(res[i]); over=l>lim; tgt=lim+(l-lim)*.12; w=k*over*ss(.17,.21,X[i,1]+9*(ax[i]>.27)+9*(X[i,2]>.12)); keep=res[i]*(tgt/np.maximum(l,.01))[:,None]; hue=b*(tgt/np.maximum(L(b),.01))[:,None]; mixh=ss(1.15,1.6,l/np.maximum(L(b),.01))[:,None]; new=keep*(1-mixh)+hue*mixh; res[i]+=(new-res[i])*w[:,None]
# the wide tone steps between two pictures
i,b=base((body|((HW<.5)&(X[:,1]>.35)))&(X[:,1]>.04),.05,200); g=np.log(L(b)+.02); s=r.choice(len(i),12000,False); d,j=cKDTree(X[i[s]]).query(X[i],k=160,workers=4); wide=np.median(g[s][j],1); res[i]*=np.exp(np.clip(wide-g,-.45,.3)*.8*ss(1.15,1.35,b[:,0]/np.maximum(b[:,2],.01)))[:,None]
# shoulder tops sit right under the app's lamp
up_=(HW<.5)&(X[:,1]>.30); i,b=base(up_,.05,200); top=np.zeros(len(X)); top[i]=ss(1.2,1.5,b[:,0]/np.maximum(b[:,2],.01)); top*=ss(.33,.42,X[:,1])*ss(.2,.9,NN[:,1]); res*=(1-.30*top)[:,None]
# denim behind the hands
z=(HW<.5)&(ax<.17)&(X[:,1]<.035)&(X[:,1]>-.30)&(X[:,2]<.03-.2*X[:,1]); den=(HW<.5)&(ax<.30)&(X[:,1]<-.12)&(X[:,1]>-.45)&(X[:,2]>-.1)&(res[:,0]<1.15*res[:,2])&(L(res)<.2); c=np.median(res[den],0); print('denim',c.round(3),z.sum()); bad=ss(1.02,1.2,res[:,0]/np.maximum(res[:,2],.01))+ss(.16,.24,L(res)); bad=np.where(X[:,1]>-.01,ss(1.25,1.45,res[:,0]/np.maximum(res[:,2],.01))*(L(res)>.05),bad); bad=np.clip(bad,0,1)*z; t=cKDTree(X[z]); q=np.nonzero(z)[0]; d,j=t.query(X[z],k=40,workers=4); bad[q]=np.clip(bad[q][j].mean(1)*2.2,0,1); res=res*(1-bad[:,None])+c*(.85+.3*np.clip(L(res)/.2,0,1))[:,None]*bad[:,None]
# shaved sides and partings
h=HW>.5; a=np.abs(Xh[:,0]); gray=1-ss(1.45,1.75,res[:,0]/np.maximum(res[:,2],.01)); side=h*ss(.18,.24,a)*ss(.26,.34,Xh[:,1])*(1-ss(.52,.66,Xh[:,2]))*gray; l=L(res); n=.085+(l-.085).clip(0)*.28; side=side*(l>.085); res=res*(1-side[:,None])+side[:,None]*(n[:,None]*np.array([1.1,1,.95]))
bk=h*ss(.05,-.1,Xh[:,2]) if False else h*(1-ss(-.15,.05,Xh[:,2])); l=L(res); up=bk*ss(-.1,.0,Xh[:,1])*(l>.09); n=.09+(l-.09)*.38; res*=(1+up*(n/np.maximum(l,.01)-1))[:,None]
nk=bk*(1-ss(-.1,.0,Xh[:,1]))*ss(1.35,1.6,res[:,0]/np.maximum(res[:,2],.01)); l=L(res); cap=.24; n=np.where(l>cap,cap+(l-cap)*.15,l); res*=(1+nk*(n/np.maximum(l,.01)-1))[:,None]
rn=r.normal(size=(Z,Z)).astype(np.float32); rn=cv2.GaussianBlur(rn,(0,0),.7); rn/=rn.std(); res*=(1+.02*rn[y,x])[:,None]
I=np.zeros((Z,Z,3),np.float32); I[y,x]=res; h=np.zeros((Z,Z),bool); h[y,x]=True; j=nd.distance_transform_edt(~h,return_distances=False,return_indices=True); I=I[j[0],j[1]]; G=float(sys.argv[1]) if len(sys.argv)>1 else 1.1; Image.fromarray((np.clip(I*G,0,1)*255).astype(np.uint8)).save('sheet.png')