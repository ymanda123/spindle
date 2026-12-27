# Hand changes to the game figure's drawing: brows, eyes, nose, lips, jaw and curls. Works on the 1080 crop (240,60)-(780,600).
import numpy as np,cv2
from PIL import Image
im=cv2.imread('/tmp/ref/cf.png').astype(np.float32); S=1080; yy,xx=np.mgrid[0:S,0:S].astype(np.float32)
def bump(cx,cy,rx,ry): return np.exp(-(((xx-cx)/rx)**2+((yy-cy)/ry)**2))
# shape first: move pixels (dx,dy = where to look)
mx,my=xx.copy(),yy.copy()
for cx,cy in((455,443),(620,443)): w=np.clip(1.6-np.hypot((xx-cx)/62,(yy-cy)/40),0,1)**1*1.0; my+=w*(yy-cy)*.28; mx+=w*(xx-cx)*.06   # less wide open
w=bump(527,540,60,42); mx-=w*(xx-527)*.16; my-=w*10                         # longer nose, rounder tip
w=bump(531,612,85,34); mx-=w*(xx-531)*.10; my-=w*((yy-612)*.20+7)           # fuller lips, a little lower
for s,cx in((1,425),(-1,650)): mx+=s*bump(cx,610,60,85)*15                  # softer, wider jaw
my-=bump(545,700,110,46)*13                                                # longer chin
im=cv2.remap(im,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
# old brows and heavy lashes out
m=np.zeros((S,S),np.uint8)
cv2.polylines(m,[np.int32([(392,372),(425,376),(462,392),(494,414)])],0,255,44); cv2.polylines(m,[np.int32([(690,378),(650,374),(600,390),(556,414)])],0,255,44)
u8=np.clip(im,0,255).astype(np.uint8); u8=cv2.inpaint(u8,m,9,cv2.INPAINT_TELEA); s=cv2.GaussianBlur(u8,(0,0),7); a=cv2.GaussianBlur(m,(0,0),4)[...,None]/255.; im=u8*(1-a)+s*a
# straight, thick brows, low over the eyes, drawn hair by hair
rg=np.random.default_rng(3); lay=np.zeros((S,S),np.float32)
def brow(P,out):
    P=np.float32(P); t=np.linspace(0,1,len(P))
    for k in range(420):
        q=rg.random(); c=np.array([np.interp(q,t,P[:,0]),np.interp(q,t,P[:,1])]); h=np.interp(q,[0,.12,.55,1],[6,10,8,2]); y=rg.uniform(-1,1)*h; L=rg.uniform(13,22); a=out*(.95-.75*q)*(-1 if out>0 else 1); d=np.array([out*np.cos(.75-.7*q),-np.sin(.75-.7*q)*(1 if y>-h*.3 else -.2)]); p=c+[0,y]; z=np.zeros_like(lay); 
        cv2.line(lay,tuple(np.int32((p)*8)),tuple(np.int32((p+d*L*.7)*8)),1.,2,cv2.LINE_AA,3)
brow([(490,411),(465,404),(435,397),(410,396),(390,403)],-1); brow([(562,410),(590,403),(630,395),(664,394),(690,402)],1)
a=np.clip(cv2.GaussianBlur(lay,(0,0),3.2)*1.05,0,.93)[...,None]; im=im*(1-a)+np.float32([22,26,34])*a
# skin: warmer olive, no blush
sk=cv2.cvtColor(np.clip(im,0,255).astype(np.uint8),cv2.COLOR_BGR2LAB).astype(np.float32); fm=np.clip(1.25-np.hypot((xx-538)/165,(yy-480)/225),0,.25)*4; g=fm*np.clip((sk[...,0]-95)/40,0,1); lips=np.clip(1.2-np.hypot((xx-531)/66,(yy-618)/36),0,.2)*5
sk[...,1]-=g*(1-lips)*np.clip(sk[...,1]-139,0,30)*.65; sk[...,2]+=g*(1-lips)*4; sk[...,1]-=lips*np.clip(sk[...,1]-146,0,60)*.55; sk[...,2]+=lips*4; sk[...,0]-=lips*4
# two small moles
for x,y,r in((448,560,3.4),(640,585,2.6)): sk[...,0]-=34*np.exp(-((xx-x)**2+(yy-y)**2)/r**2)
# blonde: paler
L0=sk[...,0]; yel=np.clip((sk[...,2]-146)/16,0,1)*(1-np.clip(fm*2,0,1)); sk[...,2]-=yel*(sk[...,2]-128)*.38; sk[...,0]+=yel*22; sk[...,1]+=yel*2
im=cv2.cvtColor(np.clip(sk,0,255).astype(np.uint8),cv2.COLOR_LAB2BGR).astype(np.float32)
top=np.clip((330-yy)/60,0,1)*np.clip((im.mean(-1)-30)/20,0,1)*np.clip((np.hypot((xx-540)/230,(yy-480)/215)-.98)/.05,0,1)*np.clip(1.9-np.hypot((xx-560)/340,(yy-330)/270)-.75,0,.1)*0
im=im*(1-top[...,None]*.72)
cv2.imwrite('ch2_face.png',np.clip(im,0,255).astype(np.uint8))
# loose curls over the hair, dark to the shoulder and blonde below
def curl(x,y,x2,y2,amp,turn,w):
    n=90; t=np.linspace(0,1,n); ph=rg.uniform(0,6.28); d=np.array([x2-x,y2-y]); l=np.hypot(*d); nx,ny=-d[1]/l,d[0]/l; env=np.clip(t*5,0,1)*(.55+.6*t); o=np.sin(t*turn*6.28+ph)*amp*env; v=np.cos(t*turn*6.28+ph)*amp*.55*env
    X=x+d[0]*t+nx*o+d[0]/l*v; Y=y+d[1]*t+ny*o+d[1]/l*v; sh=.5+.5*np.cos(t*turn*6.28+ph)
    for i in range(n-1):
        f=np.clip((Y[i]-690)/130,0,1)*np.clip((y2-690)/90,0,1); lo=np.float32([12,12,16])*(1-f)+np.float32([74,104,136])*f; hi=np.float32([62,58,62])*(1-f)+np.float32([176,206,226])*f; c=lo+(hi-lo)*sh[i]**2*b0; ww=max(1,w*(1-.65*t[i]**2)*min(1,.15+t[i]*4)); cv2.line(im,(int(X[i]*8),int(Y[i]*8)),(int(X[i+1]*8),int(Y[i+1]*8)),tuple(float(q) for q in c),int(round(ww)),cv2.LINE_AA,3)
im=np.ascontiguousarray(np.clip(im,0,255).astype(np.uint8))
for k in range(300):
    b0=rg.uniform(.35,1); s=rg.choice([-1,1]); q=rg.random(); 
    if s<0: x=rg.uniform(300,470)-q*60; y=rg.uniform(110,330)+q*160; x2=rg.uniform(110,372); lim=355-55*(y>600)
    else: x=rg.uniform(610,790)+q*60; y=rg.uniform(130,340)+q*160; x2=rg.uniform(745,985)
    y2=rg.uniform(640,960); 
    if s<0: x=min(x,392-np.clip((y-300)/6,0,25)) if y>270 else x
    else: x=max(x,712+np.clip((y-300)/8,0,25)) if y>270 else x
    curl(x,y,x2,y2,rg.uniform(14,28),rg.uniform(1.8,3.4),rg.uniform(4,10))
cv2.imwrite('/tmp/ref/x.png',im)
