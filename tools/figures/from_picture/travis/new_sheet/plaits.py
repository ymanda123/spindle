"""Woven plaits over the soft hair at the back and sides, laid on the head and hanging to the neck. Adds them to chains.npz as kind 2."""
import numpy as np,trimesh; from scipy.interpolate import PchipInterpolator as PC; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
J=np.load('join.npz'); D=np.load('full.npz'); R,s,t0=J['R'],float(J['s']),J['t']; H=(D['V']-t0)@R/s; ry=RI(trimesh.Trimesh(H,D['F'],process=False)); r=np.random.default_rng(2); Vs,Fs,Hs=[],[],[]; n0=0
def weave(K0,rad):
    global n0; t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K0,axis=0),axis=1))]; per=rad*3.6; m=int(t[-1]/per*7); g=np.linspace(0,t[-1],m); K=PC(t,K0)(g); T_=np.gradient(K,axis=0); T_/=np.linalg.norm(T_,axis=1,keepdims=True); O_=(K-[0,0,-.05])*[1,.25,1]; O_-=T_*(O_*T_).sum(1,keepdims=True); O_/=np.linalg.norm(O_,axis=1,keepdims=True); S_=np.cross(T_,O_); tp=np.interp(g/t[-1],[0,.06,.6,.92,1],[.55,1,.95,.62,.25]); ph=r.random()*6
    for k in range(3):
        a=2*np.pi*(g/per)+2*np.pi*k/3+ph; cen=K+S_*(np.sin(a)*rad*.52*tp)[:,None]+O_*(np.sin(2*a)*rad*.30*tp)[:,None]; w=6; an=np.linspace(0,2*np.pi,w,endpoint=False); X=cen[:,None]+(S_[:,None]*np.cos(an)[None,:,None]*.56+O_[:,None]*np.sin(an)[None,:,None]*.48)*rad*tp[:,None,None]; i=np.arange(m*w).reshape(m,w); j=np.roll(i,-1,1); f=np.r_[np.c_[i[:-1].ravel(),j[:-1].ravel(),j[1:].ravel()],np.c_[i[:-1].ravel(),j[1:].ravel(),i[1:].ravel()]]
        h=np.linalg.norm(X-K[:,None],axis=2)/(rad*tp[:,None]); Vs.append(X.reshape(-1,3)); Fs.append(f+n0); Hs.append(np.c_[h.ravel(),np.repeat((g/rad*.35+k/3)%1,w)]); n0+=m*w
def rad_at(ph,y):
    d=np.array([np.sin(ph),0,np.cos(ph)]); o=np.array([0,y,-.05]); l,_,_=ry.intersects_location((o+d*3)[None],-d[None]); return ((l-o)@d).max() if len(l) else .3
P=[(180,.12,180,-.50,.040),(167,.50,152,-.52,.044),(154,.60,141,-.56,.044),(142,.66,131,-.60,.044),(130,.66,122,-.64,.043),(118,.62,113,-.66,.041),(107,.52,104,-.60,.038)]
for p0,y0,p1,y1,rd in P:
    for sg in((1,-1) if p0<180 else (1,)):
        u=np.linspace(0,1,26); y=y0+(y1+r.uniform(-.05,.05)-y0)*u; ph=np.radians(p0+(p1-p0)*u**1.3+r.uniform(-1.5,1.5)*np.sin(3*u))*sg; q=np.array([rad_at(a,b) for a,b in zip(ph,y)]); k0=np.nonzero(y>-.40)[0][-1]; q[k0+1:]=q[k0]+np.minimum(np.maximum(q[k0+1:]-q[k0],0),.10*np.arange(1,26-k0)/3)
        for _ in range(3): q=np.maximum(np.convolve(np.pad(q,2,'edge'),np.ones(5)/5,'valid'),q-.012)
        q=q+rd*.55; K=np.c_[np.sin(ph)*q,y,np.cos(ph)*q-.05]; weave(K,rd)
V=np.concatenate(Vs)*s@R.T+t0; F=np.concatenate(Fs); m=trimesh.Trimesh(V,F,process=False)
if m.volume<0: F=F[:,::-1]; m=trimesh.Trimesh(V,F,process=False)
c=dict(np.load('chains.npz')); n=len(c['V']); np.savez('chains.npz',V=np.r_[c['V'],V],F=np.r_[c['F'],F+n],N=np.r_[c['N'],m.vertex_normals],uv=np.r_[c['uv'],np.concatenate(Hs).clip(0,1)],kind=np.r_[c['kind'],np.full(len(V),2)]); print('plaits',len(F))
