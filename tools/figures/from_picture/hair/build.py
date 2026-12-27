"""Strand hair for a figure made from a picture. AnyHair's solver (as shipped in Humanoit) gives the fall of the hair; the picture gives the waves."""
import sys; sys.path[:0]=['/tmp/lh','/tmp/g3d']
from strands import *; from scipy.spatial import cKDTree; import struct,os,trimesh
SRC='/tmp/lh/lana_before.bin'; OUT=sys.argv[1]; R=np.random.default_rng(11)
V,N,mt,uv,ao,F,T=load(SRC); T=np.load('face_sheet.npy'); hair=np.load('hair2.npy'); fh=hair[F].sum(1)>=2
def dots(f,n):
    ar=np.linalg.norm(np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]]),axis=1); i=R.choice(len(f),n,p=ar/ar.sum()); a=R.random((n,2)); a=np.where(a.sum(1,keepdims=True)>1,1-a,a); b=np.c_[1-a.sum(1),a]; m=lambda x:(x[f[i]]*b[...,None]).sum(1); return m(V),m(N),m(uv)
nz=lambda x:x/(np.linalg.norm(x,axis=-1,keepdims=True)+1e-9)
P,NN,U=dots(F[fh],260000); NN=nz(NN)
# only the outside of the hair, and none on the face
rm=trimesh.ray.ray_pyembree.RayMeshIntersector(trimesh.Trimesh(V,F,process=False)); out=~rm.intersects_any(P+NN*.004,NN); 
zn=V[(np.abs(V[:,0])<.05)&(V[:,1]>.7)&(V[:,1]<.8)][:,2].max(); onface=lambda p,g=0:(np.hypot((p[...,0]-.003)/(.052-g),(p[...,1]-.752)/(.062-g))<1)&(p[...,2]>zn-.066); keep=out&~onface(P); P,NN,U=P[keep],NN[keep],U[keep]; print('outside',keep.mean())
S3=cv2.GaussianBlur(T,(0,0),1.6); L=lab(samp(S3,U)); kd=cKDTree(P)
# which way the painted hair runs
d,i=kd.query(P,k=28,workers=4); w=np.exp(-(d/.0035)**2); q=P[i]-P[:,None]; q-=NN[:,None]*(q*NN[:,None]).sum(-1,keepdims=True); y=L[i,0]-(L[i,0]*w).sum(1,keepdims=True)/w.sum(1,keepdims=True)
A=np.einsum('nk,nka,nkb->nab',w,q,q)+NN[:,:,None]*NN[:,None]*1e-6+np.eye(3)*2e-8; g=np.linalg.solve(A,np.einsum('nk,nka,nk->na',w,q,y)[...,None])[...,0]
d,i=kd.query(P,k=48,workers=4); w=np.exp(-(d/.006)**2); G=np.einsum('nk,nka,nkb->nab',w,g[i],g[i]); tr=np.trace(G,axis1=1,axis2=2)+1e-6; G+=NN[:,:,None]*NN[:,None]*tr[:,None,None]*4; e,vv=np.linalg.eigh(G); pic=vv[...,0]; coh=np.clip((e[:,1]-e[:,0])/(e[:,1]+e[:,0]+1e-6),0,1)*np.clip(tr/w.sum(1)/3e4,0,1)
# the solver's own direction
o,SP,_,_=strands('g.bin'); TT=[];MM=[]
for k in range(len(o)-1): p=SP[o[k]:o[k+1]]; TT.append(np.gradient(p,axis=0)); MM.append(p)
TT=nz(np.vstack(TT)); MM=np.vstack(MM); d,i=cKDTree(MM).query(P,k=24,workers=4); w=1/(d+.004)**2; sol=nz((TT[i]*w[...,None]).sum(1)); sol=nz(sol-NN*(sol*NN).sum(1,keepdims=True))
pic*=np.sign((pic*sol).sum(1,keepdims=True)); front=np.clip((NN[:,2]-.05)/.25,0,1)*(P[:,2]>-.12); conf=front*np.clip(coh*1.6,0,1)
# soft waves, in step with their neighbours, where the picture shows nothing
Y=P[:,1]; az=np.arctan2(P[:,0],P[:,2]+.09); amp=np.clip((.83-Y)/.13,0,1)*.95; ph=2*np.pi*(Y/.085)+1.1*np.sin(az*2.3)+.6*np.sin(az*5+1); th=amp*np.cos(ph); bi=np.cross(NN,sol); wav=sol*np.cos(th)[:,None]+bi*np.sin(th)[:,None]
D=nz(wav*(1-conf)[:,None]+pic*conf[:,None])
for _ in range(3): d,i=kd.query(P,k=20,workers=4); D=nz(D[i].mean(1)); D=nz(D-NN*(D*NN).sum(1,keepdims=True))
relief=np.sin(ph)*amp*(1-conf)
# one auburn for all of it: lightness from the picture, hue learned from its clean front
fr=(conf>.35)&(L[:,1]<24); bins=np.arange(4,62,4.); A1=np.array([np.median(L[fr&(np.abs(L[:,0]-b)<4)][:,1:],axis=0) if (fr&(np.abs(L[:,0]-b)<4)).sum()>50 else [np.nan]*2 for b in bins]); 
for c in(0,1): ok=~np.isnan(A1[:,c]); A1[:,c]=np.interp(bins,bins[ok],A1[ok,c])
hue=lambda l:np.stack([np.interp(l,bins,A1[:,c])*(1.3,1.35)[c] for c in(0,1)],-1); print('hue',A1.round(0).tolist())
Lt=L[:,0]*conf+(24+5*relief+.35*(L[:,0]-30).clip(-12,12))*(1-conf); Lt=np.minimum(Lt,46)
# strands: from a dot on the hair, up and down along the flow
n=int(sys.argv[2]) if len(sys.argv)>2 else 4600; K=10; seed=R.choice(len(P),n,p=(lambda w:w/w.sum())(1+1.5*conf)); half=R.uniform(.03,.085,n); fly=R.random(n)<.05
def go(s):
    x=P[s].copy(); path=[x.copy()]; j=s.copy(); live=np.ones(n,bool); step=half/ (4*(K//2)); last=D[s]*sgn
    for t in range(4*(K//2)):
        d,i=kd.query(x,k=6,workers=4); w=1/(d+1e-3); dr=nz((D[i]*w[...,None]).sum(1))*sgn; off=d[:,0]>.006; dr=np.where(off[:,None],nz(last*.97+np.array([0,-.05*(sgn>0),0])),dr); near=P[i[:,0]]; last=dr; x=x+dr*step[:,None]; pull=np.where(off[:,None],0,(near-x)); m=NN[i[:,0]]; x=x+m*(pull*m).sum(1,keepdims=True)*.6
        if sgn>0: pass
        else: x=np.where(off[:,None],path[-1],x)
        path.append(x.copy())
    return np.stack(path,1)[:,::4]
sgn=1; dn=go(seed); sgn=-1; up=go(seed); C=np.concatenate([up[:,::-1],dn[:,1:]],1); K=C.shape[1]; print(C.shape)
d,i=kd.query(C.reshape(-1,3),k=4,workers=4); nn=nz(NN[i].mean(1)).reshape(n,K,3); idx=i[:,0].reshape(n,K); far=np.clip((d[:,0].reshape(n,K)-.006)/.02,0,1)
s=np.linspace(0,1,K); lift=R.uniform(.0008,.0045,n)+fly*R.uniform(.003,.008,n); arch=np.clip(np.minimum(s*4,1),0,1)
C=C+nn*(lift[:,None]*arch+relief[idx]*.0025*(1-far))[...,None]
tn=nz(np.gradient(C,axis=1)); side=nz(np.cross(tn,nn)+tn*0); tilt=R.uniform(-.35,.35,n)[:,None,None]; side=nz(side+nn*tilt)
wd=np.where(fly,.0007,R.uniform(.0010,.0019,n))[:,None]*np.clip(np.minimum(s*5+.15,(1-s)*2.6+.12),0,1)
tone=Lt[idx]; bad=onface(C).any(1); d_,i_=cKDTree(V).query(C,workers=4); skin=(~hair[i_])&(C[...,1]>.70)&(C[...,2]>-.02); bad|=skin.sum(1)>1; print('dropped',bad.mean()); frn=(nn[...,2]>.25)&(C[...,2]>-.005)&(C[...,1]>.775); sweep=np.maximum(np.clip((C[...,2]-.04)/.02,0,1)*np.clip((C[...,1]-.735)/.02,0,1),frn); chk=(C[...,1]>.69)&(C[...,1]<.80)&(C[...,2]>.0)&(np.abs(C[...,0])<.075); bad|=chk.sum(1)>1; low=(C[...,1]<.725)&(C[...,1]>.56)&(C[...,0]>-.08)&(C[...,0]<.055)&(C[...,2]>-.03); bad|=(sweep.mean(1)>.25)&(R.random(n)<.88)|(low.sum(1)>1); print('front',bad.mean()); wd=wd*(~bad)[:,None];  tone=cv2.blur(tone.astype(np.float32),(3,1)); tone=np.clip(tone*(1+R.normal(0,.13,n)[:,None])+R.normal(0,1.5,n)[:,None]+(lift[:,None]-.002)*900,3,58)
sv=np.stack([C-side*wd[...,None],C+side*wd[...,None]],2).reshape(-1,3); sn=np.repeat(tn.reshape(-1,3),2,0)
Z=3072; W=3200; tu=np.repeat(((Z+20+R.uniform(0,60,n))[:,None]+0*tone).ravel(),2)/W; tv=np.repeat((40+tone/60*1000).ravel(),2)/W
a=np.arange(n)[:,None]*K*2+np.arange(K-1)[None]*2; a=a[~bad].ravel(); sf=np.stack([a,a+1,a+2,a+1,a+3,a+2],1).reshape(-1,3)
# the painted hair stays underneath, darker, a little further in, in the same auburn
B=np.zeros((Z,Z),np.uint8); tri=(uv[F[fh]]*Z).astype(np.float32)
for t in tri: cv2.fillConvexPoly(B,np.int32(np.round(t*8)),255,cv2.LINE_8,3)
B=cv2.dilate(B,np.ones((5,5),np.uint8)); TL=cv2.cvtColor(T.astype(np.float32)/255,cv2.COLOR_RGB2LAB); Ls=cv2.GaussianBlur(TL,(0,0),2); skn=np.clip((Ls[...,0]-46)/9,0,1)*np.clip((np.hypot(Ls[...,1],Ls[...,2])-12)/4,0,1)*np.clip((27-Ls[...,1])/4,0,1); skn=np.maximum(skn,np.clip((Ls[...,0]-34)/9,0,1)*np.clip((19-Ls[...,1])/3,0,1)); fz=np.zeros((Z,Z),np.float32); tf=F[fh]; wf=np.clip((N[tf].mean(1)[:,2]-.1)/.25,0,1)*np.clip((V[tf].mean(1)[:,2]+.02)/.04,0,1); cz=V[tf].mean(1); nearf=(cz[:,2]>-.02)&(cz[:,1]>.62)&(cz[:,1]<.85)&(np.abs(cz[:,0])<np.where(cz[:,1]>.80,.05,.085)); nm=np.zeros((Z,Z),np.float32)
for t,w_,nf in zip(tri,wf,nearf): cv2.fillConvexPoly(fz,np.int32(np.round(t*8)),float(w_),cv2.LINE_8,3); cv2.fillConvexPoly(nm,np.int32(np.round(t*8)),float(nf),cv2.LINE_8,3)
fd=cv2.GaussianBlur(cv2.morphologyEx(np.load('face_done.npy').astype(np.float32),cv2.MORPH_CLOSE,np.ones((9,9))),(0,0),2); nm=cv2.dilate(nm,np.ones((25,25))); skn=np.maximum(skn,fd); fz=cv2.GaussianBlur(fz,(0,0),8); M=(cv2.GaussianBlur(B,(0,0),1.2)/255.*(1-skn*nm))[...,None]; wm=(TL[...,0]>46)&(np.hypot(TL[...,1],TL[...,2])<17)&(B>0)&(nm<.5); wm=cv2.GaussianBlur(cv2.dilate(wm.astype(np.float32),np.ones((23,23))),(0,0),4); Le=cv2.GaussianBlur(cv2.erode(TL[...,0],np.ones((61,61))),(0,0),12); TL[...,0]=TL[...,0]*(1-wm)+Le*wm; h=B>0; l=TL[h]
white=np.clip((l[:,0]-48)/10,0,1)*np.clip((20-np.hypot(l[:,1],l[:,2]))/6,0,1); nl=np.minimum(l[:,0],44)*(.80+.18*fz[h]); TL[h]=np.c_[nl,hue(nl)]*(1-white[:,None])+white[:,None]*np.c_[nl*.4+8,hue(nl*.4+8)]
T2=T*(1-M)+np.clip(cv2.cvtColor(TL,cv2.COLOR_LAB2RGB),0,1)*255*M
# purple and grey marks on the skin of the arms take the skin colour beside them
L2=cv2.cvtColor(T2.astype(np.float32)/255,cv2.COLOR_RGB2LAB); lav=np.clip((-L2[...,2]-0.5)/3,0,1)*np.clip((L2[...,0]-25)/10,0,1); lav=cv2.GaussianBlur(lav,(0,0),3)[...,None]*[1,1]; L2[...,1:]=L2[...,1:]*(1-lav)+lav*np.float32([1.2,4.5])  # violet stage light on the dress
c_=V[F].mean(1); fa=F[(c_[:,0]<-.15)&(c_[:,1]>.475)&(c_[:,1]<.55)&(c_[:,2]>.095)&(c_[:,2]<.21)]; Pa,Na,Ua=dots(fa,1500000); La=lab(samp(T2,Ua)); sk=(La[:,2]>13)&(La[:,0]>48)&(La[:,0]<76); m0=np.median(La[sk],0); bd=np.clip((13-La[:,2])/3,0,1); px=(Ua*Z).astype(int).clip(0,Z-1); W1=np.zeros((Z,Z),np.float32); W1[px[:,1],px[:,0]]=bd; W1=cv2.GaussianBlur(cv2.dilate(W1,np.ones((9,9))),(0,0),3)[...,None]; L2=L2*(1-W1)+W1*m0; print('arm',m0,bd.mean())  # and on the arm
T2=np.clip(cv2.cvtColor(L2.astype(np.float32),cv2.COLOR_LAB2RGB),0,1)*255
sheet=np.zeros((W,W,3),np.float32); sheet[:Z,:Z]=T2; sheet[Z:,:Z]=T2[-1:]; sheet[:Z,Z:]=T2[:,-1:]
yy=(np.arange(1100)-40)/1000*60; ramp=np.stack([np.tile(yy.clip(0,60)[:,None],(1,100)),*[np.tile(c[:,None],(1,100)) for c in hue(yy.clip(4,58)).T]],-1); ramp[...,1:]*=np.linspace(.82,1.14,100)[None,:,None]; sheet[0:1100,Z+6:Z+106]=np.clip(cv2.cvtColor(ramp.astype(np.float32),cv2.COLOR_LAB2RGB),0,1)*255
V2=V.copy(); V2[hair]-=N[hair]*.0012
Vs=[V2,sv]; Ns=[N,sn]; Us=[uv*Z/W,np.c_[tu,tv]]; Ss=[mt,np.full(len(sv),-1.)]; Fs=[F,sf+len(V)]
exec(open('flowers.py').read()) if os.path.exists('flowers.py') else None
V3,N3,U3,S3_,F3=np.vstack(Vs),np.vstack(Ns),np.vstack(Us),np.concatenate(Ss),np.vstack(Fs)
exec(open('headup.py').read())
# shade between the strands: how deep a point lies under the others
AO=np.concatenate([ao,np.ones(len(V3)-len(V))]); deep=cKDTree(C.reshape(-1,3)); sp_=sv; m=len(sp_); outw=np.repeat(nn.reshape(-1,3),2,0); cnt=np.array([len(x) for x in deep.query_ball_point(sp_+outw*.008,.007,workers=4)]); AO[len(V):len(V)+m]=np.clip(1.08-cnt/np.percentile(cnt,92)*.5,.45,1)
im=Image.fromarray(np.clip(sheet,0,255).astype(np.uint8)); b=io.BytesIO(); im.save(b,'WEBP',quality=87,method=6)
c=lambda x,t:np.asarray(x).astype(t).tobytes(); pad=lambda x:x+b'\0'*(-len(x)%4); dt=[c(np.round(V3*10000),'<i2'),c(np.column_stack([np.round(nz(N3)*127),np.round(S3_*127)]),'i1'),c(np.round(np.clip(U3,0,1)*65535),'<u2'),c(np.round(AO*255),'u1'),c(F3,'<u4')]
open(OUT,'wb').write(struct.pack('<4sIII',b'FIG1',len(V3),len(F3)*3,1)+b''.join(map(pad,dt))+b.getvalue()); print(len(V3),len(F3),os.path.getsize(OUT)//1024,'KB')
