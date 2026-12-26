"""Find the camera the picture was taken from: match the model's outline to the figure's outline."""
import sys,json,numpy as np,trimesh
from PIL import Image
from scipy import ndimage as nd
from scipy.optimize import minimize
S=192
def cam(p,V):
    yaw,pit,rol,k,s,tx,ty=p; E=trimesh.transformations.euler_matrix
    q=V@(E(0,0,rol)[:3,:3]@E(pit,0,0)[:3,:3]@E(0,-yaw,0)[:3,:3]).T; w=1/(1-k*q[:,2]); return np.stack([.5+s*q[:,0]*w+tx,.5-s*q[:,1]*w+ty,q[:,2]],1)
if __name__=='__main__':
    for n in sys.argv[1:]:
        a=np.asarray(Image.open(f'{n}_in.png').getchannel('A').resize((S,S),Image.BOX))/255.; D=nd.distance_transform_edt(a>.5)-nd.distance_transform_edt(a<=.5)
        m=trimesh.load(f'out/{n}_1234.ply',process=False); V=np.asarray(m.vertices); V=V[np.random.default_rng(0).choice(len(V),90000,False)]
        def mask(p):
            q=cam(p,V); x=(q[:,0]*S).astype(int); y=(q[:,1]*S).astype(int); ok=(x>=0)&(x<S)&(y>=0)&(y<S); g=np.zeros((S,S)); g[y[ok],x[ok]]=1; return nd.gaussian_filter(nd.binary_closing(g).astype(float),.7)
        T=nd.gaussian_filter(a,.7)
        def cost(p):
            g=mask(p); return 1-np.minimum(g,T).sum()/np.maximum(g,T).sum()+.02*abs(p[2])
        best=None
        for yaw in (-.5,-.25,0,.25,.5):
            for pit in (0,.3): 
                r=minimize(cost,[yaw,pit,0,.12,.46,0,0],method='Nelder-Mead',options=dict(maxiter=160,initial_simplex=np.array([[yaw,pit,0,.12,.46,0,0]]+[list(np.array([yaw,pit,0,.12,.46,0,0])+np.eye(7)[i]*d) for i,d in enumerate((.15,.12,.04,.1,.03,.03,.03))])))
                if best is None or r.fun<best.fun: best=r
        for _ in range(2): best=minimize(cost,best.x,method='Nelder-Mead',options=dict(maxiter=500,xatol=1e-5,fatol=1e-6))
        print(n,'miss',round(best.fun,4),best.x.round(3).tolist(),flush=True); json.dump(best.x.tolist(),open(f'out/{n}_cam.json','w'))
