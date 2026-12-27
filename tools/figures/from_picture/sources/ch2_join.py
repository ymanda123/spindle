import numpy as np,cv2
from PIL import Image
from rembg import remove,new_session
S=np.asarray(Image.open('ch2_j.png').convert('RGB')).astype(np.float32).copy(); f=np.asarray(Image.open('ch2_f4.png').resize((500,500),Image.LANCZOS)).astype(np.float32)
m=np.zeros((500,500),np.float32); cv2.ellipse(m,(247,262),(165,225),0,0,360,1,-1); m=cv2.GaussianBlur(m,(0,0),16)[...,None]; S[240:740,290:790]=S[240:740,290:790]*(1-m)+f*m
B=Image.open('old/charli_in.png'); bg=Image.new('RGBA',B.size,(150,155,160,255)); bg.alpha_composite(B); b=np.asarray(bg.convert('RGB').resize((2048,2048),Image.LANCZOS)).astype(np.float32).copy()
x0,y0=480,120; yy,xx=np.mgrid[0:1080,0:1080].astype(np.float32)
w=np.minimum.reduce([np.clip((1080-yy)/90,0,1)*0+np.clip((985-yy)/60,0,1),np.clip(xx/40,0,1),np.clip((1050-xx)/40,0,1)]); cam=np.clip((yy-855-(0-xx)*.0)/14,0,1)*np.clip((215-xx)/12,0,1); hand=np.clip(1-np.hypot((xx-790)/210,(yy-60)/150)*1.0,0,.15)/.15; arm=np.clip(((xx-850)*.55-(yy-140))/20,0,1)*np.clip((xx-850)/20,0,1); w=w*(1-cam)*(1-np.maximum(hand,arm)); w=cv2.GaussianBlur(w,(0,0),5)[...,None]
r=b[y0:y0+1080,x0:x0+1080]; b[y0:y0+1080,x0:x0+1080]=r*(1-w)+S*w; I=Image.fromarray(np.clip(b,0,255).astype(np.uint8))
o=remove(I,session=new_session('birefnet-portrait')); A=np.asarray(o).astype(float); al=np.clip((A[...,3]-120)/110,0,1); n,l,s,_=cv2.connectedComponentsWithStats((al>.5).astype(np.uint8)); al*=cv2.dilate((l==1+s[1:,4].argmax()).astype(np.uint8),np.ones((5,5))); o=Image.fromarray(np.dstack([np.clip(b,0,255),al*255]).astype(np.uint8)); q=o.resize((1024,1024),Image.LANCZOS); q.save('charli_in.png'); g=Image.new('RGBA',o.size,(40,70,60,255)); g.alpha_composite(o); g.convert('RGB').resize((1024,1024),3).save('/tmp/ref/c4.png')
