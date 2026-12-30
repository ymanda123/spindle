"""The sharper close-ups of eyes and mouth give the front picture its fine detail; light and place stay the front picture's."""
import numpy as np,cv2; from PIL import Image
f=np.asarray(Image.open('raw/hfront_u.png').convert('RGB')).astype(np.float32); G=lambda a,s:cv2.GaussianBlur(a,(0,0),s); g=lambda a:cv2.cvtColor(a.clip(0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY)
base=np.asarray(Image.open('hfront_u.png').convert('RGB')).astype(np.float32) if 0 else f.copy(); H,W=f.shape[:2]
def go(n,src,dst,box,fe=40):
    global base
    c=np.asarray(Image.open(n+'_u.png').convert('RGB')).astype(np.float32); M,_=cv2.estimateAffinePartial2D(np.float32(src),np.float32(dst)); print(n,'scale',np.hypot(M[0,0],M[0,1]).round(3))
    w=cv2.warpAffine(c,M,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE); x0,y0,x1,y1=box; a,b=g(G(f,3))[y0:y1,x0:x1],g(G(w,3))[y0:y1,x0:x1]; b=cv2.createCLAHE(2,(4,4)).apply(b); a=cv2.createCLAHE(2,(4,4)).apply(a)
    E=np.eye(2,3,dtype=np.float32)
    try: cc,E=cv2.findTransformECC(a,b,E,cv2.MOTION_AFFINE,(3,200,1e-6),None,9); print('ecc',round(cc,3),E.round(3).tolist())
    except Exception as e: print('ecc failed')
    yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32); X=(xx-x0)*E[0,0]+(yy-y0)*E[0,1]+E[0,2]; Y=(xx-x0)*E[1,0]+(yy-y0)*E[1,1]+E[1,2]; b2=cv2.remap(b,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); fl=d.calc(a,b2,None); fl=G(fl,9); fl=np.clip(fl,-14,14); X2=xx-x0+fl[...,0]; Y2=yy-y0+fl[...,1]; X3=cv2.remap(X,X2,Y2,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); Y3=cv2.remap(Y,X2,Y2,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    q=cv2.remap(w[y0:y1,x0:x1],X3,Y3,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); s=22; o=G(base[y0:y1,x0:x1],s)*(q+4)/(G(q,s)+4); m=np.zeros((y1-y0,x1-x0),np.float32); m[fe:-fe,fe:-fe]=1; m=G(m,fe/2)[...,None]; base[y0:y1,x0:x1]=base[y0:y1,x0:x1]*(1-m)+o.clip(0,255)*m
p7=lambda x,y:((x-20)*3,(y-508)*3); p8=lambda x,y:((x-500)*3,(y-508)*3)
go('c7',[p7(141,600),p7(312,599),p7(222,690)],[(312,600),(672,598),(492,770)],(140,440,860,850))
go('c8',[p8(609,592),p8(734,592),p8(671,617)],[(342,985),(636,985),(489,1040)],(200,830,800,1240))
Image.fromarray(base.clip(0,255).astype(np.uint8)).save('/tmp/dr/front_hd.png'); Image.fromarray(np.hstack([f,base]).clip(0,255).astype(np.uint8)[400:1300]).save('/tmp/ref/cu.jpg',quality=90)
