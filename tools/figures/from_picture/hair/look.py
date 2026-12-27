import sys; sys.path[:0]=['/tmp/lh','/tmp/g3d']
from strands import *; from see import view
o,P,C,l=strands(sys.argv[1] if len(sys.argv)>1 else 'g.bin'); n=len(o)-1; ln=np.array([np.linalg.norm(np.diff(P[o[i]:o[i+1]],axis=0),axis=1).sum() for i in range(n)]); print('len',np.percentile(ln,[5,50,95]),P.min(0),P.max(0),np.diff(o)[:9])
Q=[];K=[];r=np.random.default_rng(1)
V,N,mt,uv,ao,F,T=load('/home/user/spindle/figures/lana.bin'); hair=np.load('hair2.npy')
for i in range(n):
    p=P[o[i]:o[i+1]]; t=np.linspace(0,len(p)-1,60); j=t.astype(int).clip(0,len(p)-2); Q.append(p[j]+(p[j+1]-p[j])*(t-j)[:,None]); K.append(np.tile(np.float32([150,80,55])*r.uniform(.35,1.4),(60,1)))
Q=np.vstack(Q); K=np.vstack(K).clip(0,255); b=~hair; X=np.vstack([Q,V[b]]); c=np.vstack([K,samp(T,uv[b])]); ce=np.array([0,.68,0])
ims=[]
for a in(0,.9,-.9,3.14):
    from see import *; NN=np.vstack([np.tile([np.sin(a),.0,np.cos(a)],(len(Q),1)),N[b]]); ims.append(view(X,NN,c,a,S=700,sc=1.75,ce=ce,el=.05))
Image.fromarray(np.hstack(ims)).save('/tmp/ref/str.png')
