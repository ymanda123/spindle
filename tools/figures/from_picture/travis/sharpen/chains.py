"""Real chains, modelled in Blender: an iced Cuban chain and a thin tennis chain, laid on the skin. Run with the Python that has bpy.
In: skin.npz (V,F in head space), ring.npz. Out: chains.npz (V,F,N,uv,kind)."""
import bpy,bmesh,numpy as np,math; from mathutils import Vector,Matrix; from mathutils.bvhtree import BVHTree
S=np.load('skin.npz'); R=np.load('ring.npz'); O,n,ex,ey=[R[k] for k in('O','n','ex','ey')]; ps,rc,hc,r1,h1=[R[k] for k in('ps','rc','hc','r1','h1')]
bvh=BVHTree.FromPolygons([tuple(v) for v in S['V']],[tuple(map(int,f)) for f in S['F']])
def smooth(v,k):
    w=np.hanning(2*k+3)[1:-1]; w/=w.sum(); return np.stack([np.convolve(np.r_[v[-k:,c],v[:,c],v[:k,c]],w,'valid') for c in range(3)],1)
def lay(P,h,it=26,pull=.10,k=16):
    """rest a closed line on the skin at height h, keeping it smooth"""
    for i in range(it):
        Q=P.copy()
        for a,p in enumerate(P):
            q,nn,_,d=bvh.find_nearest(Vector(p)); q,nn=np.array(q),np.array(nn); s_=1 if (p-q)@nn>0 else -1; g=(p-q)@nn; Q[a]=p+nn*(h-g)*(1. if g<h else pull)
        P=smooth(Q,k if i<it-3 else 4)
    N=np.array([np.array(bvh.find_nearest(Vector(p))[1]) for p in P]); return P,smooth(N,16)
def even(P,m):
    c=np.r_[P,P[:1]]; t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; g=np.linspace(0,t[-1],m,endpoint=False); return np.stack([np.interp(g,t,c[:,k]) for k in range(3)],1),t[-1]
ring=lambda r,h:O+np.outer(np.sin(ps)*r,ex)+np.outer(np.cos(ps)*r,ey)+np.outer(h,n)
def frames(P,N): T=np.roll(P,-1,0)-np.roll(P,1,0); T/=np.linalg.norm(T,axis=1,keepdims=True); N=N-T*(N*T).sum(1,keepdims=True); N/=np.linalg.norm(N,axis=1,keepdims=True); return T,np.cross(N,T),N
def link(L,W,TH,turn):
    """one Cuban link: a flattened oval ring with bevelled edges, twisted so it lies over the next"""
    me=bpy.data.meshes.new('l'); bm=bmesh.new(); a,b=20,8; g=[]
    for i in range(a):
        u=2*math.pi*i/a; c,s=math.cos(u),math.sin(u); row=[]; x=math.copysign(abs(c)**.8,c); y=math.copysign(abs(s)**.8,s)
        for j in range(b):
            v=2*math.pi*j/b+math.pi/8; rr=TH*.95; X=x*(L/2-rr)+rr*math.cos(v)*c; Y=y*(W/2-rr)+rr*math.cos(v)*s; Z=TH*.62*math.sin(v)+TH*.75*turn*(x*.5*y+ .55*x)
            row.append(bm.verts.new((X,Y,Z)))
        g.append(row)
    for i in range(a):
        for j in range(b): bm.faces.new((g[i][j],g[(i+1)%a][j],g[(i+1)%a][(j+1)%b],g[i][(j+1)%b]))
    bm.normal_update(); bm.to_mesh(me); bm.free(); return me
def stone(r):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2*r); bmesh.ops.bevel(bm,geom=bm.edges[:],offset=r*.45,segments=1,affect='EDGES'); me=bpy.data.meshes.new('s'); bm.to_mesh(me); bm.free(); return me
bpy.ops.wm.read_factory_settings(use_empty=True); Vs,Fs,Us,Ks,Ns=[],[],[],[],[]; n0=0
def place(me,P,T,B,N,kind,shear=0):
    global n0
    me.calc_loop_triangles(); v=np.array([x.co[:] for x in me.vertices]); f=np.array([t.vertices[:] for t in me.loop_triangles]); nr=np.array([x.normal[:] for x in me.vertices]); sz=np.abs(v[:,:2]).max(0)
    for i in range(len(P)):
        x=v[:,:1]+shear*v[:,1:2]; w=P[i]+x*T[i]+v[:,1:2]*B[i]+v[:,2:]*N[i]; Vs.append(w); Ns.append(nr[:,:1]*T[i]+nr[:,1:2]*B[i]+nr[:,2:]*N[i]); Fs.append(f+n0); Us.append(np.c_[.5+.46*v[:,0]/sz[0],.5+.46*v[:,1]/sz[1]]); Ks.append(np.full(len(v),kind)); n0+=len(v)
# Cuban: rests where the shape and the pictures have it, a little lower in front
drop=np.clip(np.cos(ps),0,1)**2; P0=ring(rc+.02+.03*drop,hc-.02-.10*drop); W,L,TH=.128,.112,.021
P,N=lay(P0,.036); m=int(round(even(P,10)[1]/(L*.52))); P1,_=even(P,m); N1=np.array([np.array(bvh.find_nearest(Vector(p))[1]) for p in P1]); N1=smooth(N1,8); T,B,N_=frames(P1,N1); place(link(L,W,TH,1.),P1,T,B,N_,0,shear=.38); print('cuban links',m)
# tennis chain: higher on the neck, a row of stones
P0=ring(r1*.5+rc*.5,h1*.5+hc*.5-.03*drop); rs=.0135; P,N=lay(P0,.018); m=int(round(even(P,10)[1]/(rs*2.1))); P1,_=even(P,m); N1=smooth(np.array([np.array(bvh.find_nearest(Vector(p))[1]) for p in P1]),5); T,B,N_=frames(P1,N1); place(stone(rs),P1,T,B,N_,1); print('stones',m)
np.savez('chains.npz',V=np.concatenate(Vs),F=np.concatenate(Fs),N=np.concatenate(Ns),uv=np.concatenate(Us),kind=np.concatenate(Ks)); print('triangles',sum(map(len,Fs)))
