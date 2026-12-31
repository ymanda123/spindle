"""Last touches: even skin, neutral leather, chains' ghosts off, then the real tattoos from the photos; tiles for the pieces."""
import sys,json,numpy as np,cv2; from PIL import Image; from scipy.spatial import cKDTree; from scipy import ndimage as nd
D=np.load('texels.npz'); X,Xh,res,HW,NN,x,y=[D[k] for k in('X','Xh','res','HW','N','x','y')]; X=X.astype(float); Z=int(D['Z']); res=res.astype(float).clip(0,1); r=np.random.default_rng(0); A=json.load(open('anchors.json')); HB=json.load(open('hands.json'))
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1)); L=lambda q:q.mean(-1); rat=lambda q:q[:,0]/np.maximum(q[:,2],.01)
def spread(src,dst,val,k,med=False,nw=.03,m=30000):   # value of the nearby src spots at dst
    s=r.choice(src,min(80000,len(src)),False); t=cKDTree(np.c_[X[s],nw*NN[s]]); q=r.choice(dst,min(m,len(dst)),False); _,j=t.query(np.c_[X[q],nw*NN[q]],k=k,workers=4); v=np.median(val[s][j],1) if med else val[s][j].mean(1)
    d,j=cKDTree(np.c_[X[q],nw*NN[q]]).query(np.c_[X[dst],nw*NN[dst]],k=6,workers=4); w=1/(d+.002)**2; w/=w.sum(1,keepdims=True); return (v[j]*(w[...,None] if v.ndim>1 else w)).sum(1)
al=np.arange(len(X)); hand=np.zeros(len(X),bool)
for q in HB['hands']: hand|=np.linalg.norm(X-np.array(q[:3]),axis=1)<q[3]
body=HW<.5; l=L(res); rt=rat(res)
# --- hair hidden by the pictures' own headband: curls from a little further back
hz=np.nonzero((HW>.6)&(Xh[:,1]>-.12)&((Xh[:,1]>.28)|(Xh[:,2]<.12)))[0]; lo_=spread(hz,hz,l[hz.min()*0+np.arange(len(l))],60); dz=np.abs((Xh[hz]-np.array(A['band_c']))@np.array([0,-np.sin(A['band_tilt']),np.cos(A['band_tilt'])]))
bad=(dz<.42)&(Xh[hz,1]>.22); k_=np.zeros(len(hz)); k_[bad]=1; k_=np.maximum(ss(.50,.36,lo_)*bad,ss(.10,.03,dz)*bad); hp=np.nonzero((HW>.6)&(Xh[:,1]>.5)&(l>.4))[0]; k_=k_*0+spread(hz,hz,np.r_[np.zeros(0)] if 0 else (lambda t:(t.__setitem__(hz,k_),t)[1])(np.zeros(len(X))),40)
cu=np.asarray(Image.open('raw/hshot_u.png').convert('RGB')).astype(np.float32)/255; cu=cu[205:315,520:780]; cb=cv2.GaussianBlur(cu,(0,0),30); cu=(cu/cb*np.median(cb.reshape(-1,3),0)).clip(0,1); cu=np.vstack([cu,cu[::-1]]); cu=np.hstack([cu,cu[:,::-1]]); q=hz; pu=(Xh[q,0]*614)%cu.shape[1]; pv=((Xh[q,2]*.9-Xh[q,1]*.6)*614)%cu.shape[0]; tx=np.stack([np.concatenate([cv2.remap(cu[...,c],a_.astype(np.float32)[None],b_.astype(np.float32)[None],cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)[0] for a_,b_ in zip(np.array_split(pu,40),np.array_split(pv,40))]) for c in range(3)],1); k_=ss(.15,.75,k_)[:,None]; res[q]=res[q]*(1-k_)+tx*k_
print('hair under the band',bad.sum())
# --- skin or leather: arms and gloves by where they are, the rest by colour, then by vote
def along(n):
    t=A['limbs'][n]; p,q=np.array(t['a'],float),np.array(t['b'],float); ax=q-p; ln=np.linalg.norm(ax); d=X-p; s=d@ax/ln**2; return s,np.linalg.norm(d-(s.clip(-9,9))[:,None]*ax,axis=1)
arm=np.zeros(len(X),bool); hand[:]=False
for a_,b_,g in(('Lup','Lfore',A['palm_l']),('Rup','Rfore',A['palm_r'])):
    s1,r1=along(b_); s2,r2=along('Lup' if a_=='Lup' else 'Rback'); side=(X[:,0]>.33) if a_=='Lup' else (X[:,0]<-.33); near=body&side&(X[:,1]>-.02)&((X[:,2]>.0)|(X[:,1]>.2)); h_=near&(s1>A['cuff'])&(r1<.30); hand|=h_; arm|=near&~h_&((r1<.13)|(r2<.13)); 
tipd=np.minimum(np.linalg.norm(X-np.array(A['palm_l'][:3]),axis=1)/A['palm_l'][3],np.linalg.norm(X-np.array(A['palm_r'][:3]),axis=1)/A['palm_r'][3]); tips=hand&(tipd>1)
s0=((rt>1.33)&(l>.10)).astype(float); mid=np.abs(X[:,0]-A['mid']); front=X[:,2]>.05; s0[body&front&(l>.30)&(((X[:,1]>A['neckline'])&(mid<.17))|((X[:,1]>.33)&(mid<.115)))]=1; s0[arm|tips]=1
import os; sys.path.insert(0,'/tmp/dc/body'); os.chdir('/tmp/dc'); from fit import proj,axes
bc=np.array(json.load(open('body/cams.json'))['front']); uv_=proj(bc,X)[:,:2]*960; fl=np.load('body/flow.npz')['front'].astype(np.float32); ii=uv_.astype(int).clip(0,959); uv_=uv_+fl[ii[:,1],ii[:,0]]
PL=np.array([(296,216),(277,234),(272,250),(266,285),(260,315),(257,345),(200,346),(200,500),(500,500),(500,341),(432,341),(423,338),(416,328),(410,315),(406,290),(402,260),(400,216),(377,212),(383,240),(385,255),(386,285),(385,310),(380,328),(372,342),(360,355),(347,367),(335,374),(320,372),(303,363),(291,350),(282,335),(279,312),(280,285),(283,255),(289,240),(299,222)],np.float32); pm=np.zeros((960*4,960*4),np.uint8); cv2.fillPoly(pm,[np.int32(PL*4)],1); pin=pm[(uv_[:,1]*4).astype(int).clip(0,3839),(uv_[:,0]*4).astype(int).clip(0,3839)]>0
top=body&~arm&(uv_[:,1]<376)&((NN@axes(bc)[2])>np.where(X[:,1]>.58,-.55,-.12))&(X[:,2]>-.08)&(uv_[:,0]>240)&(uv_[:,0]<445); s0[top]=0; 
vote=spread(al,al,s0,40,nw=.01,m=200000); up=X[:,1]>HB['waist']; sk=body&~hand&up&(vote>.5)&~top|arm|tips|(top&~pin)|(body&~hand&((X[:,1]>.47)|((X[:,1]>.40)&(X[:,0]>.22))|((X[:,1]>.385)&(X[:,0]<-.215)))&~(pin&top))
lea=body&~sk
v=l[lea]; li=np.nonzero(lea)[0]; sat=(res[lea].max(1)-res[lea].min(1))/np.maximum(res[lea].max(1),.02); v=v*(1-.35*ss(.15,.4,sat)); tmp=np.zeros(len(X)); tmp[li]=np.log(v+.015); low=spread(li,li,tmp,260,nw=.01); md=np.median(low); v=np.exp(tmp[li]-.62*(low-md))-.015; v=np.where(v>.30,.30+(v-.30)*.35,v); res[lea]=v.clip(.01)[:,None]*np.array([1.,.985,1.03])
# --- skin of body and neck: one tone, soft shape, the sheet's scribbles lifted
sk2=sk&~tips; zone=np.nonzero(sk2|((HW>=.5)&(Xh[:,1]<-.35)&(Xh[:,2]<.12)&(rt>1.2)&(l>.1)))[0]; res0=res.copy(); good=zone[(rt[zone]>1.35)&(l[zone]>.16)&(l[zone]<.8)]; w1=spread(good,zone,np.log(res+.02),60,True); w2=spread(good,zone,np.log(res+.02),400,True,m=9000)
fr=np.nonzero((HW>.7)&(Xh[:,2]>.15)&(Xh[:,1]>-.3)&(Xh[:,1]<.1)&(rt>1.35)&(l>.3))[0]; tone=np.median(res[fr],0); tone=tone*np.array([.99,1.025,1.07]); print('tone',tone.round(3)); T_=np.log(tone*A['tone']+.02)
b=T_*.84+w2*.16+(w1-w2).clip(-.45,.15)*.45; keep=HW[zone]; b=np.exp(b)-.02; det=(l[zone]/np.maximum(np.exp(w1).mean(1),.02)).clip(.95,1.05); b=b*det[:,None]*(1+.02*r.normal(size=len(zone)))[:,None]; k=1-ss(-.55,-.35,Xh[zone,1])*(HW[zone]>=.5)*.6; res[zone]=res[zone]*(1-k)[:,None]+b*k[:,None]
g_=res[tips].mean(1); g_=(g_/max(np.median(g_),.02)).clip(.7,1.25); res[tips]=(tone*np.array([.98,.95,.95]))*g_[:,None]
# --- face: blue stage light and dark edges at its sides taken out, the middle left as pictured
fc=np.nonzero((HW>.5)&(Xh[:,2]>-.35)&(Xh[:,1]<.60)&(Xh[:,1]>-.75)&(l>.05))[0]; lat=ss(.15,.27,np.abs(Xh[fc,0])); ha=((Xh[fc,1]>np.interp(np.abs(Xh[fc,0]),[0,.24,.34,.41,.44],[.58,.53,.42,.27,.08]))&(Xh[fc,2]>.0))|((rt[fc]<1.6)&(Xh[fc,2]<=.0)&(Xh[fc,1]>-.06)); hr0=np.zeros(len(X)); hr0[fc]=ha
eye=(np.abs(Xh[fc,1]-A['eye_y'])<.115)&(np.abs(Xh[fc,0])<.31); c_=res[fc]; r_=rat(c_); hue=ss(1.62,1.35,r_)*ss(.14,.3,L(c_))*~eye*(np.abs(Xh[fc,0])>.13)*~ha; tgt=L(c_)[:,None]*tone/tone.mean()*np.array([1.0,1,1]); res[fc]=c_*(1-hue[:,None])+tgt*hue[:,None]
gd=fc[~ha&~eye&(L(res[fc])>.22)&(np.abs(Xh[fc,0])>.12)]; lw=np.zeros((len(X),3)); lw[fc]=spread(gd,fc,np.log(res+.02),26,True,nw=.01,m=90000); w_=(lat*~ha*~eye*(L(res[fc])>.12))[:,None]; lt=np.log(tone+.02); res[fc]=((res[fc]+.02)*np.exp((lt-lw[fc])*.85*w_)-.02).clip(0,1)
sd=fc[(~ha)&(~eye)&(np.abs(Xh[fc,0])>.17)]; ll=np.log(L(res[sd])+.02); tt=np.zeros(len(X)); tt[sd]=ll; mm_=spread(sd,sd,tt,30,True,nw=.01,m=90000); res[sd]*=np.exp(np.clip(mm_-ll,-.06,.6)*np.where(Xh[sd,2]>-.02,1,.3)*(np.abs(Xh[sd,1]+.43)>.02))[:,None]
red=np.nonzero((HW>.5)&(np.abs(Xh[:,0])>.33)&(rat(res)>2.05)&(Xh[:,1]<.15))[0]; res[red]=L(res[red])[:,None].clip(.2)*tone/tone.mean()
# --- tattoos
ink=np.zeros(len(X))
def samp(a,u,v): return cv2.remap(a.astype(np.float32),u.astype(np.float32)[None],v.astype(np.float32)[None],cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)[0] if len(u)<32000 else np.concatenate([samp(a,p,q) for p,q in zip(np.array_split(u,len(u)//30000+1),np.array_split(v,len(v)//30000+1))])
al=np.nonzero(sk&~tips)[0]
for n,t in A['limbs'].items():
    a=cv2.GaussianBlur(np.load(f'ref/{n}.npy').astype(np.float32),(0,0),.8); H,W_=a.shape; p,q=np.array(t['a'],float),np.array(t['b'],float); ax=q-p; ln=np.linalg.norm(ax); ax/=ln; v=np.array(t['view'],float); v-=ax*(v@ax); v/=np.linalg.norm(v); rg=np.cross(-ax,v); d=X[al]-p; s=d@ax/ln; e=d-(d@ax)[:,None]*ax; rad=np.linalg.norm(e,axis=1); th=np.arctan2(e@rg,e@v); on=(rad<t['r'])&(s>-.02)&(s<1.02)&(np.abs(th)<1.45)&((NN[al]@v)>-.15); t0,t1=t.get('part',[0,1]); u=(.5+.5*np.sin(th))*W_; vv=(t0+(t1-t0)*s)*H; i=np.nonzero(on)[0]; w=1-ss(1.15,1.42,np.abs(th[i])); ink[al[i]]=np.maximum(ink[al[i]],samp(a,u[i],vv[i])*w*t.get('k',1.))
# back: measured along the back from the corset's edge to the neck
a=cv2.GaussianBlur(np.maximum(np.load('ref/back.npy'),0).astype(np.float32),(0,0),1.); B=A['back']; lo,hi=np.array(B['corset'],float),np.array(B['neck'],float); u_=hi-lo; ln=np.linalg.norm(u_); u_/=ln; i=np.nonzero((sk|((HW>=.5)&(Xh[:,1]<-.2)))&(NN[:,2]<.25)&(X[:,1]>lo[1]-.02))[0]; d=X[i]-lo; s=(d@u_)/ln; px=597-d[:,0]/B['half']*B['pxhalf']; py=B['pylo']+(B['pyhi']-B['pylo'])*s; nb=u_@np.array([0,0,1.]); n_=np.cross(np.array([1.,0,0]),u_); n_=n_ if n_[2]<0 else -n_; w=ss(.02,.35,NN[i]@n_); ink[i]=np.maximum(ink[i],samp(a,px,py)*w)
ink=(ink*A['ink']).clip(0,.86); res=res*(1-ink[:,None])+res.mean(1,keepdims=True)*np.array([.30,.27,.27])*ink[:,None]
# --- hair: blonde kept warm, blue shade taken out
h=(HW>.5)&(rt<1.45)&(l>.30)&((Xh[:,1]>.38)|(Xh[:,2]<.1)); g=L(res[h]); warm=g[:,None]*np.array([1.13,1.01,.80]); res[h]=res[h]*.35+warm*.65
I=np.zeros((Z,Z,3),np.float32); I[y,x]=res; hh=np.zeros((Z,Z),bool); hh[y,x]=True; j=nd.distance_transform_edt(~hh,return_distances=False,return_indices=True); I=I[j[0],j[1]]
# tiles
y0=int(Z*.90); I[y0:]=.05; u=Image.open('raw/hshot_u.png').convert('RGB'); bx=A['ear_box']; e=np.asarray(u.crop([int(v) for v in bx]).resize((168,190),Image.LANCZOS)).astype(np.float32)/255; e=(e*1.35+.02).clip(0,1); I[y0+6:y0+196,6:174]=e; I[y0+6:y0+196,0:6]=e[:,:1]; I[y0+6:y0+196,174:182]=e[:,-1:]
g=np.random.default_rng(3); I[y0:,188:234]=.085+.03*g.random((Z-y0,46,1)); I[y0:,238:294]=.075+.03*cv2.GaussianBlur(g.random((Z-y0,56)).astype(np.float32),(0,0),1.5)[...,None]*2
st=np.repeat(.55+.45*g.random((1,48)),4,1)[...,None]*np.array([.97,.99,1.03]); I[y0:,298:490]=st.clip(0,1)
np.save('mask_skin.npy',np.c_[x,y][sk]); np.save('mask_lea.npy',np.c_[x,y][lea]); Image.fromarray((np.clip(I,0,1)*255).astype(np.uint8)).save('sheet.png'); print('skin',sk.sum(),'leather',lea.sum(),'ink',(ink>.2).sum())
