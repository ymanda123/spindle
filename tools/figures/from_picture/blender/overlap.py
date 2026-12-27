import os; W=os.path.join(os.path.abspath(os.environ.get('WORK','work')),'')
import numpy as np     # how much of the sheet is used by two places at once
D=np.load(W+'baked.npz'); V=D['V']; F=D['lv'].reshape(-1,3); U=D['uv'][D['ll']].reshape(-1,3,2); r=np.random.default_rng(0); n=4000000
e1=U[:,1]-U[:,0]; e2=U[:,2]-U[:,0]; ar=np.abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]); i=r.choice(len(F),n,p=ar/ar.sum()); a=r.random((n,2)); a=np.where(a.sum(1,keepdims=True)>1,1-a,a); b=np.c_[1-a.sum(1),a]; X=(V[F[i]]*b[...,None]).sum(1); u=(U[i]*b[...,None]).sum(1)
k=(u[:,1]*2048).astype(int)*2048+(u[:,0]*2048).astype(int); o=np.argsort(k,kind='stable'); k,X=k[o],X[o]; s=np.r_[0,np.nonzero(np.diff(k))[0]+1]; g=np.maximum.reduceat(X,s)-np.minimum.reduceat(X,s); bad=g.max(1)>.012; print('texels',len(s),'shared',bad.sum(), X[s[bad]][::max(1,bad.sum()//8)].round(2).tolist(), 'sheet used',ar.sum()/2)
