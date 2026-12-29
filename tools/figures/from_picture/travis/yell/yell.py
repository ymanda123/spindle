import cv2,numpy as np,sys,os; from PIL import Image; from scipy.interpolate import RBFInterpolator as RB
sys.path.insert(0,'/tmp/tr'); P='PICTURE.jpeg'
if not os.path.exists('ph.png'):
    p=cv2.imread(P)[590:1010,280:690]; p=cv2.fastNlMeansDenoisingColored(p,None,13,24,5,17); p=cv2.bilateralFilter(p,7,22,4); cv2.imwrite('ph0.png',p)
    src=open('/tmp/tr/up.py').read().split("s=Image.open(")[0]; exec(src); x4(Image.open('ph0.png').convert('RGB')).save('ph.png')
ph=cv2.imread('ph.png').astype(np.float32); f=cv2.imread('/tmp/tr/hfront_u.png').astype(np.float32); H,W=f.shape[:2]; k=1.379
D=lambda a:np.float64(a).reshape(-1,2)*k; Q=lambda a:(np.c_[290+(np.float64(a).reshape(-1,2)[:,0]-966)*.4037,590+np.float64(a).reshape(-1,2)[:,1]*.4037]-[280,590])*4
def warp(img,dst,src,shape=(H,W),bv=None):
    g=np.stack(np.meshgrid(np.arange(0,shape[1]+8,8),np.arange(0,shape[0]+8,8)),-1); q=RB(dst,src,kernel='thin_plate_spline',smoothing=.5)(g.reshape(-1,2).astype(float)).reshape(g.shape).astype(np.float32); q=cv2.resize(q,None,fx=8,fy=8,interpolation=cv2.INTER_LINEAR); 
    yy,xx=np.mgrid[:shape[0],:shape[1]]; mx=cv2.remap(cv2.resize(q[::8,::8]*0+q[::8,::8],(g.shape[1],g.shape[0])),(xx/8).astype(np.float32),(yy/8).astype(np.float32),cv2.INTER_LINEAR); return cv2.remap(img,mx[...,0],mx[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
# 1 the jaw drops in the close-up: skin of chin and jaw line moves down over the neck
stay=[300,560,300,420,480,420,660,420,672,560,483,560,415,545,550,545,300,640,664,640,240,560,720,560,240,800,730,800,480,940,300,940,660,940,60,600,900,600,60,60,900,60,483,60, 210,700,770,700,410,925,560,925, 480,980,300,980,660,980,60,980,900,980,180,980,780,980, 483,470,420,500,545,500]
move=[[483,792,483,856],[400,765,405,830],[565,765,560,830],[335,705,345,752],[630,705,624,752],[483,712,483,800],[483,610,483,604],[400,650,370,690],[568,650,597,690]]
mv=np.float64(move); dst=np.r_[D(stay),mv[:,2:]*k]; src=np.r_[D(stay),mv[:,:2]*k]; a=warp(f,dst,src)
# 2 the mouth, cheeks and folds of the yell
pair=[1525,585,483,562, 1430,570,415,545, 1615,570,550,545, 1525,640,483,602, 1355,745,368,682, 1660,730,597,682, 1505,900,483,782, 1380,850,398,750, 1625,840,575,742, 1440,655,425,622, 1600,650,540,618, 1335,725,345,665, 1690,720,622,665, 1500,1000,483,850, 1165,800,318,700, 1720,860,634,742, 1290,560,340,540, 1690,540,622,540, 1290,935,372,806,1650,930,588,806]
pr=np.float64(pair).reshape(-1,4); b=warp(ph,pr[:,2:]*k,Q(pr[:,:2]))
m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.int32(D([306,512,345,518,400,515,440,492,483,474,525,492,570,515,625,515,662,508,660,640,646,735,606,806,545,843,483,852,420,843,360,806,322,735,308,640]))],255)
# tone first, then blended so that no edge shows
sk=(m>0); la,lb=[cv2.cvtColor((x/255).clip(0,1).astype(np.float32),cv2.COLOR_BGR2LAB) for x in(a,b)]; ring=m-cv2.erode(m,np.ones((41,41))); r=(ring>0)&sk
for c in range(3): md=np.median(lb[...,c][r]); s=.72 if c==0 else .85; t=np.median(la[...,c][r]); lb[...,c]=t+(lb[...,c]-md)*s
l0=lb[...,0]; lb[...,0]=np.where(l0<22,22-(22-l0)*.55,l0); lb[...,0]=np.where(l0>62,62+(l0-62)*1.35,lb[...,0]).clip(0,92)
b2=(cv2.cvtColor(lb,cv2.COLOR_LAB2BGR).clip(0,1)*255).astype(np.uint8); ys,xs=np.nonzero(m); ctr=(int((xs.min()+xs.max())//2),int((ys.min()+ys.max())//2)); o=cv2.seamlessClone(b2,a.clip(0,255).astype(np.uint8),m,ctr,cv2.NORMAL_CLONE)
# teeth white, no coloured gems (they are only a few pixels)
hsv=cv2.cvtColor(o,cv2.COLOR_BGR2HSV); g=((hsv[...,0]>60)&(hsv[...,0]<115)&(hsv[...,1]>40)&sk); g=cv2.GaussianBlur(cv2.dilate(g.astype(np.uint8),np.ones((9,9))).astype(np.float32),(0,0),3)[...,None]*sk[...,None]; lum=o.astype(np.float32).mean(2,keepdims=True); o=o*(1-g)+lum*np.float32([.86,1.,1.06])*g
cv2.imwrite('front.png',o); cv2.imwrite('/tmp/ref/a.jpg',np.hstack([cv2.resize(o.astype(np.uint8),(1000,1015)),cv2.resize(b2,(1000,1015))]))
