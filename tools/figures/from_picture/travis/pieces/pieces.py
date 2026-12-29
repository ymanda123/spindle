"""Real glasses, grills and ear studs, modelled in Blender in the head's own space.
In: skin2.npz (V,F of the head), Out: bits_head.npz (V,F,N,uv,kind). kinds: 2 frame metal, 3 lens, 4 pave, 5 cut stone"""
import bpy,bmesh,numpy as np,math; from mathutils import Vector; from mathutils.bvhtree import BVHTree
S=np.load('skin2.npz'); bvh=BVHTree.FromPolygons([tuple(v) for v in S['V']],[tuple(map(int,f)) for f in S['F']])
bpy.ops.wm.read_factory_settings(use_empty=True); out=[]
def hit(o,d,far=3): h=bvh.ray_cast(Vector(o),Vector(d),far); return None if h[0] is None else np.array(h[0])
def add(me,kind,f=None,uv=None):
    me.calc_loop_triangles(); v=np.array([x.co[:] for x in me.vertices]); t=np.array([x.vertices[:] for x in me.loop_triangles]); w=v if f is None else f(v); a,b,c=w[t[:,0]],w[t[:,1]],w[t[:,2]]; n=np.zeros_like(w); fn=np.cross(b-a,c-a)
    for k in range(3): np.add.at(n,t[:,k],fn)
    n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12; u=np.full((len(v),2),.5) if uv is None else uv(v); out.append((w,t,n,u,np.full(len(v),kind)))
def cat(P,m,closed=True):
    P=np.array(P,float); k=len(P); r=[]
    for i in range(k):
        p0,p1,p2,p3=[P[(i+j)%k] for j in(-1,0,1,2)]
        for t in np.linspace(0,1,m,endpoint=False): r.append(.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    return np.array(r)
# --- glasses: traced on the head's own front, one side mirrored on the other
xc=-.010; tl=math.atan2(.008,.65)
hole=[(.042,.224),(.10,.262),(.17,.285),(.245,.293),(.308,.284),(.330,.240),(.318,.185),(.272,.146),(.19,.136),(.112,.144),(.066,.176)]
rim=[(.0,.254),(.055,.262),(.11,.284),(.18,.303),(.255,.312),(.325,.304),(.362,.285),(.372,.250),(.357,.205),(.330,.160),(.280,.130),(.19,.122),(.105,.130),(.058,.160),(.032,.196),(.0,.204)]
R=cat(rim,1); half=np.array(rim); L=np.r_[half,half[1:-1][::-1]*[-1,1]]; Rm=cat(L,6); Hm=cat(hole,8)
# depth: a wrap that clears the face everywhere
gx=np.linspace(-.40,.40,81); zs=[]
for x in gx:
    b=[hit((x+xc,y,2),(0,0,-1)) for y in np.linspace(.15,.285,10)]; b=[q[2] for q in b if q is not None]; zs.append(max(b) if b else np.nan)
zs=np.array(zs); a=np.abs(gx); q=np.nanmax(np.where(a<.33,zs+.0,np.nan)); print('front depth',np.round(zs[::8],3))
A=np.c_[np.ones_like(a),a**2,a**4]; ok=np.isfinite(zs)&(a>.10)&(a<.36); cf=np.linalg.lstsq(A[ok],zs[ok],rcond=None)[0]; ft=A@cf; lift=np.nanmax(np.where((a<.36),zs-ft,np.nan)); print('fit',cf.round(3),'lift',round(lift,3)); base=lambda x:cf[0]+cf[1]*x**2+cf[2]*x**4+min(lift,.035)+.012-.042
np.savez('wrap.npz',c=cf,k=min(lift,.035)+.012-.042,xc=xc)
def bend(v): x,y,d=v[:,0],v[:,1],v[:,2]; s=np.abs(x); t=2*cf[1]*x+4*cf[2]*x**3; n=np.sqrt(1+t*t); return np.c_[x-t/n*d+xc,y+tl*x-.0,base(x)+d/n-.10*(y-.22)*0]
def plate(outs,ext,bev,seg,res=1):
    cu=bpy.data.curves.new('c','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=ext; cu.bevel_depth=bev; cu.bevel_resolution=seg; cu.offset=-bev
    for P in outs:
        sp=cu.splines.new('POLY'); sp.points.add(len(P)-1); sp.use_cyclic_u=True
        for s_,p in zip(sp.points,P): s_.co=(p[0],p[1],0,1)
    ob=bpy.data.objects.new('c',cu); bpy.context.scene.collection.objects.link(ob); me=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); return me
def fine(me,L):
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5)
    for _ in range(4):
        e=[q for q in bm.edges if q.calc_length()>L]
        if not e: break
        bmesh.ops.subdivide_edges(bm,edges=e,cuts=1); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); m=bpy.data.meshes.new('f'); bm.to_mesh(m); bm.free(); return m
add(fine(plate([Rm,Hm,Hm*[-1,1]],.006,.011,3),.04),2,bend)
for s in(1,-1):
    c=Hm.mean(0); bm=bmesh.new(); rg=np.linspace(0,1.05,8)[1:]; ct=bm.verts.new((c[0]*s,c[1],0)); rows=[[bm.verts.new((s*(c[0]+(p[0]-c[0])*q),c[1]+(p[1]-c[1])*q,0)) for p in Hm[::2]] for q in rg]; m=len(rows[0])
    for j in range(m):
        bm.faces.new((ct,rows[0][j],rows[0][(j+1)%m]))
        for i in range(len(rows)-1): bm.faces.new((rows[i][j],rows[i+1][j],rows[i+1][(j+1)%m],rows[i][(j+1)%m]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.normal_update()
    if sum(f.normal.z for f in bm.faces)<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
    me=bpy.data.meshes.new('l'); bm.to_mesh(me); bm.free()
    def dome(v,c=c*[s,1]): r=np.clip(1-((v[:,0]-c[0])/.17)**2-((v[:,1]-c[1])/.10)**2,0,1); w=v.copy(); w[:,2]+=.004+.012*r; return bend(w)
    add(me,3,dome,lambda v,c=c*[s,1]:np.c_[.5+(v[:,0]-c[0])*2,.5+(v[:,1]-c[1])*3])
# arms: from the hinge along the side of the head to over the ear
Z=np.array([.70,.65,.60,.55,.50,.45,.40,.35,.30,.25,.20,.15,.11,.08]); Y=np.array([.255,.256,.258,.261,.264,.267,.270,.273,.276,.279,.280,.277,.268,.250]); Hh=np.array([.052,.050,.044,.038,.033,.029,.026,.024,.023,.022,.021,.020,.018,.012])
for s in(1,-1):
    xs=[]
    for z,y in zip(Z,Y):
        b=[hit((s*2,y+o,z),(-s,0,0)) for o in(-.02,0,.02)]; b=[abs(q[0]-0) for q in b if q is not None]; xs.append(max(b) if b else np.nan)
    xs=np.array(xs); xs=np.where(xs>.50,np.nan,xs); i=np.arange(len(xs)); g=np.isfinite(xs); xs=np.interp(i,i[g],xs[g]); print('side',s,xs.round(3)); xs=np.convolve(np.pad(xs,1,'edge'),np.ones(3)/3,'valid')+.012; xh=.362; e=bend(np.array([[s*xh,.255,0]]))[0]; C=np.c_[s*xs,Y,Z]; keep=Z<e[2]-.045; C=np.r_[[[e[0]-s*.012,e[1],e[2]-.004]],[[e[0]+s*.004,.256,e[2]-.022]],C[keep]]; hh=np.r_[[.054,.053],Hh[keep]]
    t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; T=np.linspace(0,t[-1],44); C=np.stack([np.interp(T,t,C[:,k]) for k in range(3)],1); hh=np.interp(T,t,hh)
    for _ in range(4): C[1:-1]=(C[:-2]+2*C[1:-1]+C[2:])/4
    tg=np.gradient(C,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True); up=np.array([0,1.,0])-tg*tg[:,1:2]; up/=np.linalg.norm(up,axis=1,keepdims=True); sd=np.cross(up,tg); bm=bmesh.new(); m=16; rows=[]
    for i in range(len(C)):
        k=1 if i<len(C)-1 else .3; r=[]
        for j in range(m): an=2*math.pi*j/m; ca,sa=math.cos(an),math.sin(an); r.append(bm.verts.new(C[i]+k*(up[i]*hh[i]*math.copysign(abs(sa)**.6,sa)+sd[i]*.0115*math.copysign(abs(ca)**.7,ca))))
        rows.append(r)
    for i in range(len(rows)-1):
        for j in range(m): bm.faces.new((rows[i][j],rows[i][(j+1)%m],rows[i+1][(j+1)%m],rows[i+1][j]))
    bm.faces.new(rows[0]); bm.faces.new(rows[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free(); add(me,2)
# --- grills: one capped tooth at a time along each jaw
def tooth(w,h,d,up):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.subdivide_edges(bm,edges=bm.edges,cuts=3,use_grid_fill=True)
    for q in bm.verts:
        x,y,z=q.co*2; r=1/max(1e-6,(abs(x)**4+abs(y)**4+abs(z)**4)**.25)*max(abs(x),abs(y),abs(z)); x,y,z=x*r,y*r,z*r; y0=y*(1 if up else -1); q.co=(x*w*.5*(1-.16*max(0,y0)),y*h*.5-(0.10*h*x*x*(-1 if up else 1)*(y0<0)),z*d*.5*(1-.15*abs(y)))
    me=bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free(); return me
J=dict(up=dict(xs=[-.128,-.112,-.092,-.068,-.036,.001,.034,.063,.087,.106,.121],gum=[-.104,-.098,-.092,-.086,-.080,-.078,-.080,-.085,-.090,-.098,-.106],tip=[-.134,-.137,-.139,-.139,-.138,-.138,-.138,-.139,-.139,-.136,-.133]),
       lo=dict(xs=[-.138,-.121,-.103,-.081,-.054,-.026,.002,.030,.057,.080,.098,.113],gum=[-.290,-.306,-.320,-.332,-.336,-.336,-.336,-.336,-.334,-.328,-.312,-.294],tip=[-.250,-.266,-.283,-.296,-.299,-.299,-.299,-.299,-.297,-.290,-.270,-.254]))
for k,j in J.items():
    xs=np.array(j['xs']); g=np.array(j['gum']); t=np.array(j['tip']); mid=(g+t)/2; m=xs.mean(); zz=[]
    for x,y in zip(np.linspace(xs[0],xs[-1],40),np.interp(np.linspace(xs[0],xs[-1],40),xs,mid)): q=hit((x,y,2),(0,0,-1)); zz.append(np.nan if q is None else q[2])
    zz=np.array(zz); X=np.linspace(xs[0],xs[-1],40)-m; ok=np.isfinite(zz); A=np.c_[np.ones(40),X**2]
    for _ in range(4): cc=np.linalg.lstsq(A[ok],zz[ok],rcond=None)[0]; r=zz-A@cc; ok=np.isfinite(zz)&(np.abs(r)<max(.012,1.6*np.nanmedian(np.abs(r))))
    c0=cc; print(k,'arch',cc.round(3),'depths',zz[::5].round(3)); c1=min(cc[1],-3.0 if k=='up' else -1.2); 
    for i in range(len(xs)-1):
        x=(xs[i]+xs[i+1])/2; h=abs((g[i]+g[i+1])/2-(t[i]+t[i+1])/2); y=((g[i]+g[i+1])+(t[i]+t[i+1]))/4; X_=x-m; z=cc[0]+c1*X_**2+(.002 if k=='up' else .026); an=math.atan(2*c1*X_); w=(xs[i+1]-xs[i])/math.cos(an)*1.03; d=.030
        ro=np.array([[math.cos(an),0,math.sin(an)],[0,1,0],[-math.sin(an),0,math.cos(an)]]); me=tooth(w,h*1.06,d,k=='up'); add(me,4,lambda v,ro=ro,c=(x,y,z):v@ro+np.array(c),lambda v,i=i:np.c_[.06+(i*.083)%.86+(v[:,0]+.02)*1.6,.5+(v[:,1])*8])
# --- ear studs: a big round stone in four claws with a halo of small ones
def ball(r): bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=r); me=bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); return me
for s,z,y in((1,.165,-.037),(-1,.168,-.040)):
    q=hit((s*2,y,z),(-s,0,0)); n=np.array([s*.94,-.05,.34]); n/=np.linalg.norm(n); e1=np.cross([0,1,0],n); e1/=np.linalg.norm(e1); e2=np.cross(n,e1); q=q+n*.004; print('stud',s,q.round(3)); f=lambda v,q=q,e1=e1,e2=e2,n=n:q+v[:,:1]*e1+v[:,1:2]*e2+v[:,2:]*n
    bm=bmesh.new(); rr=.021; K=12; ring=lambda r,h,o=0:[bm.verts.new((r*math.cos(2*math.pi*(i+o)/K),r*math.sin(2*math.pi*(i+o)/K),h)) for i in range(K)]; a,b_,c_=ring(rr*.95,.004),ring(rr,.010),ring(rr*.60,.019,.5)
    for i in range(K): bm.faces.new((a[i],a[(i+1)%K],b_[(i+1)%K],b_[i])); bm.faces.new((b_[i],b_[(i+1)%K],c_[i])); bm.faces.new((c_[i],b_[(i+1)%K],c_[(i+1)%K]))
    bm.faces.new(c_); bmesh.ops.split_edges(bm,edges=bm.edges); me=bpy.data.meshes.new('g'); bm.to_mesh(me); bm.free(); add(me,5,f,lambda v:.5+v[:,:2]/.05)
    for i in range(14): an=2*math.pi*i/14; add(ball(.0062),5,lambda v,an=an:f(v+[.0265*math.cos(an),.0265*math.sin(an),.006]),lambda v:.5+v[:,:2]/.014)
n0=0; Vs,Fs,Ns,Us,Ks=[],[],[],[],[]
for w,t,n,u,k in out: Vs.append(w); Fs.append(t+n0); Ns.append(n); Us.append(u); Ks.append(k); n0+=len(w)
np.savez('bits_head.npz',V=np.concatenate(Vs),F=np.concatenate(Fs),N=np.concatenate(Ns),uv=np.concatenate(Us).clip(0,1),kind=np.concatenate(Ks)); print('triangles',sum(map(len,Fs)))
