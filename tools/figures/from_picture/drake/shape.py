import sys,time,types
sys.path.insert(0,'/tmp/hy2')
import torch,numpy as np
from PIL import Image
torch.set_num_threads(4); t0=time.time()
from hy3dgen.shapegen import Hunyuan3DDiTFlowMatchingPipeline as P
steps,seeds,g=int(sys.argv[1]),sys.argv[2].split(','),2.2
torch.set_grad_enabled(False)
p=P.from_single_file('w/model.fp16.safetensors','w/config.yaml',device='cpu',dtype=torch.bfloat16,use_safetensors=True)
p.dtype=torch.float32; p.vae.to(torch.float32); p.conditioner.to(torch.float32); print('loaded',round(time.time()-t0),flush=True)
fw=p.model.forward; p.model.forward=lambda *a,**k: fw(*a,**k).float()
def im(k):
    a=np.asarray(Image.open(k+'_a.png')); r=(np.asarray(Image.open(k+'_u.png'))/255.)**float(g and .8); 
    a=a.copy(); r=(r*255).astype(np.uint8)
    if pre=='h':   # every head picture is at one scale: a nearly clear dot top and bottom keeps it so
        H=1440
        if a.shape[0]<H: a=np.pad(a,((0,H-a.shape[0]),(0,0))); r=np.pad(r,((0,H-r.shape[0]),(0,0),(0,0)))
        c=int(np.nonzero((a>90).any(0))[0][[0,-1]].mean()); a[0,c]=a[-1,c]=1
    return Image.fromarray(np.dstack([r,a]))
pre,tag,vs=sys.argv[3],sys.argv[4],sys.argv[5].split(',')
V={k:im(pre+k) for k in vs}
for s in seeds:
    with torch.autocast('cpu',torch.bfloat16): z=p(image=V,num_inference_steps=steps,guidance_scale=5.0,generator=torch.manual_seed(int(s)),output_type='latent',enable_pbar=False)
    torch.save(z,f'out/{tag}_{s}.pt'); print(s,z.shape,round(time.time()-t0),flush=True)
