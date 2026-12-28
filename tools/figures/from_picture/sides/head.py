"""Where the head shot sits on the front view: a start by hand, then fitted."""
import cv2,numpy as np
from fit import lit,mask
a=lit('front').astype(np.float32)*(mask('front')/255.).astype(np.float32); b=(cv2.imread('head_u.png',0)/255.)**.55*(cv2.imread('head_a.png',0)/255.); b=b.astype(np.float32); H,W=b.shape
hp=lambda x:x-cv2.GaussianBlur(x,(0,0),14)*.7
A=np.float32([[3.40,0,662-470*3.40],[0,3.61,44-45*3.61]]); O=np.float32([320,30]); A[:,2]+=A[:,:2]@O
b2=cv2.GaussianBlur(b,(0,0),1.6); c,A=cv2.findTransformECC(hp(a)[30:375,320:620],hp(b2),A,cv2.MOTION_AFFINE,(3,200,1e-6)); A[:,2]-=A[:,:2]@O; print('match',round(c,3),A.round(3).tolist())
w=cv2.warpAffine(b2,A,(960,960),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
q=lambda x:np.clip((hp(x))*300+90,0,255).astype(np.uint8); d=cv2.DISOpticalFlow_create(2); d.setVariationalRefinementAlpha(60); d.setFinestScale(2); f=d.calc(q(a),q(w),None); f=cv2.GaussianBlur(f,(0,0),7); f=np.clip(f,-14,14); yy,xx=np.mgrid[:960,:960].astype(np.float32); X=xx+f[...,0]; Y=yy+f[...,1]; mx=A[0,0]*X+A[0,1]*Y+A[0,2]; my=A[1,0]*X+A[1,1]*Y+A[1,2]
w2=cv2.remap(b,mx,my,cv2.INTER_AREA); np.savez('head.npz',mx=mx,my=my); o=(slice(20,420),slice(270,670)); cv2.imwrite('head.jpg',(np.hstack([x[o] for x in(a,w2,np.abs(a-w2)*2,(a+w2)/2)]).clip(0,1)*255).astype(np.uint8))
