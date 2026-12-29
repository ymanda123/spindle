"""A stage microphone along the axis of the two fists, added to bits_body.npz: 6 dark body, 7 silver rings, 4 grille."""
import numpy as np
from hands_axis import AX,C0,RM
e1=np.cross(AX,[0,0,1.]); e1/=np.linalg.norm(e1); e2=np.cross(AX,e1); B=dict(np.load('bits_body.npz')); k0=B['kind']; o=[(B['V'],B['F'],B['N'],B['uv'],B['kind'])]
def turn(prof,kind,n=28,uv=None):
    p=np.array(prof,float); d=np.gradient(p,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; a=np.linspace(0,2*np.pi,n+1); c,s=np.cos(a)[None,:,None],np.sin(a)[None,:,None]; rd=c*e1+s*e2; V=C0+p[:,:1,None]*AX+p[:,1:2,None]*rd; N=d[:,0][:,None,None]*rd-d[:,1][:,None,None]*AX; i=np.arange(len(p)*(n+1)).reshape(len(p),n+1); q,r,t,u=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel(); F=np.r_[np.c_[q,r,t],np.c_[q,t,u]]
    V=V.reshape(-1,3); N=N.reshape(-1,3); fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); 
    if (fn*N[F[:,0]]).sum()<0: F=F[:,::-1]
    U=np.stack([np.repeat(np.linspace(0,1,n+1)[None],len(p),0),np.repeat(np.linspace(0,1,len(p))[:,None],n+1,1)],2).reshape(-1,2) if uv else np.full((len(V),2),.5); o.append((V,F,N,U,np.full(len(V),kind)))
turn([(-.150,.0005),(-.150,RM*.62),(-.147,RM*.74),(-.135,RM*.80),(-.05,RM*.93),(.06,RM),(.118,RM*1.12),(.136,RM*1.45),(.141,RM*1.62)],6)
b=RM*1.62; turn([(.139,b),(.140,b+.0035),(.146,b+.0045),(.152,b+.0035),(.153,b)],7)
R=.047; c=.190; th=np.linspace(np.arccos(-(c-.150)/R)*.98,0.001,13); eq=.0; turn([(c+R*np.cos(t)*1.02,R*np.sin(t)) for t in th],10,32,True)
turn([(c-.006,R*.99),(c-.005,R+.0022),(c+.005,R+.0022),(c+.006,R*.99)],7,32)
n=0; O=[[],[],[],[],[]]
for v,f,nn,u,k in o:
    for q,x in zip(O,(v,f+n,nn,u,k)): q.append(x)
    n+=len(v)
O=[np.concatenate(q) for q in O]; np.savez('bits_body.npz',V=O[0],F=O[1],N=O[2],uv=O[3],kind=O[4]); print('microphone',len(O[1])-len(B['F']))
