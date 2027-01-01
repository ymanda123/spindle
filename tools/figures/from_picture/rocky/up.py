import torch,numpy as np,sys
from PIL import Image
from spandrel import ModelLoader
torch.set_num_threads(4); torch.set_grad_enabled(False); m=ModelLoader('cpu').load_from_file('w/x4.pth').model.eval().to(torch.bfloat16)
def x4(im):
    x=np.asarray(im).astype(np.float32)/255; H,W=x.shape[:2]; r=m(torch.from_numpy(np.pad(x,((12,12),(12,12),(0,0)),'edge')).permute(2,0,1)[None].to(torch.bfloat16))[0].float().permute(1,2,0).clamp(0,1).numpy()[48:-48,48:-48]; return Image.fromarray((r*255).round().astype(np.uint8))
for k in sys.argv[1:]: x4(Image.open(f'raw/{k}.png').convert('RGB')).save(f'raw/{k}_u.png'); print(k,flush=True)
