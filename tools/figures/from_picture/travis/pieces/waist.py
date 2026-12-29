"""Belt with silver plates and buckle, wallet chain, bracelets and cross patches, modelled in Blender on the body and the leather.
In: mid.npz, pants.npz. Out: bits_body.npz. kinds: 6 belt leather, 7 silver, 1 stone, 8 cross patch"""
import bpy,bmesh,numpy as np,math; from mathutils import Vector; from mathutils.bvhtree import BVHTree
T=lambda f:BVHTree.FromPolygons([tuple(v) for v in f['V']],[tuple(map(int,q)) for q in f['F']]); M=np.load('mid.npz'); body=T(M); PN=np.load('pants.npz'); pants=T(PN); bpy.ops.wm.read_factory_settings(use_empty=True); out=[]
def ray(b,o,d,far=2): h=b.ray_cast(Vector(o),Vector(d),far); return None if h[0] is None else np.array(h[0])
def mesh(bm): bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new('m'); bm.to_mesh(me); bm.free(); return me
def add(me,kind,f,uv=None):
    me.calc_loop_triangles(); v=np.array([x.co[:] for x in me.vertices]); t=np.array([x.vertices[:] for x in me.loop_triangles]); w=f(v); a,b,c=w[t[:,0]],w[t[:,1]],w[t[:,2]]; n=np.zeros_like(w); fn=np.cross(b-a,c-a)
    for k in range(3): np.add.at(n,t[:,k],fn)
    out.append((w,t,n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12),np.full((len(v),2),.5) if uv is None else uv(v),np.full(len(v),kind)))
def plate(outs,ext,bev,seg=2):
    cu=bpy.data.curves.new('c','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=ext; cu.bevel_depth=bev; cu.bevel_resolution=seg; cu.offset=-bev
    for P in outs:
        sp=cu.splines.new('POLY'); sp.points.add(len(P)-1); sp.use_cyclic_u=True
        for s_,p in zip(sp.points,P): s_.co=(p[0],p[1],0,1)
    ob=bpy.data.objects.new('c',cu); bpy.context.scene.collection.objects.link(ob); return bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
def fine(me,L):
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6)
    for _ in range(4):
        e=[q for q in bm.edges if q.calc_length()>L]
        if not e: break
        bmesh.ops.subdivide_edges(bm,edges=e,cuts=1); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    return mesh(bm)
sm=lambda v,k:np.stack([np.convolve(np.r_[v[-k:,c],v[:,c],v[:k,c]],np.hanning(2*k+3)[1:-1]/np.hanning(2*k+3).sum(),'valid') for c in range(v.shape[1])],1)
# belt line: around the waist, a little lower in front
A=360; an=np.arange(A)*2*math.pi/A; zc=-.20; yb=.088-.013*np.cos(an); R_=[]
for a,y in zip(an,yb):
    o=(0,y,zc); r=[]
    for dy in(-.018,0,.018):
        for b in(body,pants):
            d=(math.sin(a),0,math.cos(a)); h=ray(b,(0,y+dy,zc),d,.6)
            if h is not None: r.append(np.linalg.norm(h-np.array([0,y+dy,zc])))
    R_.append(max(r) if r else np.nan)
R_=np.array(R_); print('waist',R_[::20].round(3)); ex=np.abs((an+math.pi)%(2*math.pi)-math.pi); side=(ex>.95)&(ex<1.9)   # the arms rest here
lim=np.interp(ex,[0,.9,1.2,1.57,2.0,math.pi],[.165,.235,.245,.245,.25,.25]); R_=np.where(np.isnan(R_)|(R_>lim+.012),lim,R_); R_=sm(R_[:,None],9)[:,0]+.004
P=np.c_[np.sin(an)*R_,yb,zc+np.cos(an)*R_]; seg=np.linalg.norm(np.roll(P,-1,0)-P,axis=1); L=seg.sum(); arc=np.r_[0,np.cumsum(seg)]; print('belt length',round(L,3))
def on(v):
    s=(v[:,0]%L); q=np.r_[P,P[:1]]; p=np.stack([np.interp(s,arc,q[:,k]) for k in range(3)],1); p2=np.stack([np.interp((s+.004)%L,arc,q[:,k]) for k in range(3)],1); p1=np.stack([np.interp((s-.004)%L,arc,q[:,k]) for k in range(3)],1); t=p2-p1; t/=np.linalg.norm(t,axis=1,keepdims=True); n=np.cross(np.array([0,1.,0]),-t); n/=np.linalg.norm(n,axis=1,keepdims=True); n=np.where(((p-[0,0,zc])*n).sum(1,keepdims=True)<0,-n,n); u=np.array([0,1.,0]); return p+n*v[:,2:]+u*v[:,1:2]
H=.0235; bm=bmesh.new(); K=240; prof=[(-H,0),(-H,.005),(-H+.003,.008),(H-.003,.008),(H,.005),(H,0)]; g=[[bm.verts.new((L*i/K,y,z)) for y,z in prof] for i in range(K)]
for i in range(K):
    for j in range(len(prof)-1): bm.faces.new((g[i][j],g[(i+1)%K][j],g[(i+1)%K][j+1],g[i][j+1]))
me=bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); add(me,6,on); w=out[-1]; c=w[0]-[0,0,zc]; c[:,1]=0
if (w[2]*c).sum()<0: out[-1]=(w[0],w[1][:,::-1],-w[2],w[3],w[4])
# silver plates: a frame with a flared cross or a flower inside, one after the other
def cross(r,a=.20,fl=.44,n=3):
    q=[]
    for k in range(4):
        c,s=math.cos(k*math.pi/2),math.sin(k*math.pi/2); arm=[(a,-a)]+[(a+(1-a)*t,-(a*.62+(fl-a*.62)*t**2.2)) for t in np.linspace(.12,.9,n)]+[(1.0,-fl*.55),(1.10,0),(1.0,fl*.55)]+[(a+(1-a)*t,(a*.62+(fl-a*.62)*t**2.2)) for t in np.linspace(.9,.12,n)]
        q+=[(r*(x*c-y*s),r*(x*s+y*c)) for x,y in arm]
    return np.array(q)
circ=lambda r,n=20,x=0,y=0,sx=1:np.array([(x+sx*r*math.cos(2*math.pi*i/n),y+r*math.sin(2*math.pi*i/n)) for i in range(n)])
def rrect(w,h,r,n=3): return np.array([(cx*(w-r)+r*math.cos(t),cy*(h-r)+r*math.sin(t)) for cx,cy,t0 in((1,1,0),(-1,1,.5),(-1,-1,1),(1,-1,1.5)) for t in np.linspace(t0*math.pi,(t0+.5)*math.pi,n)])
flower=lambda r,n=6:np.array([(r*(.72+.30*abs(math.cos(n*t/2)))*math.cos(t),r*(.72+.30*abs(math.cos(n*t/2)))*math.sin(t)) for t in np.linspace(0,2*math.pi,24,endpoint=False)])
W=.0200; m=int(L/(2*W+.0045)); st=L/m; W=st/2-.0022; h=.0185
for i in range(m):
    s=(i+.5)*st; 
    if min(s,L-s)<.055: continue
    sh=lambda v,s=s,z=.0085:on(v+[s,0,z]); add(plate([rrect(W,h,.007),rrect(W-.0042,h-.0042,.005)],.0014,.0012,0),7,sh)
    add(plate([cross(.0135)],.0012,.0014,1) if i%2 else plate([flower(.0128),circ(.0042,10)],.0014,.0012,0),7,sh)
LF=.006
# buckle: a wide shield with a cross on scrolls
c0=on(np.zeros((1,3)))[0]; cx_=on(np.array([[.02,0,0]]))[0]-on(np.array([[-.02,0,0]]))[0]; cx_/=np.linalg.norm(cx_); cn=np.array([-cx_[2],0,cx_[0]]); cn=cn if cn[2]>0 else -cn; mz=max((on(np.array([[x,0,0.]]))[0]-c0)@cn for x in np.linspace(-.05,.05,9)); rigid=lambda v:c0+v[:,:1]*cx_+v[:,1:2]*np.array([0,1.,0])+(v[:,2:]+mz)*cn
sh=lambda z:(lambda v:rigid(v+[0,.0,z])); ov=lambda a,b,n=40:np.array([(a*math.copysign(abs(math.cos(t))**.8,math.cos(t)),b*math.copysign(abs(math.sin(t))**.8,math.sin(t))) for t in np.linspace(0,2*math.pi,n,endpoint=False)])
add(plate([ov(.052,.036),ov(.044,.0285)],.003,.003,2),7,sh(.012+LF)); add(plate([ov(.046,.030)],.001,.0005,1),6,sh(.0095+LF)); add(plate([cross(.0265,.26,.50)],.0026,.0014,1),7,sh(.0135+LF)); add(plate([circ(.0065,14)],.003,.002,2),7,sh(.0165+LF))
for x in(-1,1):
    add(plate([flower(.0125),circ(.004,10)],.0018,.002,1),7,(lambda v,x=x:rigid(v+[x*.0315,0,.013+LF])))
    for y in(-1,1): add(plate([circ(.0085,16),circ(.0045,12)],.0015,.0016,1),7,(lambda v,x=x,y=y:rigid(v+[x*.0185,y*.0185,.013+LF])))
# chain links and stones, as on the neck
def link(L_,W_,TH,turn=1.,a=12,b=6):
    bm=bmesh.new(); g=[]
    for i in range(a):
        u=2*math.pi*i/a; c,s=math.cos(u),math.sin(u); x=math.copysign(abs(c)**.8,c); y=math.copysign(abs(s)**.8,s); row=[]
        for j in range(b): v=2*math.pi*j/b+math.pi/8; rr=TH*.95; row.append(bm.verts.new((x*(L_/2-rr)+rr*math.cos(v)*c,y*(W_/2-rr)+rr*math.cos(v)*s,TH*.62*math.sin(v)+TH*.75*turn*(x*.5*y+.55*x))))
        g.append(row)
    for i in range(a):
        for j in range(b): bm.faces.new((g[i][j],g[(i+1)%a][j],g[(i+1)%a][(j+1)%b],g[i][(j+1)%b]))
    return mesh(bm)
def stone(r): bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2*r); bmesh.ops.bevel(bm,geom=bm.edges[:],offset=r*.45,segments=1,affect='EDGES'); return mesh(bm)
def even(P,m,closed): c=np.r_[P,P[:1]] if closed else P; t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; g=np.linspace(0,t[-1],m,endpoint=not closed); return np.stack([np.interp(g,t,c[:,k]) for k in range(3)],1),t[-1]
def string(me,P,N,kind,closed,shear=0):
    T=np.roll(P,-1,0)-np.roll(P,1,0)
    if not closed: T[0]=P[1]-P[0]; T[-1]=P[-1]-P[-2]
    T/=np.linalg.norm(T,axis=1,keepdims=True); N=N-T*(N*T).sum(1,keepdims=True); N/=np.linalg.norm(N,axis=1,keepdims=True); B=np.cross(N,T); sz=np.array([v.co[:2] for v in me.vertices]); sz=np.abs(sz).max(0)
    for p,t,b,n in zip(P,T,B,N): add(me,kind,lambda v:p+(v[:,:1]+shear*v[:,1:2])*t+v[:,1:2]*b+v[:,2:]*n,lambda v:.5+.46*v[:,:2]/sz)
# wallet chain on the right hip, points read off the side and back pictures
Q=[ray(pants,(-2,y,z),(1,0,0),3) for z,y in((-.085,.075),(-.075,.040),(-.052,-.02),(-.050,-.06),(-.078,-.108),(-.135,-.152),(-.20,-.178),(-.26,-.182),(-.315,-.160))]+[ray(pants,(x,y,-2),(0,0,1),3) for x,y in((-.268,-.115),(-.245,-.07),(-.212,-.005),(-.180,.055),(-.172,.080))]
Q=np.array([q for q in Q if q is not None]); print('hip chain',Q.round(2).tolist()); C,_=even(Q,120,False)
for i in range(30):
    for a in range(len(C)):
        q,n,_,d=pants.find_nearest(Vector(C[a])); q,n=np.array(q),np.array(n); n=n if (q-[-.05,q[1],-.2])@n>0 else -n; g_=(C[a]-q)@n; C[a]+=n*((.009-g_) if g_<.009 else .15*(.009-g_))
    if i<27: C[1:-1]=(C[:-2]+2*C[1:-1]+C[2:])/4
Wl,Ll=.0235,.0225; m=int(even(C,10,False)[1]/(Ll*.56)); C1,_=even(C,m,False); Nn=[]
for p in C1: q,n,_,_=pants.find_nearest(Vector(p)); n=np.array(n); Nn.append(n if (np.array(q)-[-.05,q[1],-.2])@n>0 else -n)
Nn=np.array(Nn); [Nn.__setitem__(slice(1,-1),(Nn[:-2]+2*Nn[1:-1]+Nn[2:])/4) for _ in range(8)]; string(link(Ll,Wl,.0044),C1,Nn,0,False,.38); print('hip links',m)
# bracelets: an even ring square to each forearm
def ringat(c,ax,off):
    ax=np.array(ax,float); ax/=np.linalg.norm(ax); e1=np.cross(ax,[0,1,0]); e1/=np.linalg.norm(e1); e2=np.cross(ax,e1); r=[]
    for i in range(72):
        d=math.cos(2*math.pi*i/72)*e1+math.sin(2*math.pi*i/72)*e2; h=ray(body,c,d,.12); r.append(np.nan if h is None else np.linalg.norm(h-c))
    r=np.array(r); r=np.where(np.isnan(r),np.nanmedian(r),r); r=np.minimum(r,1.35*np.median(r)); r=sm(r[:,None],7)[:,0]+off; return np.array([c+rr*(math.cos(2*math.pi*i/72)*e1+math.sin(2*math.pi*i/72)*e2) for i,rr in enumerate(r)]),r
import json; J=json.load(open('wrists.json'))
for s,kind in(('-1','two'),('1','cuban')):
    c,ax=[np.array(q) for q in J[s]]; ax/=np.linalg.norm(ax)
    for sh_ in((-.008,.008) if kind=='two' else (0,)):
        P_,r=ringat(c+ax*sh_,ax,.0045); print('wrist',s,r.min().round(3),r.max().round(3))
        if kind=='two': rs=.0044; m=int(even(P_,10,True)[1]/(rs*2.1)); p,_=even(P_,m,True); string(stone(rs),p,p-c-((p-c)@ax)[:,None]*ax,1,True)
        else: lk=link(.020,.022,.0040); m=int(round(even(P_,10,True)[1]/(.020*.54))); p,_=even(P_,m,True); string(lk,p,p-c-((p-c)@ax)[:,None]*ax,0,True,.38)
# cross patches on the leather
def patch(o,d,r,rot=0,ty=1.35):
    h=ray(pants,o,d,3)
    if h is None: print('no spot',o); return
    d=np.array(d,float); av=[]
    for a in np.linspace(-1,1,5):
        for b_ in np.linspace(-1,1,5):
            q,n,_,_=pants.find_nearest(Vector(h+r*np.array([a*(1-abs(d[0])),b_,a*(1-abs(d[2]))]))); n=np.array(n); av.append(n if n@d<0 else -n)
    d=-np.mean(av,0); d/=np.linalg.norm(d); u=np.array([0,1.,0]); u=u-d*(u@d); u/=np.linalg.norm(u); e=np.cross(u,-d); c_,s_=math.cos(rot),math.sin(rot); e,u=c_*e+s_*u,-s_*e+c_*u
    def f(v,h=h):
        w=[]
        for q in v:
            p=h+q[0]*e+q[1]*u; k=ray(pants,p-np.array(d)*.05,d,.12); 
            if k is None: k=p
            nn=np.array(pants.find_nearest(Vector(k))[1]); nn=nn if nn@d<0 else -nn; w.append(k+nn*(q[2]+.0042))
        return np.array(w)
    a=cross(r); a[:,1]=np.where(a[:,1]<0,a[:,1]*ty,a[:,1]); add(fine(plate([a],.0010,.0012,0),.022),8,f); k=circ(r*.26,12); add(fine(plate([k],.0010,.0012,0),.03),8,lambda v:f(v+[0,0,.002]))
for o,d,r,rot in[((-.32,-.25,2),(0,0,-1),.050,.12),((.325,-.27,2),(0,0,-1),.050,-.12),((.29,-.115,2),(0,0,-1),.030,-.1),((-.36,-.55,2),(0,0,-1),.040,.05),((.37,-.55,2),(0,0,-1),.040,-.05),((.235,-.105,-2),(0,0,1),.042,.1),((-.195,-.115,-2),(0,0,1),.036,-.1),((2,-.24,-.19),(-1,0,0),.044,0),((-2,-.31,-.19),(1,0,0),.044,0),((2,-.60,-.20),(-1,0,0),.036,0),((-2,-.60,-.20),(1,0,0),.036,0)]: patch(o,d,r,rot)
n0=0; o=[[],[],[],[],[]]
for w,t,n,u,k in out:
    for q,x in zip(o,(w,t+n0,n,u,k)): q.append(x)
    n0+=len(w)
o=[np.concatenate(q) for q in o]; np.savez('bits_body.npz',V=o[0],F=o[1],N=o[2],uv=o[3].clip(0,1),kind=o[4]); print('triangles',len(o[1]),{int(k):int((o[4][o[1][:,0]]==k).sum()) for k in np.unique(o[4])})
