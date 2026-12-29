import torch,numpy as np
from PIL import Image
from spandrel import ModelLoader
torch.set_num_threads(4); torch.set_grad_enabled(False); m=ModelLoader('cpu').load_from_file('/tmp/g3d/w/esr/x4.pth').model.eval().to(torch.bfloat16)
def x4(im):
    x=np.asarray(im).astype(np.float32)/255; H,W=x.shape[:2]; o=np.zeros((H*4,W*4,3),np.uint8); T,P=240,16
    for y in range(0,H,T):
        for z in range(0,W,T):
            y0,z0=max(0,y-P),max(0,z-P); r=m(torch.from_numpy(x[y0:y+T+P,z0:z+T+P]).permute(2,0,1)[None].to(torch.bfloat16))[0].float().permute(1,2,0).clamp(0,1).numpy(); hh,ww=min(T,H-y),min(T,W-z); o[y*4:(y+hh)*4,z*4:(z+ww)*4]=(r[(y-y0)*4:(y-y0+hh)*4,(z-z0)*4:(z-z0+ww)*4]*255).round()
    return Image.fromarray(o)
import sys
s=Image.open('sheet_in.jpg').convert('RGB')
B=dict(front=(112,20,226,334),back=(446,20,560,334),left=(790,20,884,334),right=(1136,20,1226,334),q=(775,398,905,706),top=(100,480,238,612),face=(1008,380,1344,729))
for k in sys.argv[1:]: x4(s.crop(B[k])).save(k+'_u.png'); print(k,flush=True)

for k,b in dict(hleft=(810,24,872,88),hright=(1150,24,1214,88),hback=(480,20,530,84)).items(): x4(x4(s.crop(b)).resize(((b[2]-b[0])*2,(b[3]-b[1])*2),Image.LANCZOS)).save(k+'_u.png'); print(k,flush=True)
