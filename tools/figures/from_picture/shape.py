import sys,time,os,types
sys.path.insert(0,os.environ.get('HY3D','Hunyuan3D-2'))
import torch,numpy as np
from PIL import Image
torch.set_num_threads(4); t0=time.time()
from hy3dgen.shapegen import Hunyuan3DDiTFlowMatchingPipeline as P
from hy3dgen.shapegen.models.autoencoders import HierarchicalVolumeDecoding
from hy3dgen.shapegen.pipelines import export_to_trimesh
o=lambda *a:print(round(time.time()-t0),*a,flush=True)
steps,res=int(sys.argv[1]),int(sys.argv[2]); jobs=sys.argv[3:]
torch.set_grad_enabled(False)
p=P.from_single_file('w/turbo/model.fp16.safetensors','w/turbo/config.yaml',device='cpu',dtype=torch.bfloat16,use_safetensors=True)
p.dtype=torch.float32; p.vae.to(torch.float32); p.conditioner.to(torch.float32); o('loaded')
fw=p.model.forward; p.model.forward=lambda *a,**k: fw(*a,**k).float()
p.vae.volume_decoder=HierarchicalVolumeDecoding()
for j in jobs:
    f,seed=j.split(':'); tag=os.path.basename(f).replace('_in.png','')+'_'+seed
    with torch.autocast('cpu',torch.bfloat16):
        z=p(image=Image.open(f),num_inference_steps=steps,guidance_scale=5.0,generator=torch.manual_seed(int(seed)),output_type='latent',enable_pbar=False)
    torch.save(z,f'out/{tag}.pt'); o(tag,'latent',z.shape)


