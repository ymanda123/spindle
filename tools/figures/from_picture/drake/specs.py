"""Rectangle glasses for the finished head: frameless: clear lenses with a polished edge (kind 26, drawn last by the app as glass), bridge and pads. The old arms stay.
fit(V,F,N,uv,kd,q,Mh,v): q = the first points in the head's own frame, Mh = head frame to figure (3x3), v = the owner's settings."""
import numpy as np,trimesh,look
from collections import defaultdict
from jewels import TILE,Z,nrm
CX,CY,W,H,RC=.262,.172,.385,.236,.045; zf=lambda x:.800-.50*x*x
def outline(grow=0.,n=9):
    w,h,r=W/2+grow,H/2+grow,RC+grow; a=np.linspace(0,np.pi/2,n); return np.concatenate([np.c_[sx*0+cx+r*np.cos(a+o),cy+r*np.sin(a+o)] for cx,cy,o,sx in((w-r,h-r,0,1),(-w+r,h-r,np.pi/2,1),(-w+r,-h+r,np.pi,1),(w-r,-h+r,1.5*np.pi,1))])
def fit(V,F,N,uv,kd,q,Mh,v):
    n1=len(q); hd=F[(F<n1).all(1)&np.isin(kd[F[:,0]],(3,6))]; cc=trimesh.graph.connected_component_labels(trimesh.Trimesh(q,hd,process=False).face_adjacency,node_count=len(hd)); gone=np.zeros(len(V),bool)
    for c in np.unique(cc):
        u=np.unique(hd[cc==c]); lo,hi=q[u].min(0),q[u].max(0)
        if lo[2]>.60 and lo[1]>-.05 and hi[1]<.4: gone[u]=True
    F=F[~gone[F].any(1)]; print('old frame points off',gone.sum())
    arm=(kd==3)&~gone; arm[n1:]=False; arm[:n1]&=(q[:,1]>.15)&(q[:,1]<.45); kd=kd.copy(); kd[arm]=25; print('arm points',arm.sum())
    fit.edge=[]; only=defaultdict(float,{k:v[k] for k in('headSize','headWidth','headTilt','neck')}); C=V[0]*0; k0=np.nonzero(kd[:n1]<0)[0]
    # place of the head: from points that sit fully on it
    out=[[],[],[],[],[]]; n0=len(V); T0=fit.off
    def add(P,f,n,k):
        nonlocal n0
        P=np.asarray(P,float); n=nrm(np.asarray(n,float)); a=.24*v['headTilt']; X=(P+look.move(P,only,np.ones(len(P),bool)))@Mh+T0; up=Mh/np.linalg.norm(Mh,axis=1,keepdims=True); n=np.c_[n[:,0],n[:,1]*np.cos(a)+n[:,2]*np.sin(a),n[:,2]*np.cos(a)-n[:,1]*np.sin(a)]@up; f=np.array(f); fn=np.cross(X[f[:,1]]-X[f[:,0]],X[f[:,2]]-X[f[:,0]]); b=(fn*n[f].sum(1)).sum(1)<0; f[b]=f[b][:,::-1]; x,y,w,h=TILE['silver']
        for o,z in zip(out,(X,f+n0,n,np.tile([(x+w/2)/Z,(y+h/2)/Z],(len(X),1)),np.full(len(X),k))): o.append(z)
        n0+=len(X)
    def tube(P,rx,ry,k=25,closed=False,w=8):
        P=np.array(P,float); T=nrm(np.roll(P,-1,0)-np.roll(P,1,0)) if closed else nrm(np.gradient(P,axis=0)); U=np.tile([0,0,1.],(len(P),1)); U=nrm(U-T*(U*T).sum(1,keepdims=True)); S=np.cross(T,U); a=np.arange(w)*2*np.pi/w; d=S[:,None]*np.cos(a)[None,:,None]*rx+U[:,None]*np.sin(a)[None,:,None]*ry; i=np.arange(len(P)*w).reshape(len(P),w); j=np.roll(i,-1,0) if closed else i[1:]; i=i if closed else i[:-1]; r=lambda z:np.roll(z,-1,1); nn=S[:,None]*np.cos(a)[None,:,None]/rx+U[:,None]*np.sin(a)[None,:,None]/ry; add((P[:,None]+d).reshape(-1,3),np.r_[np.c_[i.ravel(),r(i).ravel(),r(j).ravel()],np.c_[i.ravel(),r(j).ravel(),j.ravel()]],nn.reshape(-1,3),k)
    for s in(-1,1):
        # mounts: a small screw head on the glass, then the hinge from the upper outer corner to the start of the arm
        for mx,my in((CX+W/2-.030,CY+.055),(CX-W/2+.024,CY+.052)): z=zf(mx); tube([(s*mx,my,z-.020),(s*mx,my,z+.010),(s*mx,my,z+.0101)],.0105,.0105)
        tube([(s*(CX+W/2-.032),CY+.055,zf(CX+W/2-.032)-.013),(s*(CX+W/2-.002),CY+.055,zf(CX+W/2)-.013),(s*(CX+W/2+.012),CY+.052,zf(CX+W/2)-.012),(s*(CX+W/2+.010),CY+.048,zf(CX+W/2)-.045)],.012,.009)
        tube([(s*.080,CY-.035,zf(.08)-.012),(s*.098,CY-.050,zf(.1)-.040),(s*.102,CY-.062,zf(.1)-.055)],.004,.004,w=5)
    t=np.linspace(-1,1,13); tube(np.c_[t*(CX-W/2+.026),CY+.052+.022*(1-t*t),zf(t*(CX-W/2))-.012+.036*(1-t*t)],.010,.010)
    for s in(-1,1):   # the lenses come last in the file
        o=outline(0,7); g=np.array([0,.022,.05,.10]); L=[outline(-k,7) if k<.045 else o*(1-k/(H/2)*1.0) for k in g]+[o*.25]; P=np.concatenate(L+[np.zeros((1,2))]); m=len(o); k_=len(L); x=s*(CX+P[:,0]); X=np.c_[x,CY+P[:,1],zf(x)]; n=np.c_[x*.55+(P[:,0]*s)*.35,P[:,1]*.75,np.ones(len(P))]; i=np.arange(k_*m).reshape(k_,m); r=lambda z:np.roll(z,-1)
        f=np.concatenate([np.r_[np.c_[i[k],r(i[k]),r(i[k+1])],np.c_[i[k],r(i[k+1]),i[k+1]]] for k in range(k_-1)]+[np.c_[i[-1],r(i[-1]),np.full(m,k_*m)]]); add(X,f,n,26); fit.edge.append(np.arange(len(P))<m)
        # the thickness of the glass, seen from the side
        T=nrm(np.roll(o,-1,0)-np.roll(o,1,0)); on=np.c_[T[:,1]*s,-T[:,0],np.zeros(m)]; A=np.c_[s*(CX+o[:,0]),CY+o[:,1],zf(s*(CX+o[:,0]))]; B=A-[0,0,.016]; q_=np.arange(m); add(np.r_[A,B],np.r_[np.c_[q_,r(q_),r(q_)+m],np.c_[q_,r(q_)+m,q_+m]],np.r_[on,on],26); fit.edge.append(np.ones(2*m,bool))
    fit.n0=len(V)
    return np.r_[V,np.concatenate(out[0])],np.r_[F,np.concatenate(out[1])],np.r_[N,np.concatenate(out[2])],np.r_[uv,np.concatenate(out[3])],np.r_[kd,np.concatenate(out[4])]
