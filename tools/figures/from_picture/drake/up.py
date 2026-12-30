"""Cut every view out of the two sheets and enlarge it 16 times. Boxes are in 512-wide units, so a bigger sheet can be dropped in."""
import torch,numpy as np,sys; from PIL import Image; from spandrel import ModelLoader
torch.set_num_threads(4); torch.set_grad_enabled(False); m=ModelLoader('cpu').load_from_file('/tmp/g3d/w/esr/x4.pth').model.eval().to(torch.bfloat16)
def x4(im):
    x=np.asarray(im).astype(np.float32)/255; H,W=x.shape[:2]; o=np.zeros((H*4,W*4,3),np.uint8); T,P=240,16
    for y in range(0,H,T):
        for z in range(0,W,T):
            y0,z0=max(0,y-P),max(0,z-P); r=m(torch.from_numpy(x[y0:y+T+P,z0:z+T+P]).permute(2,0,1)[None].to(torch.bfloat16))[0].float().permute(1,2,0).clamp(0,1).numpy(); hh,ww=min(T,H-y),min(T,W-z); o[y*4:(y+hh)*4,z*4:(z+ww)*4]=(r[(y-y0)*4:(y-y0+hh)*4,(z-z0)*4:(z-z0+ww)*4]*255).round()
    return Image.fromarray(o)
A,B=[Image.open(p).convert('RGB') for p in('body.jpg','head.jpg')]
BX=dict(front=(A,(44,9,92,127),1),back=(A,(168,9,216,127),1),left=(A,(294,9,338,127),1),right=(A,(432,9,476,127),1),q=(A,(302,153,346,271),1),hshot=(A,(406,150,492,270),1),hfront=(B,(50,0,124,90),1),hleft=(B,(212,0,304,90),1),hright=(B,(384,0,474,90),1),hback=(B,(220,98,292,183),1),hq=(B,(50,98,122,183),1),afl=(B,(341,112,512,166),1),afr=(B,(170,204,342,262),1),aul=(B,(66,192,114,278),1),aur=(B,(396,192,444,278),1))
for k in sys.argv[1:] or BX:
    S,b,_=BX[k]; f=S.width/512; c=S.crop([round(v*f) for v in b]); u=x4(c)
    while u.width<(b[2]-b[0])*12: u=x4(u.resize((u.width//2,u.height//2),Image.LANCZOS)) if u.width*2>(b[2]-b[0])*16 else x4(u)
    u=u.resize((round((b[2]-b[0])*16),round((b[3]-b[1])*16)),Image.LANCZOS); u.save(k+'_u.png'); print(k,c.size,u.size,flush=True)
