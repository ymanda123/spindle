"""Repaint the straight-on portrait: even light, open eyes with liner, level soft brows, clean far cheek, fuller lips."""
from portrait import *; from scipy import ndimage as nd
from scipy.interpolate import PchipInterpolator as PC
q=.7222*2; X0=lambda x:(640+(np.asarray(x,float)-640)*.7222)*2; Y0=lambda y:(640+(np.asarray(y,float)-640)*.7222-141)*2   # sketch coordinates to portrait pixels
MID=737.; EY=530.; EX=342.   # middle of the face, eye height, how far each eye sits from the middle
blur=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
def fill(im,m,s=8):
    """smooth skin through a masked patch"""
    a=cv2.resize(im,None,fx=1/s,fy=1/s,interpolation=cv2.INTER_AREA); k=cv2.resize(m.astype(np.float32),None,fx=1/s,fy=1/s,interpolation=cv2.INTER_AREA)>.02; o=a.copy()
    ix=nd.distance_transform_edt(k,return_distances=False,return_indices=True); o=a[ix[0],ix[1]]
    for sg in(24,12,6,3,1.5):
        for _ in range(60): b=blur(o,sg); o=np.where(k[...,None],b,a)
    return cv2.resize(o,(im.shape[1],im.shape[0]),interpolation=cv2.INTER_CUBIC)
def layer(): return np.zeros((S,S),np.float32)
def poly(p,soft=1.2):
    m=layer(); cv2.fillPoly(m,[np.int32(np.round(np.asarray(p)*16))],1.,cv2.LINE_AA,4); return blur(m,soft) if soft else m
def ribbon(xs,ys,ws,side,soft=1.2,n=160):
    t=np.linspace(0,1,len(xs)); u=np.linspace(0,1,n); f=lambda a:PC(t,a)(u); x,y,w=f(xs),f(ys),f(ws); dx,dy=np.gradient(x),np.gradient(y); l=np.hypot(dx,dy)+1e-6; nx,ny=-dy/l,dx/l
    a=np.c_[x+nx*w/2,y+ny*w/2]; b=np.c_[x-nx*w/2,y-ny*w/2]; p=np.vstack([a,b[::-1]]); return poly(put(p,side),soft)
EK=1.14
def put(p,side): p=np.asarray(p,float)*EK; return np.c_[X0(MID+side*(EX+p[:,0])),Y0(EY+p[:,1])]
def over(im,m,c): c=np.asarray(c,np.float32); return im*(1-m[...,None])+c*m[...,None]
def mul(im,m,c): return im*(1-m[...,None]*(1-np.asarray(c,np.float32)))
def ell(cx,cy,rx,ry,soft): yy,xx=np.mgrid[0:S,0:S]; return np.clip((1-np.hypot((xx-X0(cx))/(rx*q),(yy-Y0(cy))/(ry*q)))/soft,0,1).astype(np.float32)
def eye(im,side,R):
    up=PC([-142,-95,-40,15,75,120,152],[30,-2,-31,-43,-38,-22,-4]); lo=PC([-142,-100,-40,20,80,125,152],[30,38,45,46,36,17,-4]); xs=np.linspace(-142,152,120); yy,xx=np.mgrid[0:S,0:S]
    # lid, crease and the soft brown shadow
    im=mul(im,ribbon([-150,-70,20,110,190],[-10,-66,-88,-74,-42],[30,58,62,54,16],side,14),(.60,.50,.47)); im=mul(im,ribbon([-120,-55,20,95,165],[-58,-96,-110,-94,-58],[5,9,10,9,4],side,4.5),(.52,.42,.40)); im=mul(im,ribbon([-168,-160,-150],[-70,-20,35],[24,34,18],side,16),(.70,.62,.60))
    im=mul(im,ribbon([-100,-10,80,150],[62,72,60,22],[10,16,16,8],side,9),(.72,.63,.62))
    op=poly(put(np.vstack([np.c_[xs,up(xs)],np.c_[xs[::-1],lo(xs[::-1])]]),side),1.6); e=np.zeros_like(im); e[:]=(206,188,180)
    bx,by=X0(MID+side*(EX-2)),Y0(EY-6); e*=(1-.42*np.clip((np.abs((xx-bx)/(150*q))),0,1)**2.2)[...,None]   # the ball rounds away
    r=np.hypot(xx-bx,yy-by)/q/EK; an=np.arctan2(yy-by,xx-bx); ir=np.clip((69-r)/5,0,1).astype(np.float32); fib=.5+.5*np.sin(an*41+3*np.sin(an*7))*np.sin(an*23+1); dn=np.clip((yy-by)/(66*q),-1,1); t=np.clip((r-24)/36,0,1)[...,None]
    ic=np.float32([112,82,50])*(1-t)+np.float32([92,88,66])*t; ic=ic*(.80+.34*dn+.20*fib*np.clip(r/40,0,1))[...,None]; ic*=(1-.72*np.clip((r-48)/18,0,1))[...,None]; ic*=(1-.95*np.clip((29-r)/4,0,1))[...,None]; e=over(e,ir,0)+ic*ir[...,None]
    lidsh=ribbon([-142,-95,-40,15,75,120,152],[40,2,-29,-40,-33,-16,2],[20,30,36,38,36,30,16],side,7); e=mul(e,lidsh,(.42,.38,.38))
    e=over(e,ell(MID+side*(EX-132*EK),EY+30*EK,18,12,.9)*.75,(196,132,122)); e=over(e,ell(MID+side*(EX-2)-24,EY-28,15,15,.45),(255,250,244)); e=over(e,ell(MID+side*(EX-2)+20,EY+20,16,9,1.)*.30,(230,214,180))
    im=im*(1-op[...,None])+e*op[...,None]
    # wet edge, lower lashes, liner with its wing, upper lashes
    im=over(im,ribbon([-128,-60,20,90,140],[40,49,53,41,14],[3,4,4,4,3],side,1.6)*.45,(226,176,164)); im=over(im,ribbon([-90,-20,50,110,156],[50,56,54,34,2],[2,4,6,8,8],side,2.6)*.62,(58,34,32))
    im=over(im,ribbon([-144,-98,-40,15,75,122,168,236],[30,-6,-37,-51,-47,-32,-19,-62],[6,15,25,33,37,35,27,2],side,1.7)*.96,(22,13,14))
    for k in range(26):
        s=k/25; x=-60+s*215; y=float(up(min(x,151)))-6; L=16+30*s+R.uniform(-4,4); a=-1.35+s*.95; ex,ey_=x+np.cos(a)*L,y+np.sin(a)*L; mx,my=(x+ex)/2+3,(y+ey_)/2+4; im=over(im,ribbon([x,mx,ex],[y,my,ey_],[4.2,3,.8],side,1.,24)*.85,(20,12,13))
    for k in range(14):
        s=k/13; x=-10+s*150; y=float(lo(min(x,151)))+3; L=9+7*s; im=over(im,ribbon([x,x+L*.3,x+L*.7],[y,y+L*.6,y+L],[2.4,1.8,.6],side,1.,16)*.5,(44,26,26))
    return im
def brow(im,side,R):
    cx=PC([0,.3,.62,.8,1],[-168,-60,72,140,232]); cy=PC([0,.3,.62,.8,1],[-138,-155,-178,-176,-136]); wd=PC([0,.12,.4,.7,1],[36,50,46,34,9]); u=np.linspace(0,1,60)
    im=over(im,ribbon(cx(u),cy(u),wd(u)*.86,side,6)*np.float32(.95),(66,38,31))
    for k in range(210):
        s=R.random()**.9; off=R.uniform(-.5,.5); w=float(wd(s)); x=float(cx(s)); y=float(cy(s))+off*w; tx,ty=float(cx(min(s+.02,1))-cx(max(s-.02,0))),float(cy(min(s+.02,1))-cy(max(s-.02,0))); a=np.arctan2(ty,tx)-(.95*(1-s)**1.6+.12)*(1 if off>-.2 else .4)+off*.25*0; L=R.uniform(17,30)*(1-.35*s); ink=.34*min(1,.35+s*5)
        im=over(im,ribbon([x-np.cos(a)*L*.4,x+np.cos(a)*L*.1,x+np.cos(a)*L*.6],[y-np.sin(a)*L*.4,y+np.sin(a)*L*.1,y+np.sin(a)*L*.6],[2.2,3,.7],side,.9,14)*np.float32(ink),(64,37,30))
    return im
if __name__=='__main__':
    V,N,mt,uv,ao,F,T=load('lana_before.bin'); im,dep=portrait(V,F,uv,T); im=im.astype(np.float32); R=np.random.default_rng(5); orig=im.copy()
    # clear away the old eyes and brows
    m=layer()
    for s in(-1,1): m=np.maximum(m,ribbon([-205,-100,60,160,262],[-60,-70,-82,-80,-80],[130,310,350,330,260],s,0)); m=np.maximum(m,ribbon([-150,0,150,250],[10,30,10,-30],[60,130,120,70],s,0))
    np.savez('mask.npz',m=m); base=fill(im,m); w=blur(cv2.dilate(m,np.ones((9,9))),6)[...,None]; im=im*(1-w)+base*w
    # half of the light from the side, mirrored, so the face reads the same from both sides
    fl=cv2.warpAffine(im,np.float32([[-1,0,2*X0(MID)],[0,1,0]]),(S,S),borderMode=cv2.BORDER_REPLICATE); face=ell(MID,640,560,760,.35); face=blur(face,20); lo_,lf=blur(im,26),blur(fl,26); k=(.40*face*np.clip((Y0(620)-np.mgrid[0:S,0:S][0])/(150*q),0,1)*(1-np.clip(ell(710,820,330,330,.4)*1.3,0,1)))[...,None]; gain=((lo_*(1-k)+lf*k).mean(-1)/np.maximum(lo_.mean(-1),1))[...,None]; im=im*np.clip(gain,.6,1.5)
    for s in(-1,1): im=eye(im,s,R); im=brow(im,s,R)
    # the far cheek and the jaw: one smooth skin instead of the seam
    yy,xx=np.mgrid[0:S,0:S].astype(np.float32); seam=PC([0,850,1050,1400,1700,1950,2230,2480,2560],[2240,2230,2200,2180,2140,2060,1840,1560,1480])(np.arange(S)); L0=cv2.cvtColor((np.clip(im,0,255)/255).astype(np.float32),cv2.COLOR_RGB2LAB); src=blur(im,14); j=np.clip(seam-40,0,S-1).astype(int); row=src[np.arange(S),j]; row=nd.gaussian_filter1d(row,40,axis=0)
    dx=xx-seam[:,None]; ch=row[:,None]*(1-.22*np.clip(dx/330,0,1)**1.3)[...,None]; L1=blur(L0,3); skin=np.clip((L1[...,0]-40)/9,0,1)*np.clip((30-L1[...,2])/5,0,1); skin=blur(cv2.morphologyEx(skin,cv2.MORPH_CLOSE,np.ones((25,25))),4); wc=np.clip((dx+110)/90,0,1)*skin*np.clip((yy-820)/160,0,1); im=im*(1-wc[...,None])+ch*wc[...,None]
    lf_=blur(im,16); hp=(im-lf_).mean(-1); band=np.clip((yy-1650)/250,0,1)*(1-ell(690,1270,330,190,.2)); im=im-(np.clip(hp,0,None)*band)[...,None]
    new=np.clip(im,0,255); Image.fromarray(np.hstack([orig,new]).astype(np.uint8)).resize((2000,1000),3).save('/tmp/ref/fp.png'); np.savez('new.npz',new=new,dep=dep,face=face,m=w[...,0])
    W=blur(cv2.dilate((np.abs(new-orig).max(-1)>1.5).astype(np.float32),np.ones((9,9))),5); T2=back(V,N,F,uv,T.astype(np.float32),new.astype(np.float32),W,dep); np.save('face_done.npy',(np.abs(T2-T).max(-1)>2.5)); np.save('face_sheet.npy',np.clip(T2,0,255).astype(np.uint8))
