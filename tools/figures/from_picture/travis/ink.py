"""Tattoos: lift the ink off the big jumping picture and lay it on the standing one, limb by limb."""
import numpy as np,cv2; from PIL import Image; from scipy.interpolate import RBFInterpolator as RB
J=np.asarray(Image.open('jump_u.png')).astype(np.float32)/255; lum=J@np.float32([.3,.6,.1]); L=np.log(lum+.03)
# ink = darker than the skin around it; the skin is the bright side of a wide neighbourhood
def ink(L,r):
    m=cv2.dilate(cv2.GaussianBlur(L,(0,0),r*.12),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(r)|1,)*2)); m=cv2.GaussianBlur(m,(0,0),r*.6); return np.clip(L-m,-2,0)
# only the drawing itself: thin lines and their fine shading, never one dark mass
L1=cv2.bilateralFilter(L,9,.12,5); I=ink(L1,15); I=np.minimum(I+.05,0); I=-.62*(1-np.exp(I/.42*1.25))
def lay(F,pairs,poly,sm=0,soft=10,cut=None):
    """F: ink on the standing picture (4x sheet pixels). pairs: jump x,y -> standing x,y."""
    a=np.float64(pairs).reshape(-1,4); f=RB(a[:,2:],a[:,:2],kernel='thin_plate_spline',smoothing=sm,degree=1); H,W=F.shape; K=2
    lo=a[:,2:].min(0)-40; hi=a[:,2:].max(0)+40; xs=np.arange(max(0,lo[0]),min(W/K,hi[0]),4); ys=np.arange(max(0,lo[1]),min(H/K,hi[1]),4); g=np.stack(np.meshgrid(xs,ys),-1); q=f(g.reshape(-1,2)).reshape(g.shape).astype(np.float32)
    x0,y0=int(xs[0]*K),int(ys[0]*K); q=cv2.resize(q,(len(xs)*4*K,len(ys)*4*K),interpolation=cv2.INTER_LINEAR); mx,my=(q[...,0]-165)*4,(q[...,1]-290)*4
    M=np.zeros(I.shape,np.float32)
    for p in poly: m=np.zeros(I.shape,np.uint8); cv2.fillPoly(m,[np.int32((np.float32(p).reshape(-1,2)-[165,290])*4)],1); M=np.maximum(M,cv2.GaussianBlur(cv2.erode(m,np.ones((9,9))).astype(np.float32),(0,0),soft*.6))
    r=cv2.remap(I*M,mx,my,cv2.INTER_AREA if 0 else cv2.INTER_LINEAR,borderValue=0); y1=min(H,y0+r.shape[0]); x1=min(W,x0+r.shape[1]); r=r[:y1-y0,:x1-x0]; F[y0:y1,x0:x1]=np.minimum(F[y0:y1,x0:x1],r)
box=lambda a,b,c,d:[a,b,c,b,c,d,a,d]
TORSO=[433,438,365,370, 384,540,296,499, 334,437,221,370, 388,450,293,382, 387,557,291,527, 478,545,396,520, 336,545,208,520, 480,400,408,330, 440,325,365,232, 345,335,232,240]
UPL=[520,340,470,275, 500,400,416,332, 612,440,482,456, 570,470,432,458, 545,385,476,360, 535,440,420,400, 455,350,392,262]
FOL=[620,455,482,475, 640,550,424,562, 610,550,385,560, 577,480,430,472, 632,500,462,522, 592,515,408,518]
HAL=[636,575,402,592, 625,625,335,650, 600,600,340,600, 650,605,385,645]
UPR=[225,378,137,452, 200,428,195,450, 290,338,150,290, 305,400,198,335, 262,366,143,360, 340,350,232,262]
FOR=[185,340,210,566, 220,340,180,570, 176,405,195,470, 222,385,142,480]

def own(a,r):     # the ink already in a picture, deepened
    l=np.log(a@np.float32([.3,.6,.1])+.03); l=cv2.GaussianBlur(l,(0,0),2.2); m=cv2.GaussianBlur(cv2.dilate(l,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(r|1,)*2)),(0,0),r*.5); return np.minimum(cv2.GaussianBlur(np.clip(l-m,-1,0),(0,0),1.)+.12,0)
GAIN=1.0
def finish(n,F,g_own,clean=.8):
    a=np.asarray(Image.open(n+'_u.png').convert('RGB').resize((F.shape[1],F.shape[0]),Image.LANCZOS)).astype(np.float32)/255; lf=a.mean(2); sk=np.clip((a[...,0]/(a[...,2]+.02)-1.12)/.2,0,1)*np.clip((lf-.07)/.07,0,1)*np.clip((.85-lf)/.1,0,1); sk=cv2.GaussianBlur(cv2.erode(sk,np.ones((3,3))),(0,0),1.5); yy=np.arange(F.shape[0])[:,None]; sk=sk*(yy>235*2)*(yy<700*2)
    # the sheet's own ink is a blurred stain on the arms: it is lifted to skin first, then the clean drawing goes on
    l=np.log(a@np.float32([.3,.6,.1])+.03); bl=cv2.GaussianBlur(l,(0,0),3); wide=cv2.GaussianBlur(np.where(sk>.5,bl,0),(0,0),38)/np.maximum(cv2.GaussianBlur((sk>.5).astype(np.float32),(0,0),38),.05); d=cv2.GaussianBlur(cv2.morphologyEx(bl,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(33,33))),(0,0),6)-bl; lift=np.clip(d,0,.8)*clean*sk
    sm=cv2.bilateralFilter(a,9,.07,6); a=a*(1-.6*sk[...,None])+sm*.6*sk[...,None]; tone=np.float32([.46,.31,.235]); g_=a.mean(2,keepdims=True); a=a*(1-.55*(np.clip(lift/.25,0,1))[...,None])+(g_*tone/tone.mean())*.55*np.clip(lift/.25,0,1)[...,None]; a=a*np.exp(lift)[...,None]
    o=a*np.exp((F*GAIN+own(a,40)*g_own)*sk)[...,None]**np.float32([1.06,1,.93]); o=(o*255).clip(0,255).astype(np.uint8); Image.fromarray(o).save(n+'_ink.png'); return o
if __name__=='__main__':
    size=lambda n:(lambda i:np.zeros((i.height*2,i.width*2),np.float32))(Image.open(n+'_u.png'))
    ARM=[[446,350,480,342,484,330,512,330,535,352,548,385,582,425,565,452,530,442,512,405,480,392,450,378]]; FO=[[578,470,585,446,612,448,634,500,640,550,612,550,582,500]]
    F=size('front'); lay(F,TORSO,[[352,425,372,415,402,418,406,465,380,490,355,482],box(408,366,452,416),[422,500,432,468,462,455,482,480,480,552,425,552],box(338,498,354,548),box(364,549,404,562)])
    lay(F,UPL,ARM); lay(F,FOL,FO); lay(F,UPR,[[222,412,222,380,262,362,290,350,318,352,330,386,300,392,262,408]]); lay(F,FOR,[box(197,346,222,404)]); f=finish('front',F,0,.55)
    F=size('left'); lay(F,[500,400,258,345,520,340,325,275,612,440,325,450,570,470,262,445,545,385,333,365,535,440,257,400,455,350,248,285],ARM); lay(F,[620,455,318,485,577,480,255,465,640,550,195,590,610,550,165,560],FO); l=finish('left',F,0)
    F=size('right'); lay(F,[500,400,222,345,520,340,160,275,612,440,158,450,570,470,218,445,545,385,146,365,535,440,222,400,455,350,232,285],ARM); lay(F,[620,455,163,490,577,480,222,465,640,550,282,610,610,550,312,580],FO); r=finish('right',F,0)
    b=finish('back',size('back'),.35,0); Image.fromarray(np.hstack([x[340:1400] for x in(f,l,r,b)])).save('/tmp/ref/ti.jpg')
