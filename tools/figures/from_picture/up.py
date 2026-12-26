"""Sharpen a cut-out picture to four times its size with Real-ESRGAN, tile by tile."""
import sys,time,torch,numpy as np
from PIL import Image
from scipy import ndimage as nd
from spandrel import ModelLoader
torch.set_num_threads(4); torch.set_grad_enabled(False); n=sys.argv[1]; VIEW=n.endswith('.png'); t=time.time(); m=ModelLoader('cpu').load_from_file('w/esr/x4.pth').model.eval().to(torch.bfloat16)
a=np.asarray(Image.open(n).convert('RGBA') if VIEW else Image.open(f'{n}_in.png')); i=nd.distance_transform_edt(a[...,3]<230,return_distances=False,return_indices=True); x=a[...,:3][i[0],i[1]].astype(np.float32)/255; H,W=x.shape[:2]; out=np.zeros((H*4,W*4,3),np.uint8); T,P=192,16
for y in range(0,H,T):
    for z in range(0,W,T):
        if a[y:y+T,z:z+T,3].max()<20: out[y*4:(y+T)*4,z*4:(z+T)*4]=np.clip(x[y:y+T,z:z+T].repeat(4,0).repeat(4,1)*255,0,255); continue
        y0,z0=max(0,y-P),max(0,z-P); q=torch.from_numpy(x[y0:y+T+P,z0:z+T+P]).permute(2,0,1)[None].to(torch.bfloat16); r=m(q)[0].float().permute(1,2,0).clamp(0,1).numpy(); hh,ww=min(T,H-y),min(T,W-z); out[y*4:(y+hh)*4,z*4:(z+ww)*4]=(r[(y-y0)*4:(y-y0+hh)*4,(z-z0)*4:(z-z0+ww)*4]*255).round()
Image.fromarray(out).save(n[:-4]+'_up.png' if VIEW else f'{n}_up.png'); print('up',round(time.time()-t))
