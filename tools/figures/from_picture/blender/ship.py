"""Baked model -> the app's figure file."""
import os; WK=os.path.join(os.path.abspath(os.environ.get('WORK','work')),'')
import sys,os; import sys; from load import *
D=np.load(WK+'baked.npz'); R=np.load(WK+'base.npz')['R']; V=D['V']@R; N=D['N']@R; uv=D['uv'][D['ll']]; uv=np.c_[uv[:,0],1-uv[:,1]]; k=np.c_[D['lv'],np.round(uv*8192).astype(int)]; _,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1); v=D['lv'][i]; V,N,uv,F=V[v],N[v],uv[i],inv.reshape(-1,3)
# faces buried inside other parts got no light at all: leave them out
u=uv[F]; S0=D['sheet'].astype(np.float32).max(2); Z=len(S0); lit=np.zeros(len(F))
for w in((1/3,1/3,1/3),(.7,.15,.15),(.15,.7,.15),(.15,.15,.7),(.45,.45,.1),(.1,.45,.45),(.45,.1,.45)):
    q=(u*np.array(w)[None,:,None]).sum(1); lit=np.maximum(lit,S0[(q[:,1]*Z).astype(int).clip(0,Z-1),(q[:,0]*Z).astype(int).clip(0,Z-1)])
fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); lit[(fn[:,2]>.15*np.linalg.norm(fn,axis=1))&(lit>0)]=1; lit[(D['mat']>0)&(fn[:,2]>0)&(V[F].mean(1)[:,2]>0)]=1
print('buried',(lit<2e-4).sum(),'of',len(F)); F=F[lit>=2e-4]; k,F=np.unique(F,return_inverse=True); F=F.reshape(-1,3); V,N,uv=V[k],N[k],uv[k]
s=.8/V[:,1].max() if V[:,1].max()>.86 else 1; V=V*s; N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-6)
im=Image.open(WK+'sheet.png'); b=io.BytesIO(); im.save(b,'WEBP',quality=91,method=6); mt=np.full(len(V),-.6); ao=np.ones(len(V))
big=int(len(V)>65535); a=lambda x,t:np.asarray(x).astype(t).tobytes(); pad=lambda x:x+b'\0'*(-len(x)%4)
d=[a(np.round(V*1e4),'<i2'),a(np.c_[np.round(N*127),np.round(mt*127)],'i1'),a(np.round(uv*65535),'<u2'),a(np.round(ao*255),'u1'),a(F,'<u4' if big else '<u2')]
open(sys.argv[1],'wb').write(struct.pack('<4sIII',b'FIG1',len(V),len(F)*3,big)+b''.join(map(pad,d))+b.getvalue()); print(len(V),len(F),V.min(0).round(2),V.max(0).round(2),os.path.getsize(sys.argv[1])//1024,'KB')
