import torch,numpy as np,time
from PIL import Image
from spandrel import ModelLoader
torch.set_num_threads(4); torch.set_grad_enabled(False); m=ModelLoader('cpu').load_from_file('weights/x4.pth').model.eval().to(torch.bfloat16)
box=dict(front=(50,75,285,315),back=(50,75,285,315),left=(50,75,285,315),right=(50,75,285,315),q=(50,55,285,300),qb=(50,55,285,300),top=(50,85,285,255),head=(0,30,333,377))
for k,b in box.items():
    t=time.time(); x=np.asarray(Image.open(k+'.png').crop(b)).astype(np.float32)/255
    r=m(torch.from_numpy(x).permute(2,0,1)[None].to(torch.bfloat16))[0].float().permute(1,2,0).clamp(0,1).numpy(); r=Image.fromarray((r*255).round().astype(np.uint8)); r.save(k+'_u.png')
    print(k,round(time.time()-t),flush=True)
