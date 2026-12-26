"""Six painted views of a mesh (front, sides, back, top, bottom) from one picture, with Hunyuan3D-Paint turbo on the CPU."""
import sys,time,json,os
sys.path.insert(0,os.environ.get('HY3D','Hunyuan3D-2'))
import numpy as np,torch,trimesh
from PIL import Image
t0=time.time(); o=lambda *a:print(round(time.time()-t0),*a,flush=True)
AZ,EL=[0,90,180,270,0,180],[0,0,0,0,90,-90]; S=512
def frame(az,el):
    a,e=np.radians(az),np.radians(el); back=np.array([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)]); right=np.array([np.cos(a),0,-np.sin(a)]); return right,np.cross(back,right),back
def norm(V): 
    c=(V.max(0)+V.min(0))/2; return c,1.15/(2*np.linalg.norm(V-c,axis=1).max())
def maps(m,S=S):
    from trimesh.ray.ray_pyembree import RayMeshIntersector as R
    V=np.asarray(m.vertices); c,k=norm(V); P=(V-c)*k; q=trimesh.Trimesh(P,m.faces,process=False); N=np.asarray(q.vertex_normals); r=R(q); out=[]
    SS=2; H=S*SS; g=(np.arange(H)+.5)/H-.5; X,Y=np.meshgrid(g*1.2,-g*1.2)
    for az,el in zip(AZ,EL):
        rt,up,bk=frame(az,el); O=X[...,None]*rt+Y[...,None]*up+bk*2; O=O.reshape(-1,3); t=r.intersects_first(O,np.tile(-bk,(len(O),1))); h=t>=0
        F=q.faces[t[h]]; T=P[F]; bar=None
        nf=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); d=((T[:,0]-O[h])*nf).sum(1)/(nf@-bk+1e-12); p=O[h]-bk*d[:,None]; b=trimesh.triangles.points_to_barycentric(T,p); n=(N[F]*b[...,None]).sum(1); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
        w=lambda v:np.stack([-v[:,0],v[:,2],-v[:,1]],1)
        A=np.ones((H*H,3)); A[h]=(1-w(n))/2; B=np.ones((H*H,3)); B[h]=.5-w(p)/1.15
        out.append([Image.fromarray((np.clip(i.reshape(H,H,3),0,1)*255).astype(np.uint8)).resize((S,S),Image.BOX if j==0 else Image.NEAREST) for j,i in enumerate((A,B))])
    return [i[0] for i in out],[i[1] for i in out]
if __name__=='__main__':
    from diffusers import AutoencoderKL,LCMScheduler,DDIMScheduler
    from diffusers import UNet2DConditionModel
    from safetensors.torch import load_file
    from hy3dgen.texgen.hunyuanpaint.pipeline import HunyuanPaintPipeline
    from hy3dgen.texgen.hunyuanpaint.unet.modules import UNet2p5DConditionModel
    torch.set_num_threads(4); D='w/tex/hunyuan3d-paint-v2-0-turbo'
    u=UNet2p5DConditionModel(UNet2DConditionModel(**json.load(open(D+'/unet/config.json')))); u.to(torch.bfloat16); r=u.load_state_dict(torch.load(D+'/unet/diffusion_pytorch_model.bin',map_location='cpu',weights_only=True,mmap=True),strict=False); print('missing',len(r.missing_keys),{k.split('.')[-2] for k in r.unexpected_keys}); u=u.to(torch.bfloat16); o('unet')
    p=HunyuanPaintPipeline(vae=AutoencoderKL.from_pretrained(D+'/vae'),text_encoder=None,tokenizer=None,unet=u,scheduler=DDIMScheduler.from_pretrained(D+'/scheduler'),feature_extractor=None)
    p.scheduler=LCMScheduler.from_config(p.scheduler.config,timestep_spacing='trailing'); p.set_turbo(True)
    f0=u.forward
    def fw(*a,**k): 
        o(' step')
        with torch.autocast('cpu',torch.bfloat16): r=f0(*a,**k)
        return tuple(x.float() if torch.is_tensor(x) else x for x in r)
    u.forward=fw
    for n in sys.argv[1:]:
        m=trimesh.load(f'out/{n}_1234.ply',process=False); a,b=maps(m); o('maps')
        Image.fromarray(np.vstack([np.hstack(a),np.hstack(b)])).save(f'out/{n}_maps.png')
        im=Image.open(f'{n}_in.png'); bb=im.getchannel('A').getbbox(); im=im.crop(bb); W=int(max(im.size)*1.4); q=Image.new('RGBA',(W,W),(255,255,255,0)); q.paste(im,((W-im.width)//2,(W-im.height)//2)); q=q.resize((S,S),Image.LANCZOS)
        import os
        if os.path.exists(f'{n}_ref.png'): q=Image.open(f'{n}_ref.png').convert('RGB')
        torch.manual_seed(0); r=p([q],width=S,height=S,num_in_batch=6,camera_info_gen=[[((az//30+9)%12)//(3 if abs(el)==90 else 1)+{0:12,-90:36,90:40}[el] for az,el in zip(AZ,EL)]],camera_info_ref=[[0]],normal_imgs=[a],position_imgs=[b],num_inference_steps=30,generator=torch.manual_seed(0)).images
        for i,v in enumerate(r): v.save(f'out/{n}_v{i}.png')
        Image.fromarray(np.hstack([np.asarray(v) for v in r])).save(f'out/{n}_views.jpg',quality=90); o(n,'done')
