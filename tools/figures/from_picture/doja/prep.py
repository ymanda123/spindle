"""Tail, cat ears and earrings come off the pictures (they go back on as real pieces); heads cut out at one scale. raw/ -> working pictures."""
import numpy as np,cv2; from PIL import Image
U={k:np.asarray(Image.open(f'raw/{k}_u.png').convert('RGB')).copy() for k in 'front back left right hshot'.split()}; A={k:np.asarray(Image.open(f'raw/{k}_a.png').convert('L')).copy() for k in U}
def poly(n,*ps):
    m=np.zeros(A[n].shape,np.uint8)
    for p in ps: cv2.fillPoly(m,[np.int32(p)],255,cv2.LINE_AA)
    return m
def cut(n,*ps): A[n]=np.minimum(A[n],255-poly(n,*ps))
def add(n,*ps): A[n]=np.maximum(A[n],poly(n,*ps))
cut('front',[(664,725),(668,745),(674,772),(680,790),(800,790),(800,650),(740,650)],[(395,60),(465,60),(465,92),(395,92)])
cut('left',[(570,500),(594,556),(607,580),(615,610),(613,640),(608,670),(850,850),(850,500)],[(150,30),(330,30),(330,56),(268,60),(245,62),(222,70),(196,84),(150,84)]); add('left',[(196,84),(222,70),(245,62),(268,60),(268,100),(196,100)])
cut('right',[(0,440),(232,535),(222,560),(219,600),(222,630),(232,680),(100,860),(0,860)],[(560,20),(560,63),(585,60),(612,64),(636,74),(655,86),(690,86),(690,20)]); add('right',[(560,63),(585,60),(612,64),(636,74),(655,86),(655,100),(560,100)])
# back: under the tail lies what the other side shows, mirrored
ax=446; u,a=U['back'],A['back']; H,W=a.shape; xs=(2*ax-np.arange(W)).clip(0,W-1); mu,ma=u[:,xs],a[:,xs]
tl=np.zeros((H,W),np.uint8); path=[(446,560),(448,600),(455,650),(470,700),(500,740),(545,768),(600,775),(650,755),(685,715),(700,670),(692,635),(680,628)]; cv2.polylines(tl,[np.int32(path)],False,255,50); tl[:556]=0; tl[(np.arange(H)[:,None]<600)&(np.abs(np.arange(W)[None]-446)<16)]=tl[(np.arange(H)[:,None]<600)&(np.abs(np.arange(W)[None]-446)<16)]
inside=cv2.inpaint(u,cv2.erode(tl,np.ones((3,3))),9,cv2.INPAINT_TELEA); t=cv2.GaussianBlur(tl,(0,0),2)[...,None]/255.
rs=(np.arange(W)[None]>ax).astype(float)[...,None]; src=mu*rs+inside*(1-rs); 
pw=np.array([(mu[620:700,520:600].mean((0,1))),(u[620:700,500:560].mean((0,1)))]); src=np.where(rs>0,src*(pw[1].mean()/pw[0].mean()),src)
src=src.mean(2,keepdims=True)*np.array([1.,.98,1.02]); U['back']=(u*(1-t)+src*t).clip(0,255).astype(np.uint8); an=np.where(tl>0,np.where(np.arange(W)[None]>ax,ma,a),a); A['back']=an.astype(np.uint8)
g=np.arange(W)[None]>ax; low=(np.arange(H)[:,None]>700)&(np.arange(H)[:,None]<800)&g&(tl>0); A['back'][low]=np.where(poly('back',[(469,722),(560,760),(622,792),(690,800),(690,760),(668,700),(640,640),(469,640)])[low]>0,255,0)
cut('back',[(640,640),(660,690),(676,725),(703,778),(716,790),(800,790),(800,560),(640,560)]); add('back',[(410,600),(482,600),(486,726),(462,716),(446,713),(430,716),(410,722)]); u=U['back']; pm=poly('back',[(452,690),(452,728),(485,728),(474,690)]); U['back']=cv2.inpaint(u,cv2.dilate(pm,np.ones((3,3))),5,cv2.INPAINT_TELEA)
# earrings off the cheeks and neck
for n,p in dict(left=[(257,203),(277,200),(279,236),(259,238)],right=[(550,206),(572,204),(570,232),(560,252),(552,250)]).items(): U[n]=cv2.inpaint(U[n],((poly(n,p)>90)*255).astype(np.uint8),6,cv2.INPAINT_TELEA)
# close-up: ears and earrings off, skull behind the ears by hand
E_=[(250,30),(250,350),(330,350),(345,300),(385,235),(440,178),(500,140),(548,118),(600,30)]
cut('hshot',E_,[(1060,30),(1060,350),(975,350),(960,300),(920,235),(865,178),(805,140),(757,118),(705,30)])
add('hshot',[(330,350),(345,300),(385,235),(440,178),(500,140),(548,118),(600,108),(700,108),(757,118),(805,140),(865,178),(920,235),(960,300),(975,350),(960,420),(350,420)])
cut('hshot',[(340,770),(375,770),(392,815),(425,815),(440,850),(490,1010),(470,1060),(200,1060),(200,770)],[(985,770),(945,775),(915,815),(890,850),(865,960),(885,1010),(1100,1010),(1100,770)],[(0,1000),(478,1010),(474,1150),(520,1230),(840,1230),(890,1150),(884,1000),(1332,1000),(1332,1500),(0,1500)])
add('hshot',[(500,1010),(870,970),(884,1080),(860,1230),(505,1230),(478,1100)])
# hair where the ears were
m=cv2.bitwise_and(poly('hshot',[(300,40),(300,400),(348,345),(385,260),(440,228),(520,180),(560,172),(780,172),(830,195),(880,245),(930,280),(960,400),(1040,400),(1040,40),(780,40),(790,130),(700,95),(600,95),(530,125),(520,40)]),A['hshot']); u=U['hshot']; d=((u.mean(2)<140)|(cv2.GaussianBlur(u,(0,0),9).mean(2)<150)).astype(np.uint8)*255; m=cv2.dilate(cv2.bitwise_and(m,d),np.ones((9,9)))
hs=u[215:330,560:760]; tile=np.tile(np.vstack([hs,hs[::-1]]),(8,8,1))[:u.shape[0],:u.shape[1]]; t=cv2.GaussianBlur(m,(0,0),4)[...,None]/255.; U['hshot']=(u*(1-t)+tile*.9*t).astype(np.uint8)
for k in U:
    l,c,s,_=cv2.connectedComponentsWithStats((A[k]>90).astype(np.uint8)); A[k][c!=1+s[1:,4].argmax()]=0
    if k!='hshot': Image.fromarray(U[k]).save(k+'_u.png'); Image.fromarray(A[k]).save(k+'_a.png')
# chains off the neck
v=cv2.cvtColor(U['hshot'],cv2.COLOR_RGB2HSV).astype(float); ch=(poly('hshot',[(440,985),(480,1000),(520,1060),(600,1120),(650,1132),(720,1115),(800,1050),(850,950),(930,950),(960,1500),(400,1500)])>0); b=cv2.GaussianBlur(U['hshot'],(0,0),14).astype(float); d=np.abs(U['hshot'].astype(float)-b).max(2)>13; mm=cv2.dilate((ch&(d|(v[...,1]<75))).astype(np.uint8)*255,np.ones((13,13))); U['hshot_chain']=None; clean=cv2.inpaint(U['hshot'],mm,9,cv2.INPAINT_TELEA); t=cv2.GaussianBlur(cv2.erode((ch*255).astype(np.uint8),np.ones((9,9))),(0,0),5)[...,None]/255.; sm=cv2.GaussianBlur(clean,(0,0),7); U['hshot']=(U['hshot']*(1-t)+(sm*.8+clean*.2)*t).astype(np.uint8); del U['hshot_chain']
# heads on one canvas: hair top at 100, chin at 1115
def head(n,k,x,top,chin,keep):
    s=1015/(chin-top); M=np.float32([[s,0,500-x*s],[0,s,100-top*s]]); u=cv2.warpAffine(U[k],M,(1000,1300),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); a=np.minimum(A[k],poly(k,keep)); a=cv2.warpAffine(a,M,(1000,1300),flags=cv2.INTER_CUBIC)
    if s>1.5: a=((cv2.GaussianBlur(a,(0,0),6).astype(float)-100)*5+128).clip(0,255).astype(np.uint8); b=cv2.GaussianBlur(u,(0,0),3); u=cv2.addWeighted(u,1.5,b,-.5,0)
    l,c,st,_=cv2.connectedComponentsWithStats((a>90).astype(np.uint8)); a=a.copy(); a[c!=1+st[1:,4].argmax()]=0; Image.fromarray(u).save(f'h{n}_u.png'); Image.fromarray(a).save(f'h{n}_a.png'); print(n,'scale',round(s,2),M.round(2).tolist())
head('front','hshot',652,105,1120,[(0,0),(1332,0),(1332,1500),(0,1500)])
head('left','left',250,59,271,[(100,0),(345,0),(345,190),(330,215),(322,228),(300,262),(276,300),(262,300),(215,280),(100,280)])
head('right','right',588,59,276,[(740,0),(480,0),(480,190),(510,215),(516,232),(538,266),(556,302),(576,302),(620,284),(740,284)])
head('back','back',446,70,284,[(330,40),(560,40),(560,240),(500,262),(392,262),(330,240)])
