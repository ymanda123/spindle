"""Turn a saved shape code into a mesh: a coarse grid first, then only the cells near the surface."""
import sys,time
sys.path.insert(0,'/tmp/hy2')
import torch,yaml,numpy as np,trimesh
from scipy import ndimage as nd
from skimage import measure
from safetensors import safe_open
from hy3dgen.shapegen.models import ShapeVAE
torch.set_grad_enabled(False); torch.set_num_threads(4)
def vae(d='/tmp/mv/w',pre='vae.'):
    c=yaml.safe_load(open(d+'/config.yaml'))['vae']['params']; v=ShapeVAE(**c)
    f=safe_open(d+'/model.fp16.safetensors','pt'); v.load_state_dict({k[len(pre):]:f.get_tensor(k).float() for k in f.keys() if k.startswith(pre)},strict=False); return v
def decode(v,z,res=(64,128,256,512),chunk=40000):
    t=time.time(); z=v(z.float()/v.scale_factor); B=1.01
    def ask(ix,n):
        out=[]; p=torch.from_numpy(ix.astype(np.float32))*(2*B/n)-B
        for i in range(0,len(p),chunk):
            with torch.autocast('cpu',torch.bfloat16): 
                out.append(v.geo_decoder(queries=p[i:i+chunk][None],latents=z)[0,:,0].float())
        return torch.cat(out).numpy()
    n=res[0]; ix=np.stack(np.meshgrid(*[np.arange(n+1)]*3,indexing='ij'),-1).reshape(-1,3); G=ask(ix,n).reshape(n+1,n+1,n+1)
    for m in res[1:]:
        s=G>0; e=nd.binary_dilation(s)^nd.binary_erosion(s,border_value=1); e|=np.abs(G)<.3 if m==res[1] else False
        e=nd.binary_dilation(e,iterations=1)
        U=nd.zoom(G,(m+1)/(n+1),order=1,grid_mode=False) if m<=512 else None
        k=np.zeros((m+1,)*3,bool); w=np.argwhere(e)*2; w=w[(w<=m).all(1)]; k[tuple(w.T)]=1; k=nd.binary_dilation(k,np.ones((3,3,3)))
        ix=np.argwhere(k); U[k]=ask(ix,m); G=U; n=m; print(' grid',m,len(ix),round(time.time()-t),flush=True)
    global LAST; LAST=G
    V,F,_,_=measure.marching_cubes(G,0.0); V=V*(2*B/n)-B
    return trimesh.Trimesh(V,F[:,::-1],process=True)
if __name__=='__main__':
    v=vae(); top=int(sys.argv[1])
    for tag in sys.argv[2:]:
        print(tag); m=decode(v,torch.load(f'/tmp/dr/out/{tag}.pt'),[top//8,top//4,top//2,top])
        tag=tag+'f' if top>256 else tag; np.save(f'/tmp/dr/out/{tag}_g.npy',np.clip(LAST,-30,30).astype(np.float16)); c=m.split(only_watertight=False); m=trimesh.util.concatenate([x for x in c if len(x.faces)>.002*len(m.faces)]); m.export(f'/tmp/dr/out/{tag}.ply'); print(tag,m.vertices.shape,m.faces.shape,m.bounds.round(2).tolist(),m.volume)
