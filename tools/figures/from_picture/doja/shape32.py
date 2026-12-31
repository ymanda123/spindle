import sys,time,gc; sys.path.insert(0,'/tmp/hy2')
import torch,numpy as np; from PIL import Image
torch.set_num_threads(4); torch.set_grad_enabled(False); t0=time.time()
from hy3dgen.shapegen import Hunyuan3DDiTFlowMatchingPipeline as P
o=lambda *a:print(round(time.time()-t0),*a,flush=True)
p=P.from_single_file('w/model.fp16.safetensors','w/config.yaml',device='cpu',dtype=torch.bfloat16,use_safetensors=True); p.dtype=torch.float32; o('loaded')
o({n:round(sum(q.numel() for q in m.parameters())/1e6) for n,m in(('dit',p.model),('vae',p.vae),('cond',p.conditioner))})
import importlib.util,types
def im(pre,k):
    a=np.asarray(Image.open(pre+k+'_a.png')).copy(); r=(np.asarray(Image.open(pre+k+'_u.png'))/255.)**.8; r=(r*255).astype(np.uint8)
    if pre=='h': c=int(np.nonzero((a>90).any(0))[0][[0,-1]].mean()); a[0,c]=a[-1,c]=1
    return Image.fromarray(np.dstack([r,a]))
jobs=dict(hd='h',bd=''); V={t:{k:im(pre,k) for k in('front','left','back','right')} for t,pre in jobs.items()}
p.conditioner.to(torch.float32); real=p.encode_cond; C={}
class Stop(Exception): pass
def grab(tag):
    def f(*a,**k): C[tag]=real(*a,**k); raise Stop
    return f
for t in jobs:
    p.encode_cond=grab(t)
    try: p(image=V[t],num_inference_steps=8,guidance_scale=5.0,generator=torch.manual_seed(1),output_type='latent',enable_pbar=False)
    except Stop: o(t,'pictures read')
p.conditioner=None; gc.collect(); p.vae.to(torch.float32); p.model.to(torch.float32); gc.collect(); fw=p.model.forward; n=[0]
def step(*a,**k): r=fw(*a,**k).float(); n[0]+=1; o('step',n[0]); return r
p.model.forward=step
for t in jobs:
    p.encode_cond=lambda *a,**k:C[t]
    z=p(image=V[t],num_inference_steps=8,guidance_scale=5.0,generator=torch.manual_seed(1),output_type='latent',enable_pbar=False); torch.save(z,f'out/{t}_1.pt'); o(t,z.shape)
