"""Find the camera of every view by lining up outlines and dark/light edges."""
import sys,numpy as np,trimesh,cv2,json
from PIL import Image
from scipy.optimize import minimize
E=trimesh.transformations.euler_matrix; Z=256
def axes(p): return (E(0,0,p[2])[:3,:3]@E(p[1],0,0)[:3,:3]@E(0,-p[0],0)[:3,:3])
def proj(p,V): q=V@axes(p).T; w=1/(1-p[3]*q[:,2]); return np.stack([.5+p[4]*q[:,0]*w+p[5],.5-p[4]*q[:,1]*w+p[6],q[:,2]],1)
def mask(k,S=960):     # every cut-out on one square canvas
    a=np.asarray(Image.open(f'{k}_a.png')); o=np.zeros((S,S),np.uint8); a=a[:S,:S]; o[:a.shape[0],:a.shape[1]]=a; return o
def sil(p,V,F): q=np.round(proj(p,V)[:,:2]*Z*16).astype(np.int32); m=np.zeros((Z,Z),np.uint8); [cv2.fillConvexPoly(m,t,1,shift=4) for t in q[F]]; return m
Y0=dict(front=0,back=np.pi,left=np.pi/2,right=-np.pi/2)
if len(sys.argv)>3 and "fit.py" in sys.argv[0]: Y0={k:Y0[k] for k in sys.argv[3].split(',')}
def lit(k,S=960): u=(np.asarray(Image.open(f'{k}_u.png').convert('L'))[:S,:S]/255.)**.55; g=np.zeros((S,S),np.float32); g[:u.shape[0],:u.shape[1]]=u; return g
if __name__=='__main__':
    m=trimesh.load(sys.argv[1],process=False); V=np.asarray(m.vertices); F=np.asarray(m.faces); s=trimesh.sample.sample_surface(m,60000,seed=0)[0]
    out={}
    for k in Y0:
        T=cv2.resize(mask(k),(Z,Z),interpolation=cv2.INTER_AREA)>127; ys,xs=np.nonzero(T); dT=cv2.distanceTransform((~T).astype(np.uint8),cv2.DIST_L2,5); dI=cv2.distanceTransform(T.astype(np.uint8),cv2.DIST_L2,5)
        def cost(p):
            q=proj(p,s)[:,:2]*Z; x,y=q[:,0].astype(int).clip(0,Z-1),q[:,1].astype(int).clip(0,Z-1); r=np.zeros((Z,Z),np.uint8); r[y,x]=1; r=cv2.morphologyEx(r,cv2.MORPH_CLOSE,np.ones((3,3)))>0
            return ((r&~T)*(1+dT)).sum()/T.sum()+((T&~r)*(1+dI)).sum()/T.sum()+.3*max(0,p[3]-.35)+.3*max(0,-p[3])
        best=None; h0=(ys.max()-ys.min())/Z
        for yaw in ([Y0[k]] if k in('front','back') else [Y0[k],Y0[k]*.62]):
            for el in [.1]:
                p=np.array([yaw,el,0,.12,1,0,0.]); q=proj(p,s); p[4]=(xs.max()-xs.min())/Z/np.ptp(q[:,0]); q=proj(p,s); p[5]=(xs.max()+xs.min())/2/Z-(q[:,0].max()+q[:,0].min())/2; p[6]=(ys.max()+ys.min())/2/Z-(q[:,1].max()+q[:,1].min())/2
                for it in range(2):
                    X=np.vstack([p]+[p+np.eye(7)[i]*[.12,.12,.04,.08,.04,.02,.02][i] for i in range(7)]); r=minimize(cost,p,method='Nelder-Mead',options=dict(initial_simplex=X,maxfev=260,xatol=1e-4,fatol=1e-5)); p=r.x
                if best is None or r.fun<best[0]: best=(r.fun,p)
        c,p=best; m=sil(p,V,F)>0; print(k,round(c,4),'overlap %.3f'%((m&T).sum()/(m|T).sum()),p.round(3),flush=True); out[k]=p.tolist()
    json.dump(out,open(sys.argv[2],'w'))
