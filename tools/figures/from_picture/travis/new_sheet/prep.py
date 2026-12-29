"""Cut-outs by hand where the machine lost its way: black hair on black, white soles on white marble."""
import numpy as np,cv2; from PIL import Image
def P(p,ox,oy,k,dx=0,dy=0): return np.int32([((x-ox)/k+dx,(y-oy)/k+dy) for x,y in p])
hair=[(320,130),(270,150),(200,215),(150,310),(132,410),(140,500),(155,590),(135,720),(122,835),(165,815),(215,790),(560,790),(590,800),(650,840),(625,720),(612,610),(635,520),(638,420),(630,330),(590,230),(510,155),(450,135),(410,148),(360,128)]
hb=[(1160,112),(1100,130),(1030,190),(985,280),(973,380),(985,480),(1000,560),(975,660),(962,750),(1010,735),(1050,708),(1355,708),(1395,730),(1445,755),(1425,650),(1412,560),(1435,480),(1440,380),(1430,290),(1390,200),(1320,135),(1260,122),(1222,130)]
ld=[(130,1000),(150,1150),(148,1185),(170,1205),(300,1220),(430,1218),(415,1240),(345,1295),(328,1350),(345,1370),(430,1382),(600,1368),(830,1308),(840,1240),(900,1000)]
rd=[(1130,1000),(1165,1100),(1175,1240),(1167,1305),(1260,1335),(1400,1362),(1600,1375),(1670,1360),(1678,1310),(1640,1260),(1545,1222),(1700,1215),(1800,1208),(1838,1190),(1845,1150),(1780,1000)]
def load(n): return np.asarray(Image.open(n+'_a.png').convert('L')).copy()
def fill(a,p): m=np.zeros_like(a); cv2.fillPoly(m,[p],255,cv2.LINE_AA); return m
a=load('hback'); a=np.maximum(np.where(np.arange(a.shape[0])[:,None]<400,0,a),fill(a,P(hair,0,0,1.95))); hb_=a
b=load('back'); m=fill(b,P(hb,800,0,3.545,120)); b=np.maximum(np.where(np.arange(b.shape[0])[:,None]<200,0,b),m); u=np.asarray(Image.open('back_u.png').convert('L')); g=fill(b,np.int32([(326,372),(356,372),(356,545),(330,562)])); d=cv2.GaussianBlur(u,(5,5),0)<26; b[(g>0)&d]=0
def shoes(n,p,ox,k): a=load(n); f=fill(a,P(p,ox,1010,k,0,1090)); a[1090:]=np.minimum(a,f)[1090:]; f2=fill(a,P(p,ox,1010,k,0,1090)); lo=int(1090+(1240-1010)/k); a[lo:]=f2[lo:]; return a
o=dict(hback=hb_,back=b,left=shoes('left',ld,0,2.66),right=shoes('right',rd,1010,2.667))
for n in('front','hfront','hleft','hright'): o[n]=load(n)
o['hright'][:, :]=o['hright']; 
for n,a in o.items():
    l,c,s,_=cv2.connectedComponentsWithStats((a>90).astype(np.uint8)); a[c!=1+s[1:,4].argmax()]=0; Image.fromarray(a).save(n+'_a.png'); print(n,a.shape)
