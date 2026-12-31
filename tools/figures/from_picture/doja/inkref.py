"""Tattoos off the photos: each arm laid out straight (length down, across = seen width), skin light divided out, only ink left (0 clear .. 1 black)."""
import numpy as np,cv2; from PIL import Image
U='/mnt/user-data/uploads/'; I=lambda n:np.asarray(Image.open(U+n).convert('RGB')).astype(np.float32)/255
B1=I('b003b5bf-IMG_3224.jpeg'); B2=I('6f5b1e01-IMG_3225.jpeg'); A3=I('5fbc9431-IMG_3226.jpeg'); H4=I('e2f7cf99-IMG_3227.jpeg')
def ink(im,mask,sg,g=1.,lo=.05,hi=.42):
    m=mask.astype(np.float32); l=im.mean(2)
    b=cv2.GaussianBlur(l*m,(0,0),sg)/np.maximum(cv2.GaussianBlur(m,(0,0),sg),1e-3)
    for _ in range(4): w=m*np.clip((l/np.maximum(b,.01)-.80)/.12,0,1)+1e-4*m; b=cv2.GaussianBlur(l*w,(0,0),sg)/np.maximum(cv2.GaussianBlur(w,(0,0),sg),1e-6)
    k=1-l/np.maximum(b,.01); return np.clip((k-lo)/(hi-lo),0,1)**g*cv2.erode(mask.astype(np.uint8),np.ones((5,5)))
def pmask(im,p): m=np.zeros(im.shape[:2],np.uint8); cv2.fillPoly(m,[np.int32(p)],1); return m
def strip(im,k,L,R,n=700,w=400):   # L,R: left and right outline of the limb, top to bottom
    f=lambda P:(lambda P:np.stack([np.interp(np.linspace(0,1,n),np.linspace(0,1,len(P)),P[:,i]) for i in(0,1)],1))(np.array(P,float)); l,r=f(L),f(R); t=np.linspace(0,1,w)[None,:,None]; q=(l[:,None]*(1-t)+r[:,None]*t).astype(np.float32); return cv2.remap(k.astype(np.float32),q[...,0],q[...,1],cv2.INTER_AREA if 0 else cv2.INTER_LINEAR)
# back: whole piece and the neck letter
bk=pmask(B2,[(480,190),(700,190),(722,340),(760,395),(900,470),(1010,500),(1060,600),(1075,800),(960,790),(940,860),(760,884),(660,850),(552,850),(480,892),(290,880),(262,800),(125,800),(130,600),(180,500),(300,470),(430,395),(470,340)])
k=ink(B2,bk,26,1.,.07,.40)
ch=pmask(B2,[(440,318),(590,318),(750,318),(760,400),(720,372),(600,372),(470,372),(440,410)]); np.save('ref/back.npy',k); nk=k.copy(); np.save('ref/back_chain.npy',ch)
k1=ink(B1,pmask(B1,[(330,190),(420,190),(470,240),(720,360),(715,560),(640,700),(520,800),(200,800),(90,700),(5,560),(5,380),(250,240)]),18,1.,.06,.40); np.save('ref/bat.npy',k1)
# upper arms from behind
la=ink(B2,pmask(B2,[(120,560),(200,520),(250,760),(300,890),(318,1290),(300,1480),(118,1480)]),24); ra=ink(B2,pmask(B2,[(950,540),(1050,570),(1080,800),(1110,1250),(1110,1480),(950,1480),(900,1130),(895,890),(950,760)]),24)
np.save('ref/Lback.npy',strip(B2,la,[(120,560),(118,800),(133,1150),(125,1300)],[(225,640),(262,800),(318,1100),(318,1300)]))
np.save('ref/Rback.npy',strip(B2,ra,[(960,640),(930,800),(897,1100),(912,1300)],[(1060,560),(1078,800),(1085,1150),(1108,1300)]))
# left arm from the front: devil on the upper arm, creature on the forearm
a=ink(A3,pmask(A3,[(290,250),(460,20),(560,240),(650,360),(728,640),(690,690),(560,770),(420,850),(265,940),(200,880),(190,850),(330,740),(490,580),(480,540),(400,400)]),30,1.,.10,.45)
np.save('ref/Lup.npy',strip(A3,a,[(330,290),(400,400),(470,510),(492,580)],[(545,180),(610,300),(680,440),(722,600)])); np.save('ref/Lfore.npy',strip(A3,a,[(492,580),(380,690),(280,780),(190,850)],[(725,640),(560,770),(420,850),(262,940)]))
b=ink(H4,pmask(H4,[(0,400),(120,350),(330,520),(240,640),(230,720),(180,690),(60,600),(0,560)]),26,1.,.12,.5); np.save('ref/Rfore.npy',strip(H4,b,[(130,370),(200,425),(290,500),(320,525)],[(0,540),(60,610),(160,690),(215,735)]))
T=lambda n,h=560:(lambda q:np.pad(cv2.resize(q,(int(q.shape[1]*h/q.shape[0]),h),interpolation=cv2.INTER_AREA),((0,0),(0,8)),constant_values=.5))(np.load(f'ref/{n}.npy').astype(np.float32))
Image.fromarray(((1-np.hstack([T(n) for n in 'back bat Lback Rback Lup Lfore Rfore'.split()]))*255).astype(np.uint8)).save('/tmp/ref/ink.png')
# only the tattoos stay, shade at the edges goes
K=dict(Lup=(1231,[[(1300,165),(1385,75),(1447,65),(1449,370),(1320,370),(1295,200)]]),Lfore=(1488,[[(1555,80),(1610,35),(1680,35),(1735,130),(1735,350),(1625,350),(1625,295),(1690,220),(1600,180)],[(1525,300),(1600,300),(1620,385),(1540,437),(1525,437)]]),Rfore=(1744,[[(1752,0),(1905,0),(1912,110),(1895,260),(1870,385),(1810,385),(1795,180),(1750,165)]]),Lback=(719,[[(719,0),(930,0),(925,150),(965,160),(965,345),(790,365),(785,310),(722,310),(722,160)]]),Rback=(975,[[(1010,0),(1220,0),(1222,150),(1205,160),(1205,280),(1160,290),(1150,370),(985,370),(985,285),(1035,160),(1010,140)]]))
for n,(o,ps) in K.items():
    q=np.load(f'ref/{n}.npy'); m=np.zeros(q.shape,np.uint8)
    for p in ps: cv2.fillPoly(m,[np.int32([((x-o)*1.6,y*1.6) for x,y in p])],1)
    q=q*cv2.GaussianBlur(m.astype(np.float32),(0,0),3)
    if n=='Rfore': cv2.GaussianBlur(q,(0,0),1); q[355:420,130:165]*=.25   # kept plain there
    np.save(f'ref/{n}.npy',q.astype(np.float32))
q=np.load('ref/back.npy'); q[np.load('ref/back_chain.npy')>0]=0; np.save('ref/back.npy',q)
