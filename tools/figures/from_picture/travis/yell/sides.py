H=W=1; import re; src=open('/tmp/y/yell.py').read(); import cv2,numpy as np; from scipy.interpolate import RBFInterpolator as RB
exec(src[src.index("def warp"):src.index("# 1 the jaw")])
K=732/960
def rot(p,P,t): t=np.radians(t); d=np.float64(p)-P; return P+np.array([d[0]*np.cos(t)+d[1]*np.sin(t),-d[0]*np.sin(t)+d[1]*np.cos(t)])
def side(n,sg,P,stay,jaw,up,corner,ups,los):
    f=cv2.imread(f'/tmp/tr/h{n}_u.png').astype(np.float32); H,W=f.shape[:2]; a=cv2.imread(f'/tmp/tr/h{n}_a.png',0); a=cv2.resize(a,(W,H)).astype(np.float32)
    s=[*map(list,stay)]; d=[*map(list,stay)]
    for x,y,t in jaw: s.append([x,y]); d.append(list(rot((x,y),P,sg*t)))
    for x,y,u,v in up: s.append([x,y]); d.append([u,v])
    d=np.array(d)*K; s=np.array(s)*K; o=warp(f,d,s,(H,W)); al=warp(a,d,s,(H,W)).clip(0,255)
    U=np.float64(ups); L=np.array([rot(p,P,sg*13) for p in los]); C=np.float64(corner)
    B=8; poly=np.r_[U,[C],L[::-1]]*K; m=np.zeros((H*4,W*4),np.uint8); fill=lambda pts,m_: cv2.fillPoly(m_,[np.int32(np.array(pts)*4)],255)
    lay=o.copy(); 
    def put(pts,c,bl=1.2):
        q=np.zeros((H*4,W*4),np.uint8); cv2.fillPoly(q,[np.int32(np.array(pts)*4)],255); q=cv2.GaussianBlur(cv2.resize(q,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255,(0,0),bl)[...,None]; return lay*(1-q)+np.float32(c)*q
    lay=put(poly,[22,18,44]); 
    tU=np.r_[U,(U+[0,14])[::-1]]*K; tL=np.r_[L,(L+[0,-12])[::-1]]*K; lay=put(tU,[120,140,152],.8); lay=put(tL,[100,120,132],.8)
    cv2.imwrite(f'{n}.png',lay.clip(0,255).astype(np.uint8)); cv2.imwrite(f'{n}_a.png',al.astype(np.uint8)); return cv2.resize(lay.clip(0,255).astype(np.uint8),(W*960//H,960))
l=side('left',1,(430,440),[(110,500),(140,545),(130,400),(170,350),(300,400),(300,480),(430,480),(520,470),(400,860),(380,800),(520,720),(600,600),(700,690),(400,100),(250,120),(600,300),(0,0),(0,900),(900,0),(900,950),(20,500),(20,300),(440,640),(250,460),(500,850)],
 [(160,640,13),(180,665,13),(195,705,13),(230,722,13),(290,714,11),(340,690,8),(250,660,10),(210,650,12),(120,720,13),(300,600,4)],[(150,600,146,592),(205,617,222,632),(130,580,126,574),(240,560,246,556)],(222,634),[(150,602),(170,604),(195,614)],[(160,626),(180,624),(200,626)])
r=side('right',-1,(600,450),[(945,500),(900,550),(930,400),(880,360),(750,400),(740,480),(600,480),(520,470),(640,860),(680,740),(520,720),(420,600),(340,690),(600,60),(780,100),(400,300),(0,0),(0,900),(1080,0),(1080,950),(1020,500),(1020,300),(640,640),(800,470),(560,850)],
 [(890,640,13),(870,665,13),(865,705,13),(820,743,12),(750,722,10),(705,700,5),(800,670,10),(850,650,12),(950,720,13),(750,600,4)],[(915,597,918,588),(848,608,832,624),(915,580,920,572),(810,560,804,556)],(832,626),[(912,598),(890,600),(862,606)],[(898,622),(878,620),(856,618)])
g=np.zeros((960,2100,3),np.uint8); g[:,:l.shape[1]]=l; g[:,1000:1000+r.shape[1]]=r; cv2.imwrite('/tmp/ref/b.jpg',g)
