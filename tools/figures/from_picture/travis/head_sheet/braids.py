"""Woven braids along paths traced on the two profiles, in the head's own space, then set on the body."""
import sys; sys.path.insert(0,'/tmp/ty/head'); import os; os.chdir('/tmp/ty/head'); from pick import *; os.chdir('/tmp/ty')
from scipy.spatial import cKDTree
C=json.load(open('head/cams.json')); FL=np.load('head/flow.npz'); J=np.load('join.npz'); R0=.042
# path in the picture, on = lies on the head as far as this point, then hangs free
PT=dict(left=[([(383,78),(398,170),(412,250),(430,340),(450,405),(470,465),(488,505)],5,1.),([(535,105),(568,180),(592,260),(612,340),(632,420),(648,490)],2,.95),([(590,110),(655,185),(715,192),(775,162),(825,140)],0,.85),([(600,120),(672,225),(735,310),(805,350),(885,382)],0,.95),([(625,190),(675,290),(695,390),(745,490),(828,555)],0,.95),([(470,55),(560,85),(640,150),(700,240),(790,275)],1,.85)],
 right=[([(558,78),(545,170),(530,250),(512,330),(496,400),(480,460),(468,500)],5,1.),([(405,105),(368,180),(345,260),(325,340),(308,420),(292,490)],2,.95),([(350,110),(290,185),(225,192),(165,165),(118,140)],0,.85),([(345,120),(272,225),(205,305),(138,348),(58,385)],0,.95),([(318,190),(268,290),(245,390),(195,490),(108,555)],0,.95),([(470,55),(385,85),(305,150),(240,240),(150,285)],1,.85)])
hs=np.random.default_rng(0).choice(len(s),400000,False); HP,HN=s[hs],N[hs]; HT=cKDTree(HP)
Vs,Fs,Hs=[],[],[]; n0=0
def weave(K0,rad,seed):
    global n0; t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K0,axis=0),axis=1))]; from scipy.interpolate import PchipInterpolator as PC; per=rad*3.3; m=int(t[-1]/per*7); g=np.linspace(0,t[-1],m); K=PC(t,K0)(g); T_=np.gradient(K,axis=0); T_/=np.linalg.norm(T_,axis=1,keepdims=True); c0=np.array([0,0,-.1]); O_=K-c0; O_-=T_*(O_*T_).sum(1,keepdims=True); O_/=np.linalg.norm(O_,axis=1,keepdims=True); S_=np.cross(T_,O_); tp=np.interp(g/t[-1],[0,.08,.55,.9,1],[.8,1.05,1,.66,.22])
    for s_ in range(3):
        a=2*np.pi*(g/per)+2*np.pi*s_/3; cen=K+S_*(np.sin(a)*rad*.50*tp)[:,None]+O_*(np.sin(2*a)*rad*.30*tp)[:,None]; w=6; an=np.linspace(0,2*np.pi,w,endpoint=False); X=cen[:,None]+(S_[:,None]*np.cos(an)[None,:,None]*.55+O_[:,None]*np.sin(an)[None,:,None]*.48)*rad*tp[:,None,None]
        i=np.arange(m*w).reshape(m,w); j=np.roll(i,-1,1); f=np.r_[np.c_[i[:-1].ravel(),j[:-1].ravel(),j[1:].ravel()],np.c_[i[:-1].ravel(),j[1:].ravel(),i[1:].ravel()]]
        h=np.linalg.norm(X-K[:,None],axis=2)/(rad*tp[:,None]); Vs.append(X.reshape(-1,3)); Fs.append(f+n0); Hs.append(h.ravel()); n0+=m*w
for k in PT:
    p=np.array(C[k]); A=axes(p); q=proj(p,s); n=N@A.T; i=np.nonzero(n[:,2]>.05)[0]; px=q[i,:2]*960; fl=FL[k].astype(float); pi=px+fl[px[:,1].astype(int).clip(0,959),px[:,0].astype(int).clip(0,959)]; tr=cKDTree(pi); sk=s@A.T
    for path,on,sc in PT[k]:
        path=np.array(path,float); t=np.linspace(0,1,len(path)); g=np.linspace(0,1,40); P2=np.c_[np.interp(g,t,path[:,0]),np.interp(g,t,path[:,1])]; P2=np.c_[[np.convolve(np.pad(P2[:,c],3,'edge'),np.ones(7)/7,'valid') for c in(0,1)]].T; lim=t[on]; K=[]; dep=None; sh=np.zeros(2)
        for u,gg in zip(P2,g):
            d,j=tr.query(u,k=60); ok=d<14
            if gg<=max(lim,.06) and ok.any(): c=i[j[ok]]; c=c[q[c,2]>np.quantile(q[c,2],.5)]; X=s[c].mean(0)+N[c].mean(0)*R0*.9*sc; dep=(X@A.T)[2] if dep is None else .5*dep+.5*(X@A.T)[2]; sh=proj(p,X[None])[0,:2]*960-u; K.append(X)
            else:
                v=u+sh; w=1/(1-p[3]*dep); K.append(np.array([(v[0]/960-.5-p[5])/(p[4]*w),-(v[1]/960-.5-p[6])/(p[4]*w),dep])@A)
        K=np.array(K); K=np.c_[[np.convolve(np.pad(K[:,c],4,'edge'),np.ones(9)/9,'valid') for c in range(3)]].T; 
        # never inside the head: every spot is pushed out until it rests on hair, skin or glasses, then falls in one easy line
        for it in range(6):
            d,j=HT.query(K,k=25); n_=HN[j].mean(1); n_/=np.linalg.norm(n_,axis=1,keepdims=True); g_=((K-HP[j].mean(1))*n_).sum(1); need=np.clip(R0*sc*(1.0 if it<5 else .9)-g_,0,.2)*(d[:,0]<.14); K=K+n_*need[:,None]; K=np.c_[[np.convolve(np.pad(K[:,c],3,'edge'),np.ones(7)/7,'valid') for c in range(3)]].T
        weave(K[::3],R0*sc,0)
V=np.concatenate(Vs); F=np.concatenate(Fs); V=float(J['s'])*V@J['R'].T+J['t']; m=trimesh.Trimesh(V,F,process=False); 
if m.volume<0: F=F[:,::-1]; m=trimesh.Trimesh(V,F,process=False)
np.savez('braids.npz',V=V,F=F,N=np.asarray(m.vertex_normals),h=np.concatenate(Hs)); print('braids',len(V),len(F))
B=trimesh.load('out/full.ply',process=False); trimesh.util.concatenate([trimesh.Trimesh(B.vertices,B.faces,process=False),m]).export('out/view.ply')
