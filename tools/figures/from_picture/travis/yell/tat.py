"""Neck and face tattoos from the close pictures, as an ink layer on the head pictures (960-high coordinates)."""
import cv2,numpy as np,sys; from scipy.interpolate import RBFInterpolator as RB
U='PICTURE.jpeg'; A,B,C=[cv2.imread(U+n).astype(np.float32)/255 for n in('7a96bca1-IMG_0095.jpeg','45aaf64c-IMG_0131.jpeg','52f6a5af-IMG_0132.jpeg')]
def ink(im,r,ch,gain):
    im=cv2.bilateralFilter(im,9,.10,5); l=np.log(im@np.float32([.1,.6,.3])+.03); gy=np.log((im[...,0]+.02)/(im[...,2]+.02)); f=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
    bg=f(cv2.dilate(f(l,2),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(r|1,r|1))),r*.5); g0=f(cv2.erode(f(gy,2),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(r|1,r|1))),r*.5)
    return np.clip(gain*np.clip(bg-l-.08,0,1)+ch*np.clip(gy-g0-.10,0,1),0,1.1)
IA,IB,IC=ink(A,70,.5,.9),ink(B,34,.4,1.3),ink(C,110,.8,.35)
def lay(o,I,pairs,poly,soft=5,cap=.95,amp=1.,lo=40):
    H,W=o.shape[:2]; k=H/960; p=np.float64(pairs).reshape(-1,4); m=np.zeros(I.shape,np.uint8); [cv2.fillPoly(m,[np.int32(q).reshape(-1,2)],1) for q in poly]; v=I[m>0]; I=np.clip(I-np.percentile(v,lo),0,None)/max(np.percentile(v,93)-np.percentile(v,lo),.05)*.8; m=cv2.erode(m,np.ones((2*soft+1,)*2)); M=cv2.GaussianBlur(m.astype(np.float32),(0,0),soft)*(cv2.dilate(m,np.ones((5,5))))
    yy,xx=np.mgrid[:H:4,:W:4]; q=RB(p[:,2:],p[:,:2],kernel='thin_plate_spline',smoothing=2,degree=1)(np.c_[xx.ravel()/k,yy.ravel()/k]).reshape(*xx.shape,2).astype(np.float32); q=cv2.resize(q,(W,H)); r=cv2.remap(I*M,q[...,0],q[...,1],cv2.INTER_LINEAR,borderValue=0); r=cap*(1-np.exp(-r*amp/cap)); 
    lum=o.mean(2)/255; sk=np.clip((o[...,2]/(o[...,0]+6)-1.15)/.3,0,1)*np.clip((lum-.10)/.08,0,1); sk=cv2.GaussianBlur(sk.astype(np.float32),(0,0),1.5); d=(r*sk)[...,None]; g=o.mean(2,keepdims=True); o2=o*(1-.45*d)+g*np.float32([1.0,1.,.98])*.45*d; return o2*np.exp(-d*np.float32([.8,1.,1.15]))
if __name__=='__main__':
    D='/tmp/tr/'; src='/tmp/y/'
    L=cv2.imread(src+'left.png').astype(np.float32); R=cv2.imread(src+'right.png').astype(np.float32); K=cv2.imread('/tmp/tr_v2/hback_u.png').astype(np.float32); F=cv2.imread(src+'front.png').astype(np.float32)
    L=lay(L,IA,[685,610,440,530, 760,560,500,470, 700,680,455,590, 770,690,560,600, 720,800,485,700, 785,800,570,690, 700,860,455,770, 660,680,415,580],[[655,640,700,600,740,570,770,600,790,680,798,800,790,870,740,880,660,865,650,840,700,830,690,740,645,690]],amp=1.2,lo=30)
    L=lay(L,IA,[600,560,335,478, 600,632,335,528, 575,600,317,505, 625,600,353,505],[[570,552,630,552,632,640,570,640]],2,amp=1.2,lo=55)
    R=lay(R,IC,[850,571,600,530, 250,520,440,520, 200,640,415,610, 400,800,470,720, 520,560,510,540, 560,900,560,800, 640,960,600,860, 400,600,470,590],[[215,520,300,500,400,560,505,560,520,620,570,640,600,740,630,800,650,960,560,890,420,790,240,700,190,660]],8,amp=.9,lo=45)
    K=cv2.inpaint(K.astype(np.uint8),cv2.resize(cv2.fillPoly(np.zeros((960,936),np.uint8),[np.int32([[380,672],[530,672],[505,800],[415,800]])],255),K.shape[1::-1]),5,cv2.INPAINT_NS).astype(np.float32)
    K=lay(K,IB,[320,660,350,645, 480,640,450,640, 400,470,395,535, 340,480,350,535, 540,640,515,640, 640,700,600,650, 650,470,590,525, 560,480,510,530],[[335,470,490,470,490,700,320,670],[560,470,680,470,650,700,540,690]],4,amp=1.5,lo=45)
    def chain(o,pts,w,seed=0):
        k=o.shape[0]/960*4; big=cv2.resize(o,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC); P=np.float64(pts); t=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; u=np.arange(0,t[-1],w*.42); X=np.c_[np.interp(u,t,P[:,0]),np.interp(u,t,P[:,1])]; T=np.gradient(X,axis=0); ang=np.degrees(np.arctan2(T[:,1],T[:,0])); r=np.random.default_rng(seed)
        cv2.polylines(big,[np.int32(X*k)],False,(26,26,28),int(w*k*.95),cv2.LINE_AA)
        for i,(p,a) in enumerate(zip(X,ang)):
            c=tuple(np.int32(p*k)); ax=(int(w*.50*k),int(w*.27*k)); g=172+r.integers(-18,18); cv2.ellipse(big,c,ax,a+58,0,360,(60,62,64),-1,cv2.LINE_AA); cv2.ellipse(big,c,(int(ax[0]*.88),int(ax[1]*.80)),a+58,0,360,(g*1.0,g*1.0,g*.98),-1,cv2.LINE_AA); cv2.ellipse(big,c,(int(ax[0]*.42),int(ax[1]*.26)),a+58,0,360,(48,48,50),-1,cv2.LINE_AA)
            for _ in range(5): q=p+r.normal(size=2)*w*.16; cv2.circle(big,tuple(np.int32(q*k)),max(1,int(w*.045*k)),(235,238,240),-1,cv2.LINE_AA)
        return cv2.resize(big,o.shape[1::-1],interpolation=cv2.INTER_AREA)
    xs=np.linspace(228,684,30); K=chain(K,np.c_[xs,682+30*(1-((xs-456)/228)**2)],48)
    L=chain(L,[(706,672),(660,676),(610,706),(550,752),(492,806),(434,866),(388,920),(362,966)],46,1); R=chain(R,[(305,712),(355,700),(415,716),(470,765),(522,815),(582,875),(632,925),(668,970)],46,2)
    cv2.imwrite(src+'back_t.png',K.clip(0,255).astype(np.uint8)); G=[]
    for n,x in(('left',L),('right',R)): cv2.imwrite(src+n+'_t.png',x.clip(0,255).astype(np.uint8)); G.append(cv2.resize(x.clip(0,255).astype(np.uint8),(x.shape[1]*960//x.shape[0],960)))
    k=cv2.resize(K.astype(np.uint8),(K.shape[1]*960//K.shape[0],960))
    cv2.imwrite('/tmp/ref/a.jpg',np.hstack(G+[k]))
