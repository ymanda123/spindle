"""Hair under the rollers, even skin, one suit cloth, trousers and shoes the sheet does not show; tiles for the real pieces."""
import json,numpy as np,cv2; from PIL import Image,ImageDraw,ImageFont; from scipy.spatial import cKDTree; from scipy import ndimage as nd; from hairzone import zone; from tiles import T
D=np.load('texels.npz'); X,Xh,res,HW,NN,x,y=[D[k] for k in('X','Xh','res','HW','N','x','y')]; X=X.astype(float); Z=int(D['Z']); res=res.astype(float).clip(0,1); r=np.random.default_rng(0); ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1)); L=lambda q:q.mean(-1)
def spread(src,dst,val,k,m=40000):
    s=r.choice(src,min(80000,len(src)),False); t=cKDTree(X[s]); q=r.choice(dst,min(m,len(dst)),False); _,j=t.query(X[q],k=k,workers=4); v=val[s][j].mean(1); d,j=cKDTree(X[q]).query(X[dst],k=5,workers=4); w=1/(d+.001)**2; w/=w.sum(1,keepdims=True); return (v[j]*(w[...,None] if v.ndim>1 else w)).sum(1)
hd=HW>.5; l=L(res); rt=res[:,0]/np.maximum(res[:,2],.01); tone=np.median(res[hd&(Xh[:,2]>.35)&(Xh[:,1]>.22)&(Xh[:,1]<.45)&(np.abs(Xh[:,0])<.2)],0); print('tone',tone.round(3))
# --- hair: dark strands, no pink or elastic left from the pictures
hz=zone(Xh,7)*hd; pink=hd&(res[:,0]-res[:,1]>.13)&(res[:,2]>res[:,1]*1.08)&(l>.25); strands=.050+.030*np.abs(np.sin(Xh[:,0]*160+9*np.sin(Xh[:,2]*14)))*r.random(len(X))[:]; dark=strands[:,None]*np.array([1.05,.96,.95]); k=np.maximum(ss(.25,.75,hz),pink*ss(-.3,-.05,Xh[:,1]-.0)*(hz>.01)); res=res*(1-k[:,None])+dark*k[:,None]
# --- nape: the pole's leftovers under skin, fading up into hair
nz=((X[:,2]<-.005)&(hd|((X[:,1]>.735)))&(Xh[:,1]<.0)&(np.abs(Xh[:,0])<.36))*ss(-.02,-.14,Xh[:,2])*(1-k); up=ss(-.34,-.14,Xh[:,1])[:,None]; c=tone*.72*(1-up*.75)+dark*up*.75; res=res*(1-nz[:,None])+c*nz[:,None]
# --- skin of the head: blue stage light and dark blots off its sides
f=np.nonzero(hd&(hz<.3)&(l>.10))[0]; sm=spread(f,f,np.log(res+.02),60); side=np.maximum(ss(.20,.34,Xh[f,0]),1.22*ss(-.14,-.27,Xh[f,0])); g=np.log(tone*.92+.02); res[f]=((res[f]+.02)*np.exp((g-sm)*(.72*side+.15)[:,None])-.02).clip(0,1)
def heal(wt):   # patch a mark with the skin around it
    i=np.nonzero(hd&(wt>.01))[0]; s=np.nonzero(hd&(wt<=.01)&(hz<.2)&(L(res)>.15)&(np.abs(Xh-Xh[i].mean(0)).max(1)<.22))[0]; v=spread(s,i,res,120); res[i]=res[i]*(1-wt[i,None])+v*wt[i,None]
e=lambda c,a:ss(1,.55,np.linalg.norm((Xh-np.array(c))/np.array(a),axis=1))
heal(e([-.268,-.24,.50],[.035,.062,.09])); ls=np.interp(Xh[:,1],[-.50,-.433,-.352,-.28],[-.20,-.223,-.252,-.27]); heal(ss(.028,.010,np.abs(Xh[:,0]-ls))*ss(-.54,-.48,Xh[:,1])*ss(-.25,-.31,Xh[:,1])*(Xh[:,2]>.3)*.85)
# --- cloth: one cool black, the stage's orange and blue mostly off
hand=(np.linalg.norm(X-[-.29,.485,.14],axis=1)<.085)|(np.linalg.norm(X-[.285,.02,.03],axis=1)<.10); l=L(res); sat=(res.max(1)-res.min(1))/np.maximum(res.max(1),.02); skin=(~hd)&hand&(res[:,0]/np.maximum(res[:,2],.01)>1.3)&(l>.10); s2=spread(np.arange(len(X)),np.arange(len(X)),skin.astype(float),25,120000)>.5; lh=(X[:,1]<.066)&(X[:,0]>.238)&hand; skin=(s2&hand)|lh; bad=lh&((res[:,0]/np.maximum(res[:,2],.01)<1.3)|(l<.14)); res[bad]=tone*.72
gc=Xh[:,1]-np.interp(Xh[:,2],[-.6,-.27,.2,.35],[-.36,-.37,-.72,-.90])+.17*np.clip(1-np.abs(Xh[:,0])/.24,0,1)*ss(.0,.2,Xh[:,2]); tube=(np.hypot(X[:,0]-.015,X[:,2]-.0)<.098)&(X[:,1]>.60)&(Xh[:,1]<-.28); rt=res[:,0]/np.maximum(res[:,2],.01); rb=hd|tube
nk=rb&tube&(gc>0); off=nk&((rt<1.35)|(l>.62)|(l<.10)); nq=np.nonzero(nk)[0]; kk=spread(nq,nq,off.astype(float),40)[:,None].clip(0,1); kk=np.maximum(kk,off[nq][:,None]); tn=tone*(.80-.16*ss(.25,-.25,Xh[nq,2]))[:,None]; kk=np.maximum(kk,np.where(hd[nq],ss(.19,.11,gc[nq])*.95,.94)[:,None]); res[nq]=res[nq]*(1-kk)+tn*kk
yl=np.interp(X[:,2],[-.08,-.03,.0,.03],[.735,.700,.668,.652]); col=(~hd)&tube&(gc<=0); cw=col&((X[:,1]>yl)|(gc>-.04)|((l>.28)&(X[:,2]>.0)&(np.abs(X[:,0]-.02)<.062))|((rt>1.25)&(l>.12)&(np.abs(X[:,0]-.02)<.05)))&~((X[:,2]>.03)&(l<.16)); shade=.50+.32*ss(.0,-.035,gc); pl=np.maximum(l,shade); res[cw]=(np.minimum(pl,.86)[:,None]*np.array([1.,.985,.965]))[cw]
shirt=(np.abs(X[:,0]-.02)<.075)&(X[:,2]>0)&(X[:,1]>.22); cuff=(np.linalg.norm(X-[-.29,.47,.12],axis=1)<.13)|(np.linalg.norm(X-[.30,.08,.03],axis=1)<.10); wh=(~hd)&~skin&~nk&~cw&(((l>=.30)&(shirt|cuff))|((l>.55)&(X[:,2]>.05)&(X[:,1]<.60))); res[wh]=l[wh][:,None]*np.array([1.0,.985,.965])
cl=(~hd)&~skin&~nk&~cw&~wh; l=np.where(l>.22,.22+(l-.22)*.15,l); i=np.nonzero(cl)[0]; lg=np.log(l[i]+.02); lo=spread(i,i,np.log(l+.02),300); md=np.median(lo); v=np.exp(lg-.55*(lo-md))-.02; res[i]=(v*1.12+.012)[:,None].clip(0,1)*np.array([.985,.985,1.045])
sh=(~hd)&(X[:,1]<-.925); leg=(~hd)&(X[:,1]<-.012)&~skin&~sh; lc=np.median(L(res[(~hd)&cl&(X[:,1]>.1)&(X[:,1]<.5)])); w=ss(-.012,-.034,X[:,1])*leg
fold=.06*np.sin(X[:,1]*95+np.sin(X[:,0]*40)*1.5)*np.exp(-((X[:,1]+.84)/.08)**2)+.05*np.sin(X[:,1]*60+X[:,0]*50)*np.exp(-((X[:,1]+.42)/.10)**2)
v=lc*.92*(1+fold+.10*(r.random(len(X))-.5)); res=res*(1-w[:,None])+(v[:,None]*np.array([.985,.985,1.045]))*w[:,None]; res[sh]=np.array([.055,.053,.058])
# --- the shirt collar, knot and the top of the tie, drawn: the picture is too small there
def drawn():
    K=4000; o=np.array([-.08,.56]); px=lambda P:[tuple(((np.array(p)-o)*[K,K]*1).tolist()) for p in P]; S=(int(.20*K),int(.18*K))
    def poly(P,b): q=Image.new('L',S); ImageDraw.Draw(q).polygon(px(P),fill=255); return cv2.GaussianBlur(np.asarray(q).astype(np.float32)/255,(0,0),b)
    base=poly([(-.047,.56),(-.047,.74),(.095,.74),(.095,.655),(.083,.60),(.076,.56)],2.5); l1=[(.004,.74),(.004,.643),(-.029,.601),(-.060,.650),(-.060,.74)]; l2=[(.033,.74),(.033,.643),(.066,.601),(.105,.650),(.105,.74)]; lf=np.maximum(poly(l1,2),poly(l2,2)); sh1=np.maximum(poly([(x_,y_-.0035) for x_,y_ in l1],9),poly([(x_,y_-.0035) for x_,y_ in l2],9))
    tie=poly([(.001,.657),(.0055,.661),(.0315,.661),(.036,.657),(.030,.627),(.0305,.624),(.046,.56),(-.014,.56),(.0065,.624),(.007,.627)],2); yy,xx=np.mgrid[:S[1],:S[0]]; X_,Y_=xx/K+o[0],yy/K+o[1]
    c=.70*(1-.38*sh1*(1-lf)); c=c*(1-lf)+.83*lf; t=.060+.050*np.exp(-((X_-.013+.25*(.64-Y_))/.007)**2)-.030*np.exp(-((Y_-.6255)/.0022)**2); c=c*(1-tie)+t*tie; return c[...,None]*(np.array([1,.985,.965])*(1-tie[...,None])+np.array([.97,.97,1.05])*tie[...,None]),base,K,o,S
C_,B_,K,o,S=drawn(); q=np.nonzero((~hd)&(X[:,2]>.0)&(X[:,1]>.566)&(X[:,1]<.735)&(X[:,0]>-.075)&(X[:,0]<.115)&(gc<=.0))[0]; a_=((X[q,0]-o[0])*K).astype(int).clip(0,S[0]-1); b_=((X[q,1]-o[1])*K).astype(int).clip(0,S[1]-1); w=(B_[b_,a_]*ss(.570,.590,X[q,1]))[:,None]; jk=np.array([.10,.10,.106]); im_=C_[b_,a_]; old=res[q]; lo_=ss(.594,.604,X[q,1])[:,None]; old=np.where((L(old)[:,None]>.3)&(w<.5)&(lo_>0),jk,old); res[q]=old*(1-w)+im_*w
fl=(gc>.012)&(Xh[:,1]<-.33)&(np.hypot(X[:,0]-.015,X[:,2])<.11)&(X[:,1]>.6)&((res[:,0]/np.maximum(res[:,2],.01)<1.35)|(L(res)<.09))&(Xh[:,2]<.36)&(np.abs(Xh[:,0])<.34)&~((Xh[:,2]<-.1)&(Xh[:,1]>-.42)); res[fl]=(tone*.70); nk=nk|fl
sk=skin|nk|(hd&(hz<.4)); hs=np.nonzero(skin)[0]; sm=spread(hs,hs,np.log(res+.02),400); res[hs]=((res[hs]+.02)*np.exp((np.log(tone*.90+.02)-sm)*.6)-.02).clip(0,1)
q=np.nonzero((sk|(hd&(hz<.4)))&(res[:,0]>res[:,2]*1.2))[0]; m_=np.where(hd[q]|nk[q],.13,.24)[:,None]; lq=L(res[q])[:,None]; res[q]=res[q]*(1-m_)+lq*np.array([1.06,.99,.93])*m_   # the stage lights are amber: a little less orange
I=np.zeros((Z,Z,3),np.float32); I[y,x]=res; hh=np.zeros((Z,Z),bool); hh[y,x]=True; j=nd.distance_transform_edt(~hh,return_distances=False,return_indices=True); I=I[j[0],j[1]]
# --- tiles
y0=int(Z*.76); I[y0:]=.05; g=np.random.default_rng(3)
def tile(k,a):
    X0,Y0,w,h=T[k]; a=np.asarray(a,np.float32); a=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA) if a.shape[:2]!=(h,w) else a; I[y0+Y0-6:y0+Y0+h+6,X0-6:X0+w+6]=np.pad(a,((6,6),(6,6),(0,0)),'edge')
w,h=T[0][2:]; st=cv2.GaussianBlur(g.normal(size=(h,w)).astype(np.float32),(0,0),sigmaX=45,sigmaY=.7); st/=st.std(); st2=cv2.GaussianBlur(g.normal(size=(h,1)).astype(np.float32),(1,0),sigmaX=.1,sigmaY=3); st2/=st2.std(); u=np.linspace(0,1,w)[None]; sh_=.5+.5*np.cos(2*np.pi*(u-.03)); a=(.075+.085*sh_**3)*(1+.17*st+.07*st2); tile(0,a.clip(.02,.5)[...,None]*np.array([1.04,.97,.96]))
w,h=T[1][2:]; n=cv2.GaussianBlur(g.normal(size=(h,w)).astype(np.float32),(0,0),1.1); n/=n.std(); u=np.linspace(0,1,w)[None]; a=(1+.030*n)*(.90+.10*np.cos(2*np.pi*u)); tile(1,(a[...,None]*np.array([.945,.555,.735])).clip(0,1))
tile(2,np.full((30,30,3),.95)); tile(3,np.full((40,40,3),.035))
yy,xx=np.mgrid[:120,:120]/119.; a=.030+.075*(1-yy)**2+.05*np.exp(-((xx+yy*.6-.55)/.07)**2)*(yy<.6); tile(4,a[...,None]*np.array([.95,.95,1.08]))
u=np.linspace(0,1,60)[None].repeat(200,0); a=.52+.40*np.exp(-((np.abs(u-.30))/.09)**2)+.22*np.exp(-((u-.75)/.08)**2)-.20*np.exp(-((u-.52)/.07)**2); tile(5,a[...,None]*np.array([.98,.99,1.02]))
tile(6,np.repeat(np.repeat(.62+.38*g.random((8,12)),10,0),10,1)[...,None]*np.array([.97,.99,1.02]))
W,Hh=620,466; im=Image.new('RGB',(W*2,Hh*2),(26,26,29)); d=ImageDraw.Draw(im)
def word(t,cy,hh_):   # a word as wide as its height asks, letters a little spaced
    fo=ImageFont.truetype('anton.ttf',400); b=fo.getbbox(t); q=Image.new('L',(b[2]-b[0]+40,b[3]-b[1]+40)); ImageDraw.Draw(q).text((20-b[0],20-b[1]),t,font=fo,fill=255); q=q.resize((int(q.width*hh_/q.height*1.22),hh_),Image.LANCZOS); return q
for t,cy,hh_ in(('BL',258,370),('DUMB',650,370)): q=word(t,cy,hh_); im.paste((232,232,230),(W-q.width//2+(0),cy-q.height//2),q)
a=np.asarray(im.resize((W,Hh),Image.LANCZOS)).astype(np.float32)/255; weave=1+.05*g.normal(size=(Hh,W,1)); a=a*weave
for m_ in(9,): a[m_:m_+2,m_:-m_]*=.45; a[-m_-2:-m_,m_:-m_]*=.45; a[m_:-m_,m_:m_+2]*=.45; a[m_:-m_,-m_-2:-m_]*=.45
tile(7,a.clip(0,1)); tile(8,a.clip(0,1))
np.save('mask_skin.npy',np.c_[x,y][sk]); np.save('mask_lea.npy',np.c_[x,y][sh|(hd&(hz>=.4))]); Image.fromarray((np.clip(I,0,1)*255).astype(np.uint8)).save('sheet.png'); print('skin',sk.sum(),'cloth',cl.sum(),'leg tone',lc.round(3))
