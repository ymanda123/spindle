"""Sheet views -> working pictures: pole, flag and sunglasses come off (they go back on as real pieces), the legs the sheet cuts off are drawn in, heads at one scale."""
import numpy as np,cv2; from PIL import Image
U={k:np.asarray(Image.open(f'raw/{k}_u.png').convert('RGB')).copy() for k in 'front back left right hshot'.split()}; A={k:np.asarray(Image.open(f'raw/{k}_a.png').convert('L')).copy() for k in U}
def poly(n,*ps,shape=None):
    m=np.zeros(shape or A[n].shape,np.uint8)
    for p in ps: cv2.fillPoly(m,[np.int32(p)],255,cv2.LINE_AA)
    return m
def cut(n,*ps): A[n]=np.minimum(A[n],255-poly(n,*ps))
soft=lambda m,s=3:(cv2.GaussianBlur(m,(0,0),s)/255.)[...,None]
L_=lambda *p:[(x*1.3333,y*1.3333) for x,y in p]; R_=lambda *p:[((x-999)*1.3333,y*1.3333) for x,y in p]
# left: pole between hand and collar
cut('left',L_((205,682),(408,521),(414,530),(406,560),(219,694)),[(0,1000),(130,1010),(90,1100),(0,1150)])
# right: pole over the collar: the left view, mirrored, fills it
H,W=A['right'].shape; M=np.float32([[-1,0,1311],[0,1,0]]); mu=cv2.warpAffine(U['left'],M,(W,H),borderMode=cv2.BORDER_REPLICATE)
band=poly('right',R_((1355,405),(1380,405),(1660,632),(1660,672),(1355,447))); k=U['right'][620:1000,520:800][::1].mean((0,1))/mu[620:1000,520:800].mean((0,1)); t=soft(cv2.dilate(band,np.ones((5,5))),2); U['right']=(U['right']*(1-t)+(mu*1.0).clip(0,255)*t).astype(np.uint8)
cut('right',R_((1654,630),(1752,695),(1738,706),(1728,730),(1654,690)),R_((1862,785),(2000,880),(2000,960),(1840,800)),R_((1340,400),(1368,420),(1376,455),(1365,470),(1300,470)))
# back: flag side from the front picture mirrored (arm) and the other half of the back (torso); pole off
H,W=A['back'].shape; ax=678
pole=poly('back',[(300,50),(365,75),(620,255),(760,378),(900,495),(1012,592),(990,622),(890,540),(740,425),(600,318),(300,130)]); pd=cv2.dilate(pole,np.ones((13,13))); xs=np.arange(W)[None].repeat(H,0); ys=np.arange(H)[:,None].repeat(W,1)
b0=U['back'].copy(); d_=cv2.inpaint(b0,np.where((xs>745)&(ys>400),pd,0).astype(np.uint8),5,cv2.INPAINT_TELEA); gr=cv2.GaussianBlur(np.random.default_rng(1).normal(size=(H,W)).astype(np.float32),(0,0),2)[...,None]*8; body_=(soft(np.where((xs>745)&(ys>400),pd,0).astype(np.uint8),2)); near=cv2.GaussianBlur(d_,(0,0),12)*.9+gr; col=d_[520:560,760:800].mean((0,1)); U['back']=(b0*(1-body_)+(near*.35+(col+gr)*.65)*body_).clip(0,255).astype(np.uint8)
mir=cv2.warpAffine(b0,np.float32([[-1,0,2*675],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REPLICATE); t=soft(np.where((ys<396),pd,0).astype(np.uint8),2); U['back']=(U['back']*(1-t)+mir*t).astype(np.uint8)
ma=cv2.warpAffine(A['back'],np.float32([[-1,0,2*675],[0,1,0]]),(W,H)); A['back']=np.where((xs<640)&(ys<392),ma,A['back']).astype(np.uint8)
fm=cv2.warpAffine(U['front'],np.float32([[-1,0,1317],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REPLICATE); fa=cv2.warpAffine(A['front'],np.float32([[-1,0,1317],[0,1,0]]),(W,H))
bm=cv2.warpAffine(U['back'],np.float32([[-1,0,2*ax],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
flag=poly('back',[(300,60),(355,130),(648,396),(648,412),(470,715),(440,760),(345,905),(340,960),(300,960)])
xs=np.arange(W)[None].repeat(H,0); ys=np.arange(H)[:,None].repeat(W,1); arm=(soft(np.where(xs<478,255,0).astype(np.uint8),6)); src=fm*arm*.8+(bm*.95)*(1-arm)
m=cv2.dilate(flag,np.ones((7,7))); t=soft(m,2); u=U['back']*(1-t)+src*t; pin=cv2.dilate(pole,np.ones((9,9))); t=soft(np.where((xs<=630)&(ys>395),pin,0).astype(np.uint8),2); U['back']=(u*(1-t)+src*t).clip(0,255).astype(np.uint8)
a=A['back'].copy(); z=(cv2.dilate(flag|pole,np.ones((9,9)))>0)&(ys>395); a[z]=np.where(xs<700,fa,a)[z]; q_=(xs<430)&(ys<690)&(ys>420); a[q_]=fa[q_]; a[(ys<420)&(xs<520)]=0; A['back']=a
cut('back',[(895,490),(1004,585),(1000,602),(985,625),(900,552)],[(1060,655),(1076,640),(1250,760),(1250,830),(1056,690)]) ; A['back'][(xs>600)&(xs<740)&(ys>340)&(ys<420)]=255
# ---- glasses off: skin with a soft eye hollow
def eyes(n,ps,holl,s=14):
    print(n,poly(n,*ps).mean(),poly(n,*ps).shape,len(ps))
    g=poly(n,*ps); g=cv2.dilate(g,np.ones((25,25))); f=cv2.inpaint(cv2.resize(U[n],None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(cv2.resize(g,None,fx=.25,fy=.25)>20).astype(np.uint8),9,cv2.INPAINT_TELEA); f=cv2.GaussianBlur(cv2.resize(f,g.shape[::-1],interpolation=cv2.INTER_CUBIC),(0,0),s).astype(float)
    for (x,y,rx,ry,d) in holl:
        yy,xx=np.mgrid[:g.shape[0],:g.shape[1]]; q=((xx-x)/rx)**2+((yy-y)/ry)**2; f*=(1-d*np.exp(-q))[...,None]
    t=soft(g,3); U[n]=(U[n]*(1-t)+f*t).clip(0,255).astype(np.uint8)
eyes('hshot',[[(318,548),(400,535),(550,532),(600,532),(640,515),(760,492),(862,492),(905,545),(895,570),(850,560),(838,640),(800,680),(700,690),(640,650),(606,588),(560,590),(540,660),(500,705),(430,716),(370,695),(335,600)]],[(452,610,75,38,.38),(740,585,75,38,.38)])
eyes('left',[L_((287,262),(440,258),(450,285),(345,285),(342,330),(320,340),(305,318),(288,278))],[(425,385,45,32,.35)]); eyes('right',[R_((1700,262),(1545,258),(1535,285),(1640,285),(1645,328),(1665,338),(1685,315),(1700,278))],[(890,385,45,32,.35)])
cut('left',L_((280,255),(301,262),(300,305),(283,340),(270,330))); cut('right',R_((1710,255),(1688,262),(1690,305),(1703,335),(1720,330)))
# nape: what is left of the pole becomes dark hair, lower down skin
t=soft(cv2.dilate(poly('back',[(590,240),(640,262),(765,370),(765,395),(745,395),(690,345),(590,268)]),np.ones((9,9)))|cv2.dilate(poly('back',[(760,240),(712,262),(588,372),(588,395),(610,395),(660,345),(760,268)]),np.ones((9,9))),2); yy,xx=np.mgrid[:H,:U['back'].shape[1]]; rg=np.random.default_rng(4); n_=cv2.GaussianBlur(rg.normal(size=yy.shape).astype(np.float32),(0,0),1.2)[...,None]*14; w_=1/(1+np.exp(-(yy-352)/6.))[...,None]; U['back']=(U['back']*(1-t)+(np.array([26,21,20])*(1-w_)+np.array([92,58,42])*w_+n_)*t).clip(0,255).astype(np.uint8)
cut('back',[(560,345),(622,345),(632,392),(560,392)],[(790,345),(728,345),(718,392),(790,392)]) if 0 else None
# ---- whole figure: legs drawn
CH,CW=2260,1400; yy,xx=np.mgrid[:CH,:CW].astype(float); rng=np.random.default_rng(2); grain=cv2.GaussianBlur(rng.normal(size=(CH,CW)).astype(np.float32),(0,0),9)*9
def leg(C,cl,top,hem,x,w,y0,y1,side=0,crease=True):   # one trouser leg as a shaded column, x and w given at some heights
    X=np.interp(yy[:,0],y0,x)[:,None]; Wd=np.interp(yy[:,0],y0,w)[:,None]; q=(xx-X)/(Wd/2); on=(np.abs(q)<1)&(yy>top)&(yy<hem); l=44*np.sqrt(np.clip(1-q**2,0,1))+10; 
    if crease: l+=16*np.exp(-((q-.05)/.07)**2)
    fold=np.sin((yy+q*40)/19+np.sin(yy/47)*2)*6*np.exp(-((yy-(hem-60))/70)**2)+np.sin((yy-q*55)/23)*5*np.exp(-((yy-1640)/90)**2); l=l+fold+grain
    C[on]=(l[...,None]*np.array([1,.98,1.03]))[on]; cl[on]=255
def shoe(C,cl,pts,hl):
    m=np.zeros((CH,CW),np.uint8); cv2.fillPoly(m,[np.int32(pts)],255,cv2.LINE_AA); d=cv2.distanceTransform(m,cv2.DIST_L2,5); l=12+np.minimum(d,40)*.9+60*np.exp(-(((xx-hl[0])/hl[2])**2+((yy-hl[1])/hl[3])**2)); C[m>0]=l[m>0][:,None]; cl[m>0]=255
def paste(C,cl,n,s,dx,dy,y_max=None):
    Mx=np.float32([[s,0,dx],[0,s,dy]]); u=cv2.warpAffine(U[n],Mx,(CW,CH),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE); a=cv2.warpAffine(A[n],Mx,(CW,CH),flags=cv2.INTER_AREA)
    C*=.58
    if y_max: a[y_max:]=0
    a[a<100]=0; t=(a/255.)[...,None]; C[:]=C*(1-t)+u*t; cl[:]=np.maximum(cl,a)
def done(n,C,cl):
    l,c,s,_=cv2.connectedComponentsWithStats((cl>90).astype(np.uint8)); cl[c!=1+s[1:,4].argmax()]=0; Image.fromarray(C.clip(0,255).astype(np.uint8)).save(n+'_u.png'); Image.fromarray(cl).save(n+'_a.png')
Y=[1100,1250,1650,2120]
for n,dx,sg in(('front',63,1),('back',22,-1)):
    C=np.zeros((CH,CW,3)); cl=np.zeros((CH,CW),np.uint8); c=(714 if n=='front' else 682)
    for s_ in(-1,1):
        shoe(C,cl,[(c+s_*120-46,2110),(c+s_*120+46,2110),(c+s_*124+50,2165),(c+s_*130+44,2215),(c+s_*130,2226),(c+s_*130-44,2215),(c+s_*124-50,2165)] if n=='front' else [(c+s_*116-42,2100),(c+s_*116+42,2100),(c+s_*118+40,2200),(c+s_*118-40,2200)],(c+s_*128,2175,16,18))
        leg(C,cl,1120,2130,[c+s_*98,c+s_*98,c+s_*108,c+s_*120],[196,190,152,112],Y,None,crease=n=='front')
    paste(C,cl,n,1,dx,0); done(n,C,cl)
K=1/1.83
for n,sg in(('left',-1),('right',1)):       # sg: which way he faces in the picture
    C=np.zeros((CH,CW,3)); cl=np.zeros((CH,CW),np.uint8); c=700; 
    sx=lambda v:c+sg*v
    shoe(C,cl,[(sx(-62),2100),(sx(60),2105),(sx(110),2150),(sx(190),2185),(sx(205),2212),(sx(190),2224),(sx(-62),2224),(sx(-74),2180)],(sx(140),2178,30,12))
    leg(C,cl,1120,2130,[sx(0),sx(0),sx(6),sx(0)],[255,240,178,140],Y,None,crease=False)
    # jacket skirt and hanging sleeve
    yj=[700,800,900,1020,1145]; X=np.interp(yy[:,0],yj,[sx(-6),sx(-2),sx(0),sx(-2),sx(-2)])[:,None]; Wd=np.interp(yy[:,0],yj,[300,272,262,290,306])[:,None]; q=(xx-X)/(Wd/2); on=(np.abs(q)<1)&(yy>700)&(yy<1145); l=42*np.sqrt(np.clip(1-q**2,0,1))+14+grain; C[on]=(l[...,None]*np.array([1,.99,1.04]))[on]; cl[on]=255
    if n=='left':
        X=np.interp(yy[:,0],[700,850,1060],[sx(-52),sx(-44),sx(0)])[:,None]; Wd=np.interp(yy[:,0],[700,850,1060],[150,128,100])[:,None]; q=(xx-X)/(Wd/2); on=(np.abs(q)<1)&(yy>700)&(yy<1062); l=58*np.sqrt(np.clip(1-q**2,0,1))+10+grain+np.sin((yy+q*50)/20)*4; C[on]=(l[...,None]*np.array([1,.99,1.04]))[on]
        on=(np.abs(q)<.96)&(yy>=1056)&(yy<1070); C[on]=215
        h=np.zeros((CH,CW),np.uint8); cv2.fillPoly(h,[np.int32([(sx(-44),1068),(sx(44),1068),(sx(56),1110),(sx(52),1160),(sx(36),1212),(sx(8),1222),(sx(-22),1200),(sx(-40),1140)])],255); d=cv2.distanceTransform(h,cv2.DIST_L2,5); C[h>0]=(np.minimum(d,30)/30*.5+.5)[h>0][:,None]*np.array([150,98,72])
    paste(C,cl,n,K,c-(660 if n=='left' else 651)*K,54,54+int(1235*K)); done(n,C,cl)
# ---- heads on one canvas: hair top at 100, chin at 1000
def head(n,k,rot,top,chin,cx,keep):
    M=cv2.getRotationMatrix2D((620,560),rot,1.); s=900/(chin-top); M=np.float32([[s,0,500-cx*s],[0,s,100-top*s]])@np.vstack([M,[0,0,1]]); M=M.astype(np.float32); a=np.minimum(A[k],poly(k,keep)); u=cv2.warpAffine(U[k],M,(1000,1300),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); a=cv2.warpAffine(a,M,(1000,1300),flags=cv2.INTER_CUBIC)
    l,c,st,_=cv2.connectedComponentsWithStats((a>90).astype(np.uint8)); a=a.copy(); a[c!=1+st[1:,4].argmax()]=0; Image.fromarray(u).save(f'h{n}_u.png'); Image.fromarray(a).save(f'h{n}_a.png'); print(n,round(s,3),M.round(3).tolist())
head('front','hshot',-6,48,1080,625,[(0,0),(1292,0),(1292,900),(880,930),(850,985),(780,1085),(625,1180),(540,1120),(455,1000),(440,960),(0,900)])
head('left','left',0,65,655,640,[(0,0),(1324,0),(1324,560),(790,560),(775,585),(660,640),(560,705),(0,705)])
head('right','right',0,65,655,672,[(1328,0),(0,0),(0,545),(520,545),(536,585),(651,640),(751,705),(1328,705)])
head('back','back',0,100,432,675,[(500,60),(860,60),(860,390),(740,392),(640,392),(500,390)])
