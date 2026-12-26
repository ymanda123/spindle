"""Take the stage light out of the picture before it is used to paint the sides and back."""
import sys,time,numpy as np,torch,cv2
from PIL import Image
from diffusers import StableDiffusionInstructPix2PixPipeline as P,EulerAncestralDiscreteScheduler as Sch
torch.set_num_threads(4); t0=time.time(); p=P.from_pretrained('w/tex/hunyuan3d-delight-v2-0',torch_dtype=torch.bfloat16,safety_checker=None); p.scheduler=Sch.from_config(p.scheduler.config)
for n in sys.argv[1:]:
    im=Image.open(f'{n}_in.png'); bb=im.getchannel('A').getbbox(); im=im.crop(bb); W=int(max(im.size)*1.4); q=Image.new('RGBA',(W,W),(255,255,255,0)); q.paste(im,((W-im.width)//2,(W-im.height)//2)); a=np.array(q.resize((512,512),Image.LANCZOS)); al=cv2.erode(a[...,3],np.ones((3,3))); a[al==0,:3]=255; A=al[...,None]/255.; src=a[...,:3]*A+255*(1-A)
    g=np.asarray(p(prompt='',image=Image.fromarray(src.astype(np.uint8)),generator=torch.manual_seed(42),num_inference_steps=50,image_guidance_scale=1.5,guidance_scale=1.0,height=512,width=512).images[0]).astype(float)
    m=al>128; r=g.copy()
    for k in range(3): r[...,k]=np.clip((g[...,k]-.95*g[m][:,k].mean())*(a[...,k][m].std()/g[m][:,k].std())+.95*a[...,k][m].mean(),0,255)
    if ((g-a[...,:3])**2).mean()<((r-a[...,:3])**2).mean(): r=g
    r=r*A+255*(1-A); Image.fromarray(r.astype(np.uint8)).save(f'{n}_ref.png'); Image.fromarray(np.hstack([src,g,r]).astype(np.uint8)).save(f'ref_{n}.jpg'); print(n,round(time.time()-t0),flush=True)
