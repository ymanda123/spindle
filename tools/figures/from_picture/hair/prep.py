import sys; sys.path[:0]=['/tmp/lh','/tmp/g3d']
from load import *; import json
V,N,mt,uv,ao,F,T=load('/home/user/spindle/figures/lana.bin'); hair=np.load('hair.npy'); fr=(np.abs(V[:,0])<.05)&(V[:,1]>.70)&(V[:,1]<.80); zn=V[fr][:,2].max(); print('nose z',zn)
face=(np.abs(V[:,0]-.002)<.043)&(V[:,1]>.69)&(V[:,1]<.797)&(V[:,2]>zn-.062); hair&=~face; np.save('hair2.npy',hair)
fh=hair[F].sum(1)>=2; Z=lambda P:np.c_[P[:,0],-P[:,2],P[:,1]]
def sub(m):
    f=F[m]; P=np.round(V*1e4).astype(int); u,i,inv=np.unique(P[f.ravel()],axis=0,return_index=True,return_inverse=True); t=inv.reshape(-1,3); ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]); return Z(V[f.ravel()[i]]),t[ok],uv[f][ok]
P,I,U=sub(fh); hy=V[F].mean(1); hd=(~fh)&(hy[:,1]>.62)&(np.abs(hy[:,0])<.1); Q,J,_=sub(hd); print(P.shape,I.shape,Q.shape)
U=U.copy(); U[...,1]=1-U[...,1]
tex=np.asarray(Image.fromarray(T).resize((1024,1024),3)); tex=np.dstack([tex,np.full(tex.shape[:2],255,np.uint8)]).astype(np.uint8)[::-1]
b=[]; meta={}; at=0
for k,a in dict(P=P.astype('<f4'),I=I.astype('<i4'),U=U.astype('<f4'),Q=Q.astype('<f4'),J=J.astype('<i4'),X=tex).items(): r=np.ascontiguousarray(a).tobytes(); meta[k]=[at,a.size]; b.append(r); at+=len(r)
open('www/in.bin','wb').write(b''.join(b)); json.dump(meta,open('www/in.json','w'))
