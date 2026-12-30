"""The glasses' tint and shadow over the eyes eased, so the eyes stay open at the size the app shows."""
import numpy as np,cv2; from PIL import Image
q=np.asarray(Image.open('hfront_u.png').convert('RGB')).astype(np.float32); H,W=q.shape[:2]; m=np.zeros((H,W),np.uint8)
for c in((310,620),(675,620)): cv2.ellipse(m,c,(135,85),0,0,360,255,-1)
m=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),22)[...,None]; lu=q.mean(2); skin=((q[...,0]>1.2*q[...,2])&(lu>55)).astype(np.float32); G=lambda a:cv2.GaussianBlur(a,(0,0),16); lo=G(lu*skin)/np.maximum(G(skin),.05); g=np.clip(148/np.maximum(lo,30),1,1.45)[...,None]; q=q*(1+(g-1)*m*.85); Image.fromarray(q.clip(0,255).astype(np.uint8)).save('hfront_u.png')
