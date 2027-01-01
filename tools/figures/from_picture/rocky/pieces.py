"""Real pieces: rollers, sunglasses, ear studs, flagpole and flag. All in the finished figure's space.
kind: 0 wrapped hair, 1 foam, 2 elastic, 3 black frame, 4 lens, 5 steel, 6 diamond, 7 flag (front), 8 flag (back). grp: 1 moves with the head, 2 stays"""
import sys; sys.path.insert(0,'/tmp/rk'); import json,numpy as np,trimesh,rollers; from scipy.interpolate import splprep,splev; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
D=np.load('full.npz'); m=trimesh.Trimesh(D['V'],D['F'],process=False); J=np.load('join.npz'); R,s,t=J['R'],float(J['s']),J['t']
H=trimesh.Trimesh((D['V']-t)@R/s,D['F'],process=False); rh=RI(H); rb=RI(m); Vs,Fs,Ns,Ks,Us,Gs=[],[],[],[],[],[]; n0=0; nrm=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def put(V,F,N,k,uv=None,g=1):
    global n0
    V,F,N=np.asarray(V,float),np.asarray(F,int),np.asarray(N,float)
    if g==1: V=s*V@R.T+t; N=N@R.T
    q=V[F]; b=(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])*N[F].sum(1)).sum(1)<0; F=F.copy(); F[b]=F[b][:,::-1]
    Vs.append(V);Fs.append(F+n0);Ns.append(nrm(N));Ks.append(np.full(len(V),k));Us.append(np.full((len(V),2),.5) if uv is None else uv);Gs.append(np.full(len(V),g)); n0+=len(V)
def quads(a,b,wrap=False):   # a rows x b columns -> faces
    i=np.arange(a*b).reshape(a,b); j=np.roll(i,-1,1); A,B,C,E=(i[:-1],j[:-1],i[1:],j[1:]) if wrap else (i[:-1,:-1],i[:-1,1:],i[1:,:-1],i[1:,1:]); return np.r_[np.c_[A.ravel(),B.ravel(),C.ravel()],np.c_[B.ravel(),E.ravel(),C.ravel()]]
def tube(P,rx,ry,k,g,up,n=10,uv=None):
    P=np.array(P,float); T=nrm(np.gradient(P,axis=0)); U=nrm(np.array(up,float)-T*(T@np.array(up,float))[:,None]); W=np.cross(T,U); a=np.linspace(0,2*np.pi,n,endpoint=False); rx=np.broadcast_to(rx,len(P)); ry=np.broadcast_to(ry,len(P))
    V=P[:,None]+np.cos(a)[None,:,None]*W[:,None]*rx[:,None,None]+np.sin(a)[None,:,None]*U[:,None]*ry[:,None,None]; N=np.cos(a)[None,:,None]*W[:,None]/rx[:,None,None]+np.sin(a)[None,:,None]*U[:,None]/ry[:,None,None]; uv=np.stack(np.meshgrid(a/(2*np.pi),np.linspace(0,1,len(P))),-1).reshape(-1,2); put(V.reshape(-1,3),quads(len(P),n,True),N.reshape(-1,3),k,uv,g)
def ball(c,r,k,g,n=12):
    b=trimesh.creation.uv_sphere(radius=1,count=[n,n]); v=np.asarray(b.vertices); put(np.array(c)+v*r,b.faces,v,k,None,g)
for k,v,f,n,uv in rollers.build(): put(v,f,n,k,uv)
# ---- sunglasses: two lenses with a thick black rim, bridge, arms to the ears, silver rivets
hit=lambda o,d:rh.intersects_location(np.array([o],float),np.array([d],float),multiple_hits=False)[0][0]
zb=hit((0,.10,3),(0,0,-1))[2]; Z0=zb+.032; zf=lambda x:Z0-.42*np.abs(x)**1.9; print('bridge z',zb.round(3))
O=np.array([(.056,.138),(.12,.152),(.20,.157),(.29,.161),(.345,.157),(.354,.11),(.338,.035),(.305,-.022),(.24,-.046),(.155,-.046),(.092,-.018),(.062,.055)]); ck,_=splprep(np.r_[O,O[:1]].T,s=.00015,per=1); u=np.linspace(0,1,44,endpoint=False); L=np.stack(splev(u,ck),1); T=nrm(np.roll(L,-1,0)-np.roll(L,1,0)); ot=np.c_[T[:,1],-T[:,0]]; c=L.mean(0); ot*=np.sign(((L-c)*ot).sum(1)).mean(); top=np.clip((L[:,1]-.05)/.1,0,1); w_=.024+.016*top
for sx in(-1,1):
    prof=[(0,-.022,(-1,0)),(0,.002,(-1,.4)),(.15,.009,(-.35,1)),(.8,.009,(.35,1)),(1,.001,(1,.35)),(1,-.026,(1,0))]; V=[];N=[]
    for a,z,(no,nz) in prof: q=L+ot*(w_*a)[:,None]; V.append(np.c_[sx*q[:,0],q[:,1],zf(q[:,0])+z]); N.append(np.c_[sx*ot[:,0]*no,ot[:,1]*no,np.full(44,nz,float)])
    put(np.concatenate(V),quads(6,44,True),np.concatenate(N),3)
    rg=[1,.8,.55,.28,0.02]; P=np.concatenate([c+(L-c)*a for a in rg]); q=np.repeat(rg,44); put(np.c_[sx*P[:,0],P[:,1],zf(P[:,0])-.006+.012*(1-q**2)],quads(5,44,True),np.c_[sx*(P[:,0]*.7+(P[:,0]-c[0])*.5),(P[:,1]-c[1])*.6,np.ones(len(P))],4,np.c_[.5+(P[:,0]-c[0])*2.6,.5-(P[:,1]-c[1])*3.5])
    # arm: from the hinge back to the ear, just off the skin
    zz=np.linspace(zf(.355)-.01,.06,12); yy=np.interp(zz,[.06,zz[0]],[.075,.150]); xs=[]
    for z,y in zip(zz,yy): xs.append(max(.372,abs(hit((sx*3,y,z),(-sx,0,0))[0])+.012))
    xs=np.minimum(np.array(xs),.455); xs=np.convolve(np.r_[[xs[0]]*2,xs,[xs[-1]]*2],np.ones(5)/5,'valid'); xs[0]=.368; tube(np.c_[sx*xs,yy,zz],.010,np.linspace(.030,.019,12),3,1,(0,1,0),10)
    tube([(sx*.335,.150,zf(.335)-.004),(sx*.362,.151,zf(.36)-.006),(sx*.374,.150,zz[0]+.002),(sx*.372,.150,zz[0]-.03)],.014,.027,3,1,(0,1,0),10)
    for i in(0,1): ball((sx*(.338+.014*i),.158,zf(.34)+.010-.004*i),.0065,5,1,8)
x=np.linspace(-.075,.075,9); tube(np.c_[x,.118+.022*(1-(x/.075)**2),zf(x)-.004],.013,.017,3,1,(0,1,0),10)
# ---- ear studs
for sx in(-1,1):
    P=hit((sx*3,-.235,.062),(-sx,0,0)); c=P+[sx*.012,0,.004]; out=nrm(np.array([sx*.9,0,.35])); a=np.arange(8)*np.pi/4; u_=nrm(np.cross(out,[0,1,0])); w=np.cross(out,u_); ring=lambda r,h:c+r*(np.cos(a)[:,None]*u_+np.sin(a)[:,None]*w)+h*out; r=.034; q0,q1,q2=ring(r*.55,r*.55),ring(r,r*.1),ring(r*.8,-r*.5); T=[]
    for i in range(8): j=(i+1)%8; T+=[[c+out*r*.58,q0[i],q0[j]],[q0[i],q1[i],q0[j]],[q0[j],q1[i],q1[j]],[q1[i],q2[i],q1[j]],[q1[j],q2[i],q2[j]]]
    T=np.array(T); fn=nrm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])); fl=((T.mean(1)-c)*fn).sum(1)<0; fn[fl]*=-1; g=np.random.default_rng(5).random(len(T)); put(T.reshape(-1,3),np.arange(len(T)*3).reshape(-1,3),np.repeat(fn,3,0),6,np.repeat(np.c_[g,g*0+.5],3,0))
# ---- pole: through the fist, over the right shoulder, behind the head
V=np.asarray(m.vertices); f=V[(V[:,0]<-.24)&(V[:,1]>.455)&(V[:,1]<.53)]; HC=np.array([-.290,.487,.145]); print('fist',f.min(0).round(3),f.max(0).round(3)); r=.0115
xz=(-.105,-.085); sy=rb.intersects_location([[xz[0],3,xz[1]]],[[0,-1,0]],multiple_hits=False)[0][0][1]; S=np.array([xz[0],sy+r+.004,xz[1]]); d=nrm(S-HC); print('shoulder',S.round(3),'dir',d.round(3)); hv=np.concatenate([v for v,k in zip(Vs,Ks) if k[0]<3]+[V]); q=hv-HC; a=q@d; dist=np.linalg.norm(q-a[:,None]*d,axis=1); bad=(dist<r)&(a>.12); print('pole touches',bad.sum(),hv[bad].mean(0).round(3) if bad.any() else '')
L0,L1=-.33,1.02; upv=(0,1,0); a=np.linspace(L0,L1,8); tube(HC+a[:,None]*d,r,r,5,2,upv,14)
for e,sg in((L0,-1),(L1,1)):
    zs=np.array([0,.006,.012,.020,.030,.042,.054,.064,.070,.0725]); rr=np.array([1.25,1.6,1.6,1.0,1.55,1.95,1.95,1.5,.8,.05])*r; P=HC+(e+sg*zs)[:,None]*d; tube(P,rr,rr,5,2,upv,14)
# ---- flag: hangs from the pole, both sides printed
A=HC+(L1-.035)*d; B=HC+.455*d; h=A-B; fly=np.array([.34,-.50,-.06]); nn=nrm(np.cross(fly,h)); nn*=np.sign(nn[2]); n=34; a,b=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,n)); print('hoist',np.linalg.norm(h).round(3),'fly',np.linalg.norm(fly).round(3))  # a along the fly, b along the pole
sag=-.045*np.sin(np.pi*b)*(1-a)**2; P=B+b[...,None]*h+a[...,None]*fly+sag[...,None]*np.array([0,1,0])+(-.05*a*b)[...,None]*nrm(h); rip=.020*np.sin(7.2*b+1.9*a+.6)*(.35+.65*a)+.010*np.sin(13*b-3*a)*(.4+.6*a)+.030*a*a*np.sin(2.6*b+.4); P=P+rip[...,None]*nn
N=nrm(np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0))); N*=np.sign((N*nn).sum(-1).mean()); uv=np.stack([a,1-b],-1).reshape(-1,2); F=quads(n,n); put((P+N*.0016).reshape(-1,3),F,N.reshape(-1,3),7,uv,2); put((P-N*.0016).reshape(-1,3),F,-N.reshape(-1,3),8,np.c_[1-uv[:,0],uv[:,1]],2)
for q in(A,B): b_=trimesh.creation.torus(.016,.0032,major_sections=16,minor_sections=6); M=trimesh.geometry.align_vectors([0,0,1],d); b_.apply_transform(M); put(np.asarray(b_.vertices)+q-[0,.006,0],b_.faces,b_.vertex_normals,5,None,2)
o=[np.concatenate(z) for z in(Vs,Fs,Ns,Ks,Us,Gs)]; back=np.asarray(m.vertices); np.savez('chains.npz',V=o[0],F=o[1],N=o[2],kind=o[3],uv=o[4],grp=o[5]); print('pieces',len(o[0]),len(o[1]))
