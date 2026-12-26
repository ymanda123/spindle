"""Line the picture up with the shape, match the painted views to its colors, and merge everything into one sheet."""
import sys,json,time,numpy as np,trimesh,cv2
from PIL import Image
from scipy.spatial import cKDTree
from scipy import ndimage as nd
from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
from over import shoot,hit
MIRROR={}; t0=time.time(); lab=lambda c:cv2.cvtColor((c[None]/255).astype(np.float32),cv2.COLOR_RGB2LAB)[0]; o=lambda *a:print(round(time.time()-t0),*a,flush=True)
def sample(img,u):
    k=30000; out=np.zeros((len(u),)+img.shape[2:],np.float32)
    for i in range(0,len(u),k): z=u[i:i+k].astype(np.float32); out[i:i+k]=cv2.remap(img,z[None,:,0],z[None,:,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[0]
    return out
n=sys.argv[1]; LIT='lit' in sys.argv; TS=4096; z=np.load(f'out/{n}_bake'+('L' if LIT else '')+'.npz'); g=lambda k:z[k]; X,NN,x,y,col,has,u,cs,vis=map(g,('X','NN','x','y','col','has','u','cs','vis')); S=1024
a=np.asarray(Image.open(f'{n}_in.png')).copy(); al=a[...,3].astype(np.float32)/255
# spread the figure's own colors past its outline so the edge never picks up background
solid=cv2.erode((al>.9).astype(np.uint8),np.ones((5,5))); idx=nd.distance_transform_edt(solid==0,return_distances=False,return_indices=True); pic=a[...,:3][idx[0],idx[1]].astype(np.float32); inside=cv2.distanceTransform((al>.5).astype(np.uint8),cv2.DIST_L2,5)
m=trimesh.load(f'out/{n}_1234.ply',process=False); r=RI(m); p=json.load(open(f'out/{n}_cam.json')); O,D,t=shoot(m,r,p,S); h,P,N=hit(m,O,D,t)
sel=np.nonzero(has)[0][::6]; kd=cKDTree(X[sel]); d,i=kd.query(P,workers=4); ren=np.zeros((S*S,3),np.float32); ren[h]=col[sel[i]]; ren=ren.reshape(S,S,3); hm=h.reshape(S,S); ix=nd.distance_transform_edt(~hm,return_distances=False,return_indices=True); renf=ren[ix[0],ix[1]]; o('render')
# flow from the shape's view to the picture
both=lambda im,ma:cv2.createCLAHE(3,(8,8)).apply(cv2.cvtColor(np.where(ma[...,None],im,[0,200,0]).astype(np.uint8),cv2.COLOR_RGB2GRAY))
A,B=both(renf,hm),both(pic,al>.5); dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setFinestScale(2); dis.setVariationalRefinementAlpha(40); fl=dis.calc(A,B,None); fl=np.clip(fl,-26,26); sm=9; fl=np.dstack([cv2.GaussianBlur(cv2.medianBlur(fl[...,k].astype(np.float32),5),(0,0),sm) for k in(0,1)]); o('flow px',np.abs(fl)[hm].mean(0).round(1),np.percentile(np.abs(fl)[hm],95).round(1))
if LIT: np.save(f'out/{n}_flow.npy',fl); sys.exit()
fl=np.load(f'out/{n}_flow.npy')
u2=u+sample(fl.astype(np.float32),u); import os; HI=np.asarray(Image.open(f'{n}_up.png')).astype(np.uint8) if os.path.exists(f'{n}_up.png') else None; pc=sample(pic,u2) if HI is None else sample(HI,u2*4+1.5).astype(np.float32); o('sharp' if HI is not None else 'plain'); ins=sample(inside,u2)
E=O[0]; dep=np.full(S*S,9.); dep[h]=np.linalg.norm(P-E,axis=1); dep=dep.reshape(S,S); own=np.linalg.norm(X-E,axis=1)
lo=cv2.GaussianBlur(nd.minimum_filter(dep,19).astype(np.float32),(0,0),3); front=np.clip(1-(own-sample(lo,u)-.06)/.05,0,1); head=np.clip((X[:,1]-(X[:,1].max()-.32*np.ptp(X[:,1])))/.05,0,1); a0,a1=.12+0*head-.02*head,.30-.17*head
if n.startswith('lana'): fy0=(X[:,1].max()-X[:,1])/np.ptp(X[:,1]); a0=a0+.16*np.clip((.15-fy0)/.03,0,1)
far=dep.copy(); far[far>8]=0; hi=cv2.GaussianBlur(nd.maximum_filter(far,7).astype(np.float32),(0,0),2); back=np.clip(1-(sample(hi,u)-own-.07)/.06,0,1)
fy=(X[:,1].max()-X[:,1])/np.ptp(X[:,1]); hz=X[(fy>.16)&(fy<.215),2].max(); face=np.clip((fy-.12)/.02,0,1)*np.clip((.31-fy)/.02,0,1)*np.clip((X[:,2]-(hz-.34))/.06,0,1)*(X[:,2]<hz+.02)
if n=='charli': fa=fy*.72; hz=X[(fa>.2)&(fa<.26)&(np.abs(X[:,0]-X[fy<.1][:,0].mean())<.12),2].max(); face=np.clip((fa-.12)/.02,0,1)*np.clip((.31-fa)/.02,0,1)*np.clip((X[:,2]-(hz-.34))/.06,0,1)
soft=np.clip(1-(own-sample(lo,u)-.13)/.05,0,1); mk=np.zeros(S*S,np.uint8); yy=(X[:,1].max()-P[:,1])/np.ptp(X[:,1]); mk[h]=((P[:,2]>hz+.03)&(yy>.21)&(yy<.36)) if n=='mj' else 0; mk=cv2.GaussianBlur(cv2.dilate(mk.reshape(S,S)*255,np.ones((25,25))),(0,0),3).astype(np.float32)/255; soft=soft*(1-sample(mk,u)); front=front*(1-face)+soft*face; a0=a0*(1-face)+.05*face; a1=a1*(1-face)+.08*face
wp=front*back*np.where(vis,np.clip((cs-a0)/a1,0,1)*np.clip((ins-1.5)/6,0,1),0).astype(np.float32)
if n.startswith('lana'): lb=lab(pc); wp[(lb[:,2]<-.5)&(ins<30)]=0  # the violet stage light along the outline
if n=='mj': red=lab(pc)[:,1]>12; wp[(X[:,2]>hz+.03)&(fy>.2)&(fy<.36)&red]=0  # the jacket behind the microphone does not belong on it
# soften the join on the sheet, always towards the inside
WI=np.zeros((TS,TS),np.float32); WM=WI.copy(); WI[y,x]=wp; WM[y,x]=1; bl=cv2.GaussianBlur(WI,(0,0),14)/np.maximum(cv2.GaussianBlur(WM,(0,0),14),1e-3); wp=wp*np.clip(bl[y,x]*(1.8+1.7*face)-.6,0,1); del WI,WM
if n in MIRROR:
    # the side of the face the picture does not show takes the side it does show, mirrored
    y0,y1,zf,dz=MIRROR[n]; H=np.ptp(X[:,1]); Y=X[:,1].max(); top=Y-y0*H; bot=Y-y1*H; hd=(X[:,1]<top)&(X[:,1]>bot); q=X[hd]; q=q[q[:,2]>np.percentile(q[:,2],zf)]; q=q[np.random.default_rng(1).choice(len(q),6000)]; kd2=cKDTree(q); from scipy.optimize import minimize
    def mir(v,c): ax=np.array([np.cos(c[0]),0,-np.sin(c[0])]); return v-2*((v@ax)-c[1])[:,None]*ax
    best=min((minimize(lambda c:np.minimum(kd2.query(mir(q,c))[0],.05).mean(),[a,np.median(q@np.array([np.cos(a),0,-np.sin(a)]))],method='Nelder-Mead',options=dict(initial_simplex=[[a,(k0:=np.median(q@np.array([np.cos(a),0,-np.sin(a)])))],[a+.15,k0],[a,k0+.04]])) for a in(-.4,-.2,0,.2,.4)),key=lambda r:r.fun); o('face plane',best.x.round(3),round(best.fun,4))
    nose=q[:,2].max(); reg=np.nonzero(hd&(X[:,2]>nose-dz))[0]; Xm=mir(X[reg],best.x); ax=np.array([np.cos(best.x[0]),0,-np.sin(best.x[0])]); side=(X[reg]@ax-best.x[1])*np.sign(-(p[0]-best.x[0])); inz=np.clip((X[reg][:,2]-(nose-dz))/(dz*.3),0,1)*np.clip((top-X[reg][:,1])/.02,0,1)*np.clip((X[reg][:,1]-bot)/.02,0,1); W0=wp.copy(); wp[reg]*=1-np.clip((side-.004)/.02,0,1)*inz; src=np.nonzero(hd&(W0>.02))[0][::2]; dd,ii=cKDTree(X[src]).query(Xm,k=4,workers=4); w4=1/(dd+1e-3); w4/=w4.sum(1,keepdims=True); mc=(pc[src[ii]]*w4[...,None]).sum(1); mw=(W0[src[ii]]*w4).sum(1)*np.clip(1-(dd[:,0]-.02)/.03,0,1)*np.clip((X[reg][:,2]-(nose-dz))/(dz*.3),0,1)*np.clip((top-X[reg][:,1])/.02,0,1)*np.clip((X[reg][:,1]-bot)/.02,0,1)
    add=(1-wp[reg])*mw; pc[reg]=(pc[reg]*wp[reg,None]+mc*add[:,None])/np.maximum(wp[reg]+add,1e-4)[:,None]; wps=wp.copy(); wp[reg]=np.clip(wp[reg]+add,0,1)
# the painted views take the picture's colors: a smooth curve per channel, learned where both exist
ok=has&(wp>.8);  Lc=lab(col); Lp=lab(pc); j=np.nonzero(ok)[0][::23]; e=cKDTree(Lc[j]/[1.,1,1]); st=5.; org=np.array([0,-110,-110]); gs=np.stack(np.meshgrid(np.arange(21),np.arange(45),np.arange(45),indexing='ij'),-1).reshape(-1,3)*st+org; dd,ii=e.query(gs,k=300,workers=4); ww=np.exp(-(dd/np.maximum(9,dd[:,:1]*1.3))**2)+1e-9; sh=((ww[...,None]*(Lp[j]-Lc[j])[ii]).sum(1)/ww.sum(1)[:,None]).reshape(21,45,45,3); co=((Lc-org)/st).T; Lc=Lc+np.array([.7,.4,.4],np.float32)*np.stack([nd.map_coordinates(sh[...,k],co,order=1,mode='nearest') for k in range(3)],1).astype(np.float32); col=(np.clip(cv2.cvtColor(Lc[None].astype(np.float32),cv2.COLOR_LAB2RGB)[0],0,1)*255).astype(np.float32); o('colors')
# close to good picture color, spread that color instead of the painted guess
def spread(gi,b,a,w,lim):
    F=lambda i:np.hstack([X[i],.05*NN[i]]); dd,ii=cKDTree(F(gi)).query(F(b),k=8,workers=4,distance_upper_bound=lim); fin=np.isfinite(dd); w8=np.where(fin,1/(dd+2e-3)**2,0); sw=w8.sum(1); near=np.clip(1-(dd[:,0]-a)/w,0,1); near[~fin[:,0]]=0; fc=(pc[gi[np.where(fin,ii,0)]]*w8[...,None]).sum(1)/np.maximum(sw,1e-9)[:,None]; col[b]=col[b]*(1-near[:,None])+fc*near[:,None]; has[b]|=near>.5
fc=(face>.5) if n=='mj' else np.zeros(len(X),bool); spread(np.nonzero((wp>.7)&~fc)[0][::5],np.nonzero((wp<.7)&~fc)[0],.022,.03,.07); lp=lab(pc); gray=(np.hypot(lp[:,1],lp[:,2])<13)&(lp[:,0]>30) if n=='mj' else np.zeros(len(X),bool); wp[gray&fc&(fy>.2)]=0
if fc.any(): spread(np.nonzero((wp>.7)&fc)[0][::2],np.nonzero((wp<.7)&fc)[0],.05,.05,.12)
if n=='mj':  # jacket red painted on the inside of the thigh
    b=np.nonzero((wp<.6)&(fy>.5))[0]; gi=np.nonzero((wp>.7)&(fy>.45))[0][::5]; dd,ii=cKDTree(np.hstack([X[gi],.12*NN[gi]])).query(np.hstack([X[b],.12*NN[b]]),k=8,workers=4); fc=np.median(pc[gi[ii]],1); lf,lc=lab(fc.astype(np.float32)),lab(col[b]); t=np.clip(1-(dd[:,0]-.22)/.06,0,1)*((lf[:,0]<28)&(np.abs(lf[:,1])<10)&(lc[:,1]>8)); col[b]=col[b]*(1-t[:,None])+fc*t[:,None]
if n.startswith('lana'):  # stray grey marks on the white dress
    b=np.nonzero((wp<.6)&(fy>.35)&(X[:,2]>-.35))[0]; gi=np.nonzero(wp>.7)[0][::5]; dd,ii=cKDTree(X[gi]).query(X[b],k=8,workers=4); fc=np.median(pc[gi[ii]],1); lf,lc=lab(fc.astype(np.float32)),lab(col[b]); t=np.clip(1-(dd[:,0]-.06)/.05,0,1)*((lf[:,0]>70)&(np.hypot(lf[:,1],lf[:,2])<14)&(lc[:,0]<lf[:,0]-8)); col[b]=col[b]*(1-t[:,None])+fc*t[:,None]
if n.startswith('lana'):  # dark or grey marks on the skin of the jaw, cheek, neck and wrist, where bright skin is right beside
    sel=(fy>.10)&(fy<.60)&(X[:,2]>-.25); lp=lab(pc); skin=(lp[:,0]>48)&(lp[:,1]>4)&(lp[:,2]>7)&(lp[:,2]<34)
    b=np.nonzero(sel&(wp<.75))[0]; gi=np.nonzero(sel&(wp>.75))[0][::3]; F=lambda i:np.hstack([X[i],.035*NN[i]]); dd,ii=cKDTree(F(gi)).query(F(b),k=12,workers=4); sk=skin[gi[ii]]; share=sk.mean(1); w8=sk/(dd+2e-3); fc=(pc[gi[ii]]*w8[...,None]).sum(1)/np.maximum(w8.sum(1),1e-6)[:,None]
    lc=lab(col[b]); lf=lab(fc.astype(np.float32)); off=np.clip((np.abs(lc[:,0]-lf[:,0])-3)/6,0,1); t=np.clip((share-.55)/.3,0,1)*np.clip(1-(dd[:,0]-.05)/.03,0,1)*off; col[b]=col[b]*(1-t[:,None])+fc*t[:,None]; wp[b]*=1-t; o('skin',round(float(t.mean()),3))
if n.startswith('lana'):  # grey left on the far cheek and under the chin, and the blurred orange patch by the flowers
    lp=lab(pc); lc=lab(col); b=np.nonzero((fy>.12)&(fy<.36)&(wp<.9)&(X[:,2]>-.25)&(X[:,0]>X[fy<.1][:,0].mean()-.03))[0]; gs=np.nonzero((fy>.12)&(fy<.40)&(wp>.75)&(lp[:,0]>45)&(lp[:,1]>4)&(lp[:,2]>7)&(lp[:,2]<30)&(X[:,2]>-.25))[0][::3]
    mixd=lab((pc*wp[:,None]+col*(1-wp[:,None])).astype(np.float32)); F=lambda i:np.hstack([X[i],.02*NN[i]]); dd,ii=cKDTree(F(gs)).query(F(b),k=16,workers=4); w8=1/(dd+4e-3); fc=(pc[gs[ii]]*w8[...,None]).sum(1)/w8.sum(1)[:,None]; ch=np.hypot(mixd[b][:,1],mixd[b][:,2]); t=np.clip(1-(dd[:,0]-.05)/.03,0,1)*np.clip((19-ch)/4,0,1)*np.clip((66-mixd[b][:,0])/6,0,1)*np.clip((mixd[b][:,0]-14)/6,0,1); col[b]=col[b]*(1-t[:,None])+fc*t[:,None]; wp[b]*=1-t
    hx=X[(fy<.1)][:,0].mean(); b=(fy>.03)&(fy<.17)&(X[:,0]>hx+.03)&(mixd[:,0]>38)&(np.hypot(mixd[:,1],mixd[:,2])>17)&(wp<.97); LL=lab(col); LL[b]=[30,17,15]; col=(np.clip(cv2.cvtColor(LL[None].astype(np.float32),cv2.COLOR_LAB2RGB)[0],0,1)*255).astype(np.float32); wp[b]=0; o('grey',round(float(t.mean()),3),'orange',int(b.sum()))
if n.startswith('lana'):  # violet and dark blotches on the arms and legs
    mx=lab((pc*wp[:,None]+col*(1-wp[:,None])).astype(np.float32)); limb=(fy>.30)&(X[:,2]>-.35); ab=np.hypot(mx[:,1],mx[:,2]); sk=limb&(mx[:,0]>52)&(mx[:,0]<80)&(mx[:,1]>7)&(mx[:,2]>13)&(mx[:,2]<34); bad=limb&~sk&(mx[:,2]<14)&(mx[:,0]>np.where(fy>.8,8,22))&(mx[:,0]<np.where(fy<.55,93,74))&(mx[:,1]>np.where(fy<.55,-4,1.5))&((X[:,0]<X[fy<.1][:,0].mean()-.13)|(fy>.55))
    F=lambda i:np.hstack([X[i],.05*NN[i]]).astype(np.float32); white=limb&(mx[:,0]>70)&(ab<13); T1=cKDTree(F(np.nonzero(sk)[0][::40])); T2=cKDTree(F(np.nonzero(white)[0][::40])); gs=np.nonzero(sk)[0][::15]; T3=cKDTree(F(gs)); base=pc*wp[:,None]+col*(1-wp[:,None]); cnt=0
    for b in np.array_split(np.nonzero(bad)[0],24):  # whichever of skin and dress is nearer all round decides
        ds,_=T1.query(F(b),k=12,workers=4); dw,_=T2.query(F(b),k=12,workers=4); dd,ii=T3.query(F(b),k=12,workers=4); t=np.clip((dw.mean(1)/np.maximum(ds.mean(1),1e-4)-1)/.35,0,1)*np.clip(1-(dd[:,0]-.09)/.04,0,1); fc=base[gs[ii]].mean(1); col[b]=base[b]*(1-t[:,None])+fc*t[:,None]; wp[b]=0; cnt+=t.sum()
    o('blotches',int(bad.sum()),int(cnt))
if n.startswith('lana'):  # strands for the hair the picture does not show
    L=lab(col); hair=np.clip((np.hypot(L[:,1],L[:,2])-13)/6,0,1)*np.clip((42-L[:,0])/8,0,1)*np.clip((.46-fy)/.03,0,1); hx=X[(fy<.1)][:,[0,2]].mean(0); an=np.arctan2(X[:,0]-hx[0],X[:,2]-hx[1]); rg=np.random.default_rng(5); yy=fy*30
    def strands(freq,wob,seed):
        g=np.random.default_rng(seed).normal(size=(freq,14)); g=nd.gaussian_filter(g,(.7,.8),mode=('wrap','nearest')); g/=g.std(); s=(an+wob*np.sin(yy*.9+an*3))/(2*np.pi)*freq; return nd.map_coordinates(np.vstack([g,g[:2]]),[np.mod(s,freq),np.clip(fy/.46*13,0,13)],order=1)
    st=strands(420,.05,1)*.55+strands(150,.07,2)*.7+strands(40,.09,3)*.8; sheen=np.exp(-((fy-.09)/.035)**2)*5+np.exp(-((fy-.27)/.05)**2)*4; L[:,0]=np.clip(L[:,0]+hair*(st*4.2+sheen*(1+.35*st)+3),2,100); L[:,1:]*=(1+hair*.10*np.clip(st,-1,2))[:,None]; col=(np.clip(cv2.cvtColor(L[None].astype(np.float32),cv2.COLOR_LAB2RGB)[0],0,1)*255).astype(np.float32); o('hair')
if n=='charli':  # strands and blonde ends for the hair behind, which the picture does not show
    L=lab(col); hx=X[(fy<.15)&(L[:,0]<25)][:,[0,2]].mean(0); hair=(L[:,0]<34)&(np.hypot(X[:,0]-hx[0],X[:,2]-hx[1])<.80)&(X[:,2]<hx[1]+.10); an=np.arctan2(X[:,0]-hx[0],X[:,2]-hx[1])
    def strands(freq,wob,seed):
        g=np.random.default_rng(seed).normal(size=(freq,14)); g=nd.gaussian_filter(g,(.7,.8),mode=('wrap','nearest')); g/=g.std(); s=(an+wob*np.sin(fy*62+an*5)+wob*.6*np.sin(fy*101-an*9))/(2*np.pi)*freq; return nd.map_coordinates(np.vstack([g,g[:2]]),[np.mod(s,freq),np.clip(fy/.8*13,0,13)],order=1)
    st=strands(420,.10,1)*.5+strands(150,.13,2)*.9+strands(56,.16,3)*1.1; tip=np.clip((fy+.03*strands(60,.05,7)-.45)/.16,0,1)*hair; sheen=np.exp(-((fy-.12)/.05)**2)*3+np.exp(-((fy-.33)/.07)**2)*3
    T=np.stack([np.clip(9+st*4.2+sheen*(1+.4*st),3,60),1.5+0*st,1.5+.5*st],1); B=np.stack([np.clip(60+st*9,20,88),5+0*st,24+st*2],1); H=T*(1-tip[:,None])+B*tip[:,None]; L=np.where(hair[:,None],H,L); col=(np.clip(cv2.cvtColor(L[None].astype(np.float32),cv2.COLOR_LAB2RGB)[0],0,1)*255).astype(np.float32); o('hair',round(float(hair.mean()),2))
out=pc*wp[:,None]+col*(1-wp[:,None]); good=has|(wp>.5)
b=np.nonzero(~good)[0]; gi=np.nonzero(good)[0][::5]; _,i=cKDTree(np.hstack([X[gi],.06*NN[gi]])).query(np.hstack([X[b],.06*NN[b]]),k=6,workers=4); out[b]=out[gi[i]].mean(1); o('filled',len(b)/len(X))
T=np.zeros((TS,TS,3),np.uint8); T[y,x]=np.clip(out,0,255); full=np.zeros((TS,TS),bool); full[y,x]=1; ix=nd.distance_transform_edt(~full,return_distances=False,return_indices=True); T=T[ix[0],ix[1]]; Image.fromarray(T).save(f'out/{n}_sheet.png'); o('sheet')
Image.fromarray(np.hstack([a[...,:3]*(al[...,None]>.5),renf.astype(np.uint8)*hm[...,None],cv2.remap(pic,(np.mgrid[0:S,0:S][1]+fl[...,0]).astype(np.float32),(np.mgrid[0:S,0:S][0]+fl[...,1]).astype(np.float32),cv2.INTER_LINEAR).astype(np.uint8)*hm[...,None]])).save(f'flow_{n}.jpg')
c=out[:,:]; import see
hi,lo=X.max(0),X.min(0); ce=(hi+lo)/2; sc=.92/(hi-lo).max(); th=X[:,1]>hi[1]-.34*(hi[1]-lo[1]); hc=X[th].mean(0)
def row(ang,e=.12,sc=sc,ce=ce,S=620): return np.hstack([see.view(X,NN,out,a,S=S,sc=sc,ce=ce,el=e) for a in ang])
Image.fromarray(np.vstack([row((0,-p[0],-1.5,3.14)),row((0,-p[0],.9 if n=='mj' else -.9,2.4),e=.03,sc=sc*2.5,ce=hc)])).save(f'col_{n}.jpg',quality=88); o('done')
