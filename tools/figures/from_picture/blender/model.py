"""Blender: rebuilds the Kanye figure's head, vest, belt and boots by hand-placed parts, next to the picture. model.py -> $WORK/scene.blend"""
import os; W=os.path.join(os.path.abspath(os.environ.get('WORK','work')),'')
import bpy,bmesh,numpy as np,math
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
D=np.load(W+'base.npz'); P=D['P'].copy(); F=D['F']; UV=D['uv']
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
B=lambda p:np.stack([p[...,0],-p[...,2],p[...,1]],-1)      # figure (y up) -> Blender (z up)
def mesh(name,v,f,mat):
    m=bpy.data.meshes.new(name); m.from_pydata(B(np.asarray(v,float)).tolist(),[],[list(map(int,q)) for q in f]); m.update(); o=bpy.data.objects.new(name,m); S.collection.objects.link(o); o['mat']=mat
    if mat not in bpy.data.materials: bpy.data.materials.new(mat)
    m.materials.append(bpy.data.materials[mat]); return o
def mod(o,kind,**k):
    m=o.modifiers.new(kind,kind); [setattr(m,a,b) for a,b in k.items()]; return m
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# ---- the smooth vest under all the relief: r(angle, height), fitted to the shape from the picture
cx,cz=-.033,-.008; bv=BVHTree.FromPolygons(P.tolist(),F.tolist())
def fit(y0,y1,deg,it=12,K=6):
    th=np.linspace(-math.pi,math.pi,181)[:-1]; ys=np.linspace(y0,y1,30); q=[]
    for y in ys:
        for t in th:
            h=bv.ray_cast(Vector((cx,y,cz)),Vector((math.sin(t),0,math.cos(t))))
            if h[0] is not None and h[3]<.19: q.append((t,y,h[3]))
    q=np.array(q); ym,yh=(y0+y1)/2,(y1-y0)/2
    def A(t,y): 
        t=np.asarray(t,float); y=(np.asarray(y,float)-ym)/yh; f=[np.ones_like(t)]+[g(k*t) for k in range(1,K+1) for g in(np.cos,np.sin)]; return np.stack([a*y**d for a in f for d in range(deg+1)],-1)
    a=A(q[:,0],q[:,1]); w=np.ones(len(q))
    for _ in range(it):
        c=np.linalg.lstsq(a*w[:,None],q[:,2]*w,rcond=None)[0]; e=q[:,2]-a@c; w=np.where(e>0,1/(1+(e/.008)**2),1/(1+(e/.012)**2))
    print('fit',y0,y1,'median miss %.4f'%np.median(np.abs(e))); return lambda t,y:A(t,np.clip(y,y0,y1))@c
R1=fit(.315,.545,3); R2=fit(.262,.306,1)
def surf(R,t,y,off): r=R(t,y)+off; return np.stack([cx+r*np.sin(t),y,cz+r*np.cos(t)],-1)
def ang(R,x,y,back):     # angle at which the surface has this x
    s=np.linspace(-1.75,1.75,400); t=s+(math.pi if back else 0); X=cx+R(t,np.full(400,y))*np.sin(t); o=np.argsort(X); return np.interp(x,X[o],t[o])
def patch(name,R,x0,x1,y0,y1,off,th,mat='nylon',back=False,rad=.004,tilt=0,byang=False,bow=None,n=None,bev=.0011):
    w,h=(x1-x0)/2,(y1-y0)/2; sx=w*(1 if not byang else .14); nx=n or max(3,int(sx/.004)); ny=max(3,int(h/.0045)); rx=rad*(w/sx) if byang else rad
    g=np.array([[(-w+2*w*i/nx,-h+2*h*j/ny) for i in range(nx+1)] for j in range(ny+1)]).reshape(-1,2)
    a=np.abs(g)-np.array([w-rx,h-rad]); k=(a>0).all(1); d=np.hypot(a[:,0]/rx,a[:,1]/rad); z=np.where(k&(d>1),1/np.maximum(d,1),1); g=np.sign(g)*np.where(k[:,None],np.array([w-rx,h-rad])+a*z[:,None],np.abs(g))
    X=g[:,0]+(x0+x1)/2; Y=g[:,1]+(y0+y1)/2; Yt=Y+math.tan(math.radians(tilt))*(g[:,0])
    T=X if byang else np.array([ang(R,x,y,back) for x,y in zip(X,Yt)]); o=np.full(len(T),off+th)
    if bow: o=o+bow[1]*np.abs(np.sin(math.pi*(X-x0)/bow[0]))**.6*np.clip(np.minimum(X-x0,x1-X)/.004,0,1)
    v=surf(R,T,Yt,o); f=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]
    ob=mesh(name,v,f,mat); mod(ob,'SOLIDIFY',thickness=th+.004,offset=-1); mod(ob,'BEVEL',width=bev,segments=2,limit_method='ANGLE',angle_limit=.9); return ob
def ring(name,R,y0,y1,off,th,mat='nylon',n=110):
    t=np.linspace(-math.pi,math.pi,n+1)[:-1]; pr=[(y0,-.004),(y0,off+th*.6),(y0+th*.35,off+th),(y0+(y1-y0)*.33,off+th),(y0+(y1-y0)*.67,off+th),(y1-th*.35,off+th),(y1,off+th*.6),(y1,-.004)]
    v=np.concatenate([surf(R,t,np.full(n,y),o) for y,o in pr]); f=[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(len(pr)-1) for i in range(n)]; return mesh(name,v,f,mat)
# ---- the body from the picture: lay the vest flat (the real parts go on top), shape the feet, cut the old head off
tt=np.arctan2(P[:,0]-cx,P[:,2]-cz); rr=np.hypot(P[:,0]-cx,P[:,2]-cz); hit=np.array([ (h[3] if h[0] is not None else 9) for h in (bv.ray_cast(Vector((cx,y,cz)),Vector((math.sin(t),0,math.cos(t)))) for t,y in zip(tt,P[:,1]))])
r1=R1(tt,P[:,1]); on=(np.abs(hit-rr)<.004)&(np.abs(rr-r1)<.016); w=on*ss(.306,.316,P[:,1])*ss(.558,.538,P[:,1])
side=np.abs(np.sin(tt)); w=w*np.where(P[:,1]>.45,ss(.93,.80,side),1); nr=rr*(1-w)+(r1-.001)*w; P[:,0]=cx+nr*np.sin(tt); P[:,2]=cz+nr*np.cos(tt)
r2=R2(tt,P[:,1]); w2=(np.abs(hit-rr)<.004)*(np.abs(rr-r2)<.014)*ss(.262,.268,P[:,1])*ss(.306,.300,P[:,1]); nr=nr*(1-w2)+(r2-.001)*w2; P[:,0]=cx+nr*np.sin(tt); P[:,2]=cz+nr*np.cos(tt)
flat=np.maximum(w,w2)
flat=np.maximum(flat,(P[:,0]<-.12)*ss(.075,.060,np.hypot(P[:,1]-.118,P[:,2]+.045)))      # a smudge in the old painting
boot=np.zeros(len(P)); soles=[]
for s in(1,-1):
    k=(P[:,0]*s>.01)&(P[:,2]<-.10)&(P[:,1]<.2); e=k&(P[:,2]<-.215); x0=(P[e,0].min()+P[e,0].max())/2; q=ss(-.125,-.20,P[:,2])*k; h=np.clip(P[:,1]/.16,0,1)
    fx=.80-.16*ss(.35,1,h)-.05*ss(.3,0,h); P[:,0]=P[:,0]+(x0+(P[:,0]-x0)*fx-P[:,0])*q; P[:,1]=P[:,1]*(1+.17*q); boot=np.maximum(boot,ss(-.150,-.153,P[:,2])*k); soles.append((x0,P[e]))
hx,hz=-.036,-.014; cut=(np.hypot((P[:,0]-hx),(P[:,2]-hz))<.13)&((P[:,1]>.655)|((P[:,1]>.628)&(np.hypot((P[:,0]-hx)/.068,(P[:,2]-hz)/.088)<1)))
keep=~cut[F].any(1); ids=np.unique(F[keep]); re=-np.ones(len(P),int); re[ids]=np.arange(len(ids)); f=re[F[keep]]
body=mesh('body',P[ids],f,'body'); L=body.data.uv_layers.new(name='old'); L.data.foreach_set('uv',np.c_[UV[ids][f.ravel()][:,0],1-UV[ids][f.ravel()][:,1]].ravel())
for nm,a in(('flat',np.maximum(flat,.85*boot)[ids]),('boot',boot[ids])): body.data.attributes.new(nm,'FLOAT','POINT').data.foreach_set('value',a.astype(np.float32))
bm=bmesh.new(); bm.from_mesh(body.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bm.to_mesh(body.data); bm.free()
g=body.vertex_groups.new(name='soft'); bw=np.zeros(len(body.data.vertices),np.float32); body.data.attributes['boot'].data.foreach_get('value',bw); [g.add([int(i)],float(bw[i]),'REPLACE') for i in np.nonzero(bw>.01)[0]]; mod(body,'SMOOTH',factor=.5,iterations=30,vertex_group='soft')
# ---- head: cloth over a face. Rough forms, one skin over them, then pulled smooth so the cloth bridges the hollows
H=[]
def ball(c,r,rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,radius=1); o=bpy.context.object; o.matrix_world=Matrix.Translation(B(np.array(c,float)).tolist())@Matrix.Rotation(rot[0],4,'X')@Matrix.Diagonal((r[0],r[2],r[1],1)); H.append(o)
ball((0,.030,-.012),(.080,.092,.094)); ball((0,-.024,.006),(.074,.084,.078)); ball((0,-.060,.026),(.056,.050,.052)); ball((0,-.084,.056),(.026,.018,.020)); ball((0,-.052,.062),(.032,.022,.018))
ball((0,-.006,.072),(.016,.036,.018),(-.26,)); ball((0,-.020,.075),(.022,.020,.019)); ball((0,.026,.062),(.054,.018,.018)); [ball((s*.034,-.020,.036),(.034,.030,.034)) for s in(1,-1)]
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in H]; bpy.context.view_layer.objects.active=H[0]; bpy.ops.object.join(); head=bpy.context.object; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
import json,os; pose=json.loads(os.environ.get('POSE','[3,15,-5]')); yaw,pit,rol=map(math.radians,pose)
M=Matrix.Translation((-.037,.018,.712))@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(-pit,4,'X')@Matrix.Rotation(rol,4,'Y'); head.data.transform(M)
bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=1,depth=1); nk=bpy.context.object; nk.data.transform(Matrix.Translation((-.036,.012,.606))@Matrix.Diagonal((.060,.070,.090,1))); head.select_set(True); bpy.context.view_layer.objects.active=head; bpy.ops.object.join()
head.name='head'; mod(head,'REMESH',mode='VOXEL',voxel_size=.0032,use_smooth_shade=True); mod(head,'SMOOTH',factor=.5,iterations=84); bpy.ops.object.modifier_apply(modifier='REMESH'); bpy.ops.object.modifier_apply(modifier='SMOOTH')
v=np.empty(len(head.data.vertices)*3); head.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); n=np.empty_like(v).ravel(); head.data.vertices.foreach_get('normal',n); n=n.reshape(-1,3); a=np.arctan2(v[:,0]+.036,-(v[:,1]-.014)); z=v[:,2]
nw=ss(.572,.586,z)*ss(.660,.624,z-.022*(a*a>2.2)); fold=np.sin((z+.010*np.cos(a)+.006*np.sin(2*a+1)+.0025*np.sin(5*a))*2*math.pi/.0175); fold=np.sign(fold)*np.abs(fold)**.7
v+=n*(nw*((.0021+.0010*np.sin(1.7*a+z*95+.6))*fold+.003)+ss(.640,.600,z)*(.009+.009*ss(1.6,2.4,np.abs(a))))[:,None]*(np.abs(n[:,2])<.8)[:,None]
head.data.vertices.foreach_set('co',v.ravel()); head.data.update(); head.data.materials.clear(); head['mat']='mask'; bpy.data.materials.new('mask'); head.data.materials.append(bpy.data.materials['mask'])
# ---- vest front
T=3.2
patch('plate',R1,-.142,.078,.428,.548,.0016,.0022,tilt=T,rad=.010); patch('name_patch',R1,-.132,.064,.492,.540,.003,.0035,'velcro',tilt=T,rad=.003)
for i,y in enumerate((.4735,.4555,.4375)): patch(f'molle{i}',R1,-.128,.061,y-.0068,y+.0068,.003,.0012,'web',tilt=T*.7,rad=.001,bow=(.0315,.0022),n=54,bev=.0005)
ring('hem',R1,.312,.330,.001,.0035,'web'); ring('cummer',R1,.329,.418,.0035,.003)
patch('cum_front',R1,-.122,.058,.333,.415,.0062,.0022,'velcro',rad=.004,tilt=.5)
patch('flapL',R1,ang(R1,-.112,.37,False)-.95,ang(R1,-.112,.37,False),.328,.420,.0068,.0034,byang=True,rad=.006); patch('flapR',R1,ang(R1,.046,.37,False),ang(R1,.046,.37,False)+.95,.328,.420,.0068,.0034,byang=True,rad=.012)
# back: plate, webbing rows, blank patch, carry handle
patch('back_plate',R1,-.140,.074,.425,.549,.0016,.0022,back=True,rad=.012); patch('back_patch',R1,-.100,.034,.512,.540,.003,.003,'velcro',back=True,rad=.003)
for i,y in enumerate((.497,.479,.461,.443)): patch(f'bmolle{i}',R1,-.128,.062,y-.0066,y+.0066,.003,.0012,'web',back=True,rad=.001,bow=(.0317,.0022),n=54,bev=.0005)
patch('back_cum',R1,-.090,.024,.333,.415,.0062,.003,back=True,rad=.006)
for i,y in enumerate((.395,.374,.353)): patch(f'cmolle{i}',R1,-.084,.018,y-.0062,y+.0062,.009,.0012,'web',back=True,rad=.001,bow=(.034,.002),n=33,bev=.0005)
patch('handle',R1,-.066,.000,.553,.566,.004,.002,'web',back=True,rad=.004,bow=(.066,.011),n=30)
# letters, cut out of white cloth and laid on the patch
c=bpy.data.curves.new('t','FONT'); c.body='DONDA'; c.font=bpy.data.fonts.load('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'); c.size=1; c.space_character=.98; to=bpy.data.objects.new('t',c); S.collection.objects.link(to); bpy.context.view_layer.update(); m=bpy.data.meshes.new_from_object(to.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(to)
q=np.array([x.co[:2] for x in m.vertices]); q=(q-(q.min(0)+q.max(0))/2)/np.ptp(q,axis=0); X=-.034+q[:,0]*.134; Y=.516+q[:,1]*.034+math.tan(math.radians(T))*(X+.034); TH=np.array([ang(R1,x,y,False) for x,y in zip(X,Y)]); l=mesh('letters',surf(R1,TH,Y,.0085),[p.vertices for p in m.polygons],'white'); bm=bmesh.new(); bm.from_mesh(l.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(l.data); bm.free(); mod(l,'SOLIDIFY',thickness=.0032,offset=0); mod(l,'BEVEL',width=.0004,segments=1,limit_method='ANGLE',angle_limit=.9)
# ---- belt with a real buckle and loops
ring('belt',R2,.271,.299,.0015,.0035,'web'); patch('buckle',R2,-.0535,-.0105,.267,.303,.005,.0042,'metal',rad=.004,n=12); patch('buckle_in',R2,-.046,-.018,.273,.297,.0093,.0016,'web',rad=.002)
for i,x in enumerate((-.118,.036)): patch(f'loop{i}',R2,x-.006,x+.006,.264,.307,.004,.0022,'cloth',rad=.002)
for i,x in enumerate((-.12,-.033,.054)): patch(f'bloop{i}',R2,x-.006,x+.006,.264,.307,.004,.0022,'cloth',back=True,rad=.002)
patch('pouch',R2,ang(R2,.075,.28,False),ang(R2,.075,.28,False)+.42,.246,.306,.004,.016,byang=True,rad=.006,bev=.003); patch('pouch_lid',R2,ang(R2,.075,.28,False)-.03,ang(R2,.075,.28,False)+.45,.279,.311,.0185,.0028,byang=True,rad=.006)
# ---- boot soles: welt, then cleats
from scipy.spatial import ConvexHull
for s,(x0,q) in enumerate(soles):
    h=ConvexHull(q[:,:2]); p=q[h.vertices][:,:2]; c=p.mean(0); t=np.linspace(0,2*math.pi,72)[:-1]; pa=np.arctan2(p[:,1]-c[1],p[:,0]-c[0]); pr=np.hypot(*(p-c).T); o=np.argsort(pa); r=np.interp(t,np.r_[pa[o]-2*math.pi,pa[o],pa[o]+2*math.pi],np.tile(pr[o],3)); r=np.convolve(np.r_[r[-3:],r,r[:3]],np.ones(7)/7,'valid')
    N=len(t); lv=[(-.206,.97),(-.208,1.035),(-.2165,1.045),(-.218,1.015),(-.220,1.045),(-.2335,1.04),(-.2365,1.0)]; v=np.concatenate([np.c_[c[0]+r*k*np.cos(t),c[1]+r*k*np.sin(t),np.full(N,z)] for z,k in lv]+[np.array([[c[0],c[1],-.2365]])]); f=[(k*N+i,(k+1)*N+i,(k+1)*N+(i+1)%N,k*N+(i+1)%N) for k in range(len(lv)-1) for i in range(N)]+[((len(lv)-1)*N+i,len(v)-1,(len(lv)-1)*N+(i+1)%N) for i in range(N)]
    mesh(f'sole{s}',v,f,'rubber'); inside=lambda x,y,m=.86:np.hypot(x-c[0],y-c[1])<m*np.interp(math.atan2(y-c[1],x-c[0])%(2*math.pi),t,r)
    y0,y1=p[:,1].min(),p[:,1].max(); hgt=y1-y0; yy=y0+.016
    while yy<y1-.008:
        u=(yy-y0)/hgt
        if not .54<u<.66:
            for sg in(-1,1):
                xs=[x for x in np.linspace(.004,.07,34) if inside(c[0]+sg*x,yy)]
                if len(xs)>4:
                    a,b=xs[0],xs[-1]; k=np.array([[a,yy-.0045-.0],[b,yy-.0045+.006],[b,yy+.0045+.006],[a,yy+.0045]]); k[:,0]=c[0]+sg*k[:,0]; v=np.r_[np.c_[k,np.full(4,-.235)],np.c_[k,np.full(4,-.2425)]]
                    o=mesh('cleat',v,[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'rubber'); mod(o,'BEVEL',width=.0012,segments=1,limit_method='ANGLE',angle_limit=.9)
        yy+=.0185
bpy.ops.object.select_all(action='DESELECT'); dg=bpy.context.evaluated_depsgraph_get(); tot=0
for o in list(S.objects):
    if o.modifiers: m=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=m
    bm=bmesh.new(); bm.from_mesh(o.data)
    if o.name!='body': bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    bmesh.ops.triangulate(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); tot+=len(o.data.polygons); print(o.name,len(o.data.polygons),end='  ')
print('\ntotal',tot); bpy.ops.wm.save_as_mainfile(filepath=W+'scene.blend')
