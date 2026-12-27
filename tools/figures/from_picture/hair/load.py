import numpy as np,struct,io,cv2
from PIL import Image
def load(f):
    b=open(f,'rb').read(); _,n,m,big=struct.unpack('<4sIII',b[:16]); at=16
    def take(t,k):
        nonlocal at
        a=np.frombuffer(b,t,k,at); at+=(a.nbytes+3)&~3; return a
    V=take('<i2',n*3).reshape(-1,3)*1e-4; N=take('i1',n*4).reshape(-1,4)/127.; uv=take('<u2',n*2).reshape(-1,2)/65535.; ao=take('u1',n)/255.; F=take('<u4' if big else '<u2',m).reshape(-1,3).astype(int)
    return V,N[:,:3],N[:,3],uv,ao,F,np.asarray(Image.open(io.BytesIO(b[at:])).convert('RGB'))
def samp(im,uv):
    h,w=im.shape[:2]; x=np.clip(uv[:,0]*w-.5,0,w-1.001); y=np.clip(uv[:,1]*h-.5,0,h-1.001); i=x.astype(int); j=y.astype(int); u=(x-i)[:,None]; v=(y-j)[:,None]; I=im.reshape(h,w,-1)
    return ((I[j,i]*(1-u)+I[j,i+1]*u)*(1-v)+(I[j+1,i]*(1-u)+I[j+1,i+1]*u)*v).astype(np.float32)
def lab(c): return cv2.cvtColor((np.asarray(c,np.float32)/255)[None],cv2.COLOR_RGB2LAB)[0]
def rgb(l): return np.clip(cv2.cvtColor(np.asarray(l,np.float32)[None],cv2.COLOR_LAB2RGB)[0],0,1)*255
