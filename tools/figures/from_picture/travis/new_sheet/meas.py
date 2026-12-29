"""Widths at every height: the shape seen straight on against the cut-outs."""
import sys; sys.path.insert(0,'/tmp/va/body'); from fit import *; import see
m=trimesh.load(sys.argv[1] if len(sys.argv)>1 else 'out/full.ply',process=False); q,i=trimesh.sample.sample_surface(m,2500000,seed=0); N=np.asarray(m.face_normals)[i]; g=Image.new('RGB',(2400,1200)); rows=[]
for n,(k,y) in enumerate((('front',0.),('left',np.pi/2),('back',np.pi))):
    a=np.asarray(Image.open(f'body/{k}_a.png'))>110; u=np.asarray(Image.open(f'body/{k}_u.png').convert('RGB')); ys=np.nonzero(a.any(1))[0]; h=ys[-1]-ys[0]; p=np.array([y,.0,0,.0,.46,0,0]); r=see.rend(p,q,N,1200); q2=proj(p,q); M=np.zeros((1200,1200),bool); M[(q2[:,1]*1200).astype(int).clip(0,1199),(q2[:,0]*1200).astype(int).clip(0,1199)]=1; yb=np.nonzero(M.any(1))[0]; H=yb[-1]-yb[0]
    s=H/h; pic=Image.fromarray(np.where(a[...,None],u,0).astype(np.uint8)); pic=pic.resize((int(pic.width*s),int(pic.height*s))); xs=np.nonzero(a.any(0))[0]; g.paste(pic.crop((int(xs[0]*s)-10,0,int(xs[0]*s)+390,1200)),(800*n,int(yb[0]-ys[0]*s))); rr=Image.fromarray(((r if r.ndim==3 else np.dstack([r]*3)).clip(0,1)*255).astype(np.uint8)); xb=np.nonzero(M.any(0))[0]; g.paste(rr.crop((xb[0]-10,0,xb[0]+390,1200)),(800*n+400,0))
    for f in(.05,.10,.14,.19,.22,.26,.30,.35,.40,.45,.5,.55,.62,.7,.8,.9): 
        ra=a[int(ys[0]+f*h)]; rb=M[int(yb[0]+f*H)-1:int(yb[0]+f*H)+2].any(0); w=lambda t:(np.nonzero(t)[0][-1]-np.nonzero(t)[0][0]); rows.append((k,f,round(w(ra)/h,3),round(w(rb)/H,3)))
for k in('front','left','back'): print(k,' '.join(f'{f}:{a}/{b}' for kk,f,a,b in rows if kk==k))
g.save('/tmp/ref/meas.jpg')
