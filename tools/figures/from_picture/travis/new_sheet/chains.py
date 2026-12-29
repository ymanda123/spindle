"""The sheet's chains as real pieces: two tennis chains, an iced Cuban, the pendant, the ear studs. The soft ropes the shape model made come off first.
Run with the Python that has bpy. In: out/full.ply join.npz. Out: the same, cleaned, and chains.npz (kinds 0 pave, 1 stone, 7 silver)."""
import sys,types; import numpy as np
exec(open('chain_parts.py').read().split("bvh=BVH")[0].split("S=np.load")[0]); src=open('chain_parts.py').read()
from scipy import sparse as sp; from scipy.sparse.linalg import spsolve; from scipy.spatial import cKDTree
J=dict(np.load('join.npz')); D=np.load('full.npz'); V,F,part=D['V'].astype(float),D['F'],J['part']; wt=J['w']
lin=dict(cub=[(0,.553,.10),(.045,.572,.092),(.078,.608,.058),(.101,.650,.008),(.110,.688,-.035),(.095,.712,-.078),(.05,.704,-.100),(0,.700,-.108)],
 t1=[(0,.606,.066),(.045,.620,.052),(.075,.652,.012),(.086,.690,-.030),(.080,.716,-.065),(.045,.712,-.092),(0,.710,-.100)],
 t2=[(0,.584,.082),(.045,.602,.066),(.080,.640,.022),(.096,.682,-.030),(.088,.714,-.072),(.048,.708,-.096),(0,.705,-.104)])
def loop(p,m=400):
    p=np.array(p); q=np.r_[p,(p*[-1,1,1])[-2:0:-1]]; c=np.r_[q,q[:1]]; t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; from scipy.interpolate import CubicSpline as CS; return CS(t,c,bc_type='periodic')(np.linspace(0,t[-1],m,endpoint=False))
LP={k:loop(p) for k,p in lin.items()}; y,x=V[:,1],np.abs(V[:,0]); al=np.concatenate(list(LP.values()))
# clean skin: inside the band of chains and under the pendant the surface is stretched smoothly between its edges
dc=cKDTree(al).query(V)[0]; bot=np.interp(x,LP['cub'][:150,0],LP['cub'][:150,1]); hair=(V[:,2]<-.055); z0=(~hair)&(dc<.034)&(y>bot-.017)&(y<.70)|((x<.075)&(y>.485)&(y<.60)&(V[:,2]>.05)&(y>.0)); z0&=(V[:,2]>-.05)&(wt<.985)
E=np.r_[F[:,:2],F[:,1:],F[:,[0,2]]]; n=len(V); A=sp.coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr(); A.data[:]=1; Lp=sp.diags(np.asarray(A.sum(1)).ravel())-A; i=np.nonzero(z0)[0]; o=np.nonzero(~z0)[0]; B2=(Lp@Lp).tocsr()[i]+1e-6*Lp.tocsr()[i]; V2=V.copy(); V2[i]=spsolve(B2[:,i].tocsc(),-(B2[:,o]@V[o])); mv=np.linalg.norm(V2-V,axis=1); print('cleaned',len(i),'moved up to',mv.max().round(3)); V=V2; J['V']=V; J['clean']=z0.astype(float)
bvh=BVHTree.FromPolygons([tuple(v) for v in V],[tuple(map(int,f)) for f in F])
a=src.index("def smooth"); b=src.index("ring=lambda"); exec(src[a:b]); a=src.index("def frames"); b=src.index("# Cuban"); exec(src[a:b])
def rest(P,h):
    fr=P[:,2]>-.045; w=np.clip((P[:,2]+.06)/.03,0,1)
    for it in range(22):
        Q=P.copy()
        for a_,p in enumerate(P):
            if w[a_]<=0: continue
            q,nn,_,d=bvh.find_nearest(Vector(p)); q,nn=np.array(q),np.array(nn); g=(p-q)@nn; Q[a_]=p+nn*(h-g)*(1. if g<h else .35)*w[a_]
        S_=smooth(Q,6 if it<19 else 3); P=S_*w[:,None]+P*(1-w[:,None])
    c=P.mean(0); N=np.array([np.array(bvh.find_nearest(Vector(p))[1]) for p in P]); bk=(P-[0,0,-.03])*[1,.0,1]+[0,.02,0]; bk/=np.linalg.norm(bk,axis=1,keepdims=True); N=N*w[:,None]+bk*(1-w[:,None]); return P,smooth(N,14)
def run(name,me,h,step,kind,shear=0):
    P,N=rest(LP[name],h); m=int(round(even(P,10)[1]/step)); P1,_=even(P,m); N1=smooth(N[cKDTree(P).query(P1)[1]],5); T,B,N_=frames(P1,N1); place(me,P1,T,B,N_,kind,shear=shear); print(name,m,'links'); return P1
W,L,TH=.0235,.0205,.0040; run('cub',link(L,W,TH,1.),.0062,L*.52,0,.38)
rs=.0030; run('t1',stone(rs),.0042,rs*2.05,1); run('t2',stone(rs*1.12),.0045,rs*2.3,1)
# pendant: a raised plate with rounded ends and a pave face, hung from a bail
def slab(w,h,d,r,kind,c,uvr,dome=0):
    global n0
    K=48; an=np.linspace(0,2*np.pi,K,endpoint=False); cx=np.sign(np.cos(an))*np.abs(np.cos(an))**.45; sy=np.sign(np.sin(an))*np.abs(np.sin(an))**.6; rows=[(1.,0.),(1.,d*.7),(.93,d),(.6,d*(1+dome)),(.25,d*(1+1.3*dome))]; Pt=[]; 
    for k,hh in rows: Pt+= [(w*(1-(1-k)*min(1,h/w) if k>.9 else k)*a_,h*k*b_,hh) for a_,b_ in zip(cx,sy)]
    Pt.append((0,0,d*(1+1.4*dome))); P=np.array(Pt); f=[]; R_=len(rows)
    for r_ in range(R_-1):
        for q in range(K): a_,b_=r_*K+q,r_*K+(q+1)%K; f+=[(a_,b_,b_+K),(a_,b_+K,a_+K)]
    f+=[((R_-1)*K+q,(R_-1)*K+(q+1)%K,R_*K) for q in range(K)]; f=np.array(f); q,nn,_,_=bvh.find_nearest(Vector(c)); q,nn=np.array(q),np.array(nn); nn=nn*[.2,1,1]; nn/=np.linalg.norm(nn); ex=np.array([1.,0,0]); ex-=nn*(ex@nn); ex/=np.linalg.norm(ex); ey=np.cross(nn,ex); X=q+nn*.0035+P[:,:1]*ex+P[:,1:2]*ey+P[:,2:]*nn
    # flat facets
    tri=X[f]; fn=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12; vn=np.zeros_like(X); [np.add.at(vn,f[:,k],fn) for k in range(3)]; vn/=np.linalg.norm(vn,axis=1,keepdims=True); Vs.append(X); Ns.append(vn); Fs.append(f+n0); Us.append(np.c_[.5+P[:,0]/uvr[0],.5+P[:,1]/uvr[1]]); Ks.append(np.full(len(X),kind)); n0+=len(X); return q,nn,ex,ey
c=np.array([0,.522,.115]); q,nn,ex,ey=slab(.047,.0175,.0075,.01,0,c,(.10,.040),.25)
P_=[]; 
for k in range(46): a_=2*np.pi*k/46; P_.append(q+nn*.0095+ex*.0455*np.sign(np.cos(a_))*abs(np.cos(a_))**.45+ey*.0162*np.sign(np.sin(a_))*abs(np.sin(a_))**.6)
P_=np.array(P_); T,B,N_=frames(P_,np.tile(nn,(46,1))); place(stone(.0026),P_,T,B,N_,1)
slab(.012,.0125,.0065,.01,0,np.array([0,.560,.10]),(.05,.03),.2)
# ear studs
R_,s_,t_=J['R'],float(J['s']),J['t']
for sg in(1,-1):
    h=bvh.ray_cast(Vector((sg*.3,.795,STZ:=-.012)),Vector((-sg,0,0)),1.)
    if h[0] is None: print('no ear'); continue
    q=np.array(h[0]); n_=np.array([sg*.8,-.05,.6]); n_/=np.linalg.norm(n_); print('stud',q.round(3)); e1=np.cross([0,1,0],n_); e1/=np.linalg.norm(e1); e2=np.cross(n_,e1); place(stone(.0040),(q+n_*.002)[None],e1[None],e2[None],n_[None],1)
    ang=np.arange(12)*2*np.pi/12; rg=q+n_*.002+.0056*(np.cos(ang)[:,None]*e1+np.sin(ang)[:,None]*e2); place(stone(.0014),rg,np.tile(e1,(12,1)),np.tile(e2,(12,1)),np.tile(n_,(12,1)),1)
np.savez('chains.npz',V=np.concatenate(Vs),F=np.concatenate(Fs),N=np.concatenate(Ns),uv=np.concatenate(Us).clip(0,1),kind=np.concatenate(Ks)); print('triangles',sum(map(len,Fs))); np.savez('join.npz',**J); np.savez('full.npz',V=V,F=F)
