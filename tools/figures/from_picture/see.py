"""Quick look at a mesh from several sides: every vertex drawn as a lit dot, nearest wins."""
import sys,numpy as np,trimesh
from PIL import Image
def view(V,N,C,a,S=560,sc=None,ce=None,el=0.1):
    R=trimesh.transformations.euler_matrix(el,0,0)[:3,:3]@trimesh.transformations.euler_matrix(0,-a,0)[:3,:3]; p=(V-ce)@R.T; n=N@R.T
    x=((p[:,0]*sc+.5)*S).astype(int); y=((.5-p[:,1]*sc)*S).astype(int); ok=(n[:,2]>0)&(x>=0)&(x<S-1)&(y>=0)&(y<S-1)
    o=np.argsort(p[ok,2]); x,y=x[ok][o],y[ok][o]; l=np.clip(n[ok][o]@np.array([-.45,.55,.7]),0,1)*.85+.15; c=(C[ok][o] if C is not None else np.full((len(o),3),215.))*(l[:,None] if C is None else 1)
    im=np.full((S,S,3),40,np.uint8)
    for dx in(0,1):
        for dy in(0,1): im[y+dy,x+dx]=c
    im[y,x]=c; return im
if __name__=='__main__':
    out=sys.argv[1]; rows=[]
    for f in sys.argv[2:]:
        m=trimesh.load(f,process=False); V=np.asarray(m.vertices); N=np.asarray(m.vertex_normals); lo,hi=V.min(0),V.max(0); ce=(lo+hi)/2; sc=.92/(hi-lo).max()
        r=[view(V,N,None,a,sc=sc,ce=ce) for a in (0,.8,-.8,3.14)]
        h=np.array([V[V[:,1]>hi[1]-.35*(hi[1]-lo[1])].mean(0)])[0]; r.append(view(V,N,None,0.0,sc=sc*2.7,ce=np.array([h[0],hi[1]-.17*(hi[1]-lo[1]),h[2]])))
        rows.append(np.hstack(r[:4]))
    Image.fromarray(np.vstack(rows)).save(out,quality=88)
