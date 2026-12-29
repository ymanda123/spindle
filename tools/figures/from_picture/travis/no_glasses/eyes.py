"""Glasses off: the fused plates come out of the head and brow, sockets, lids and temples go in, with real eyeballs behind the lids.
In: sculpt.npz, join.npz (from sculpt.py), bits_head.npz. Out: the same files, with J['eye'] = 1 on the new skin and kind 9 = eyeball."""
import numpy as np,trimesh; from scipy import sparse as sp; from scipy.sparse.linalg import spsolve; from scipy.spatial import cKDTree; from scipy.ndimage import binary_dilation,gaussian_filter; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
from field import ss,G,smax,nose; import ink
J=dict(np.load('join.npz')); D=np.load('sculpt.npz'); R,s,t=J['R'],float(J['s']),J['t']; V,F=D['V'],D['F']; H=(V-t)@R/s; hd=J['part']>.5; Z0=.10
FQ=ink.RB(ink.g([a for a,_ in ink.FP]),ink.g([b for _,b in ink.FP]),kernel='thin_plate_spline',smoothing=1e-5); px=lambda x,y:FQ(np.c_[x.ravel(),y.ravel()])*1.1235+[180,60]
UP={-1:[(384,485),(395,478),(405,473),(418,467),(430,465),(442,467),(452,471),(462,477),(470,482),(479,486)],1:[(598,486),(606,481),(616,476),(628,471),(640,468),(650,467),(662,469),(675,474),(685,481),(694,488)]}
LO={-1:[(384,485),(395,490),(408,494),(420,494),(435,492),(445,489),(460,487),(470,488),(479,486)],1:[(598,486),(610,487),(625,488),(638,490),(650,492),(662,493),(675,492),(685,490),(694,488)]}; IR={-1:(426,479),1:(650,479)}
from scipy.interpolate import PchipInterpolator as PC
def lids(q,sd): u,l=np.array(UP[sd],float),np.array(LO[sd],float); X=q[:,0].clip(u[0,0],u[-1,0]); out=np.abs(q[:,0]-X); return q[:,1]-PC(*u.T)(X)-out,PC(*l.T)(X)-q[:,1]-out   # px below the upper lid, px above the lower one
def mask(th,x,y): ax=np.abs(x+.01); a=np.degrees(np.abs(th)); lo=np.where(a<30,np.interp(ax,[.0,.11,.14,.20,.28],[.105,.100,.055,.055,.085]),np.interp(a,[30,38,46,76],[.085,.10,.165,.175])); hi=np.interp(a,[0,30,45,76],[.335,.335,.328,.322]); return (y>lo)&(y<hi)&(a<np.interp(y,[.16,.2,.3],[74,76,77]))
# --- the skin as distance from an upright axis
th=np.radians(np.arange(-84,84.01,.22)); yy=np.arange(.04,.39,.0026); T,Y=np.meshgrid(th,yy); dr=np.c_[np.sin(T).ravel(),0*T.ravel(),np.cos(T).ravel()]; hm=trimesh.Trimesh(H,F[hd[F].all(1)],process=False); ry=RI(hm); o=np.c_[0*T.ravel(),Y.ravel(),0*T.ravel()+Z0]+dr*2.; loc,ri,_=ry.intersects_location(o,-dr,multiple_hits=False); r=np.full(T.size,np.nan); r[ri]=2-np.linalg.norm(loc-o[ri],axis=1); r=r.reshape(T.shape)
x0=r*np.sin(T); M=mask(T,np.nan_to_num(x0),Y); M|=~np.isfinite(r); r0=np.nan_to_num(r)
n=T.size; idx=np.arange(n).reshape(T.shape); h2=(.0026/(np.radians(.22)*.68))**2
def lap(): e=lambda k:sp.diags(np.ones(k-1),1)+sp.diags(np.ones(k-1),-1); a,b=T.shape; Ay=e(a); Ax=e(b); W=sp.kron(Ay,sp.eye(b))+h2*sp.kron(sp.eye(a),Ax); return sp.diags(np.asarray(W.sum(1)).ravel())-W
L=lap().tocsr(); Q=(L@L+2e-3*L).tocsr(); m=M.ravel(); A=Q[m][:,m]; b=-Q[m][:,~m]@gaussian_filter(r0,.0).ravel()[~m]; r1=r0.ravel().copy(); r1[m]=spsolve(A.tocsc(),b); r1=r1.reshape(T.shape); print('filled',m.sum(),'moved',np.nanpercentile((r1-r)[M],[2,50,98]).round(3))
r1=np.where(M,r1,r0); X=r1*np.sin(T); Z=Z0+r1*np.cos(T); fr=ss(.40,.55,Z)
# --- brow, sockets, lids
xc=X+.0; ax=np.abs(xc); sd=np.where(xc<0,-1,1); q=px(X,Y); C={}
gx,gy=np.meshgrid(np.linspace(-.32,.32,641),np.linspace(.15,.30,301)); gq=px(gx,gy)
for k in(-1,1): j=np.linalg.norm(gq-IR[k],axis=1).argmin(); C[k]=(gx.ravel()[j],gy.ravel()[j])
print('eyes at',C); cx=np.where(sd<0,C[-1][0],C[1][0]); cy=np.where(sd<0,C[-1][1],C[1][1]); FRONT=.728; RZ=.058
tilt=lambda a:-.42*np.maximum(a-.205,0)+0; ball=lambda dx,dy,ex,ey,ez:np.where((w:=1-(dx/ex)**2-(dy/ey)**2)>0,FRONT-RZ+ez*np.sqrt(np.maximum(w,0)),-9.)
Zn=Z.copy(); Zn+=fr*(.014*G(Y-.292+.10*(ax-.16).clip(0),.020)*ss(.02,.07,ax)*(1-ss(.27,.34,ax))+.006*G(ax-.055,.028)*G(Y-.282,.018))     # brow ridge, heavy and drawn in
so=np.exp(-(np.abs((ax-.185)/.135)**2.6+np.abs((Y-.232)/.062)**2.6)); Zn-=fr*.040*so; Zn-=fr*.014*G(ax-.085,.030)*G(Y-.225,.030)
el=ball(xc-cx,Y-cy,.118,.066,RZ+.011)+tilt(ax); k=.012; h=np.clip(.5+.5*(el-Zn)/k,0,1); Zn=np.where(el>-1,Zn+(el-Zn)*h+k*h*(1-h),Zn)
eb=ball(xc-cx,Y-cy,.108,.074,RZ)+tilt(ax); a1=np.zeros(n); b1=np.zeros(n); sf=sd.ravel()
for kk in(-1,1): u,l=lids(q,kk); a1=np.where(sf==kk,u,a1); b1=np.where(sf==kk,l,b1)
a1,b1=a1.reshape(T.shape),b1.reshape(T.shape); inside=np.minimum(a1,b1); ring=ss(-9,-1,inside); Zn=np.where(eb>-1,np.maximum(Zn,(eb+.007)*ring+Zn*(1-ring)),Zn)
Zn+=fr*.0035*G(inside+2.0,1.8)*(eb>-1); up=(a1<0)*(eb>-1); span=ss(0,.35,1-np.abs((xc-cx)/.10)); Zn-=fr*.0075*G(a1+13.5,2.6)*up*span      # lid rims and the fold above
Zn-=fr*.004*G(b1+15,4)*(b1<0)*(eb>-1)*span
op=ss(-1.0,1.3,inside); Zn=Zn-op*.030*(eb>-1)
Zn-=fr*0*Y; FROWN=fr*(.0055*(G(xc+.038,.010)+.8*G(xc-.020,.010))*ss(.235,.275,Y)*(1-ss(.295,.33,Y))+.004*G(Y-.232,.006)*(1-ss(.03,.06,ax)))   # the frown
for w0 in(.0,.022,.044): Zn-=fr*.0022*G(Y-(.222-w0*.9)+.35*(ax-.30)*np.sign(.022-w0+1e-6),.004)*ss(.285,.305,ax)*(1-ss(.335,.36,ax))                       # squint lines at the corners
NZ=nose(np.c_[X.ravel(),Y.ravel(),Zn.ravel()],(.19,.285))[:,2].reshape(T.shape); nx=np.interp(Y,[.05,.10,.15,.19,.24],[.17,.15,.12,.088,.075]); Zn=Zn+(np.maximum(NZ,Zn)-Zn)*(1-ss(.72,1.,ax/nx)); Zn-=FROWN; Zn=np.where(M,Zn,Z)
w=gaussian_filter(M.astype(float),2.5); w=ss(.45,.95,w); Zn=Z+(Zn-Z)*w
# --- old plates out, new skin in
Hx=H; tv=np.arctan2(Hx[:,0],Hx[:,2]-Z0); rv=np.hypot(Hx[:,0],Hx[:,2]-Z0); iy=((Hx[:,1]-yy[0])/.0026).round().astype(int); ix=((tv-th[0])/np.radians(.22)).round().astype(int); ok=(iy>=0)&(iy<len(yy))&(ix>=0)&(ix<len(th))&hd; inn=np.zeros(len(H),bool); inn[ok]=M[iy[ok],ix[ok]]&(rv[ok]>r1[iy[ok],ix[ok]]-.10); F0=F[~inn[F].all(1)]
keep=binary_dilation(M,iterations=4)&np.isfinite(r); rim=keep&~M; P=np.stack([X,Y,Zn],2); P-=np.stack([np.sin(T),0*T,np.cos(T)],2)*(.0002*rim)[...,None]; nid=np.full(T.shape,-1); nid[keep]=np.arange(keep.sum()); a,b_,c,d=nid[:-1,:-1],nid[:-1,1:],nid[1:,1:],nid[1:,:-1]; g=(a>=0)&(b_>=0)&(c>=0)&(d>=0); Fn=np.r_[np.c_[a[g],b_[g],c[g]],np.c_[a[g],c[g],d[g]]]; Pn=P[keep]
e1=np.cross(Pn[Fn[:,1]]-Pn[Fn[:,0]],Pn[Fn[:,2]]-Pn[Fn[:,0]]).sum(0); Fn=Fn if e1[2]>0 else Fn[:,::-1]
used=np.unique(F0); mp=np.full(len(V),-1); mp[used]=np.arange(len(used)); W=s*Pn@R.T+t; tr=cKDTree(V[hd&~inn]); src=np.nonzero(hd&~inn)[0]; dd,jj=tr.query(W,k=8); ww=1/(dd+.002); ww/=ww.sum(1,keepdims=True)
J['back']=np.r_[J['back'][used],(J['back'][src[jj]]*ww[...,None]).sum(1)]; J['zone']=np.r_[J['zone'][used],np.zeros(len(W))]; J['part']=np.r_[J['part'][used],np.ones(len(W))]; J['eye']=np.r_[np.zeros(len(used)),np.ones(len(W))]; J['V']=np.r_[V[used],W]; np.savez('join.npz',**J); np.savez('sculpt.npz',V=J['V'],F=np.r_[mp[F0],Fn+len(used)]); print('out',(~np.isin(np.arange(len(V)),used)).sum(),'in',len(W),len(Fn))
# where the new skin lies, for the painter
np.savez('eyes.npz',th=th,yy=yy,M=M,op=op*(eb>-1))
# --- eyeballs
c=dict(np.load('bits_head.npz')); kf=~np.isin(c['kind'][c['F'][:,0]],(2,3,9)); fb=c['F'][kf]; u=np.unique(fb); mp=np.full(len(c['V']),-1); mp[u]=np.arange(len(u)); o_={k:[c[k][u]] for k in('V','N','uv','kind')}; Fo=[mp[fb]]; nn=len(u)
for k in(-1,1):
    a,bb=np.meshgrid(np.linspace(-.093,.093,49),np.linspace(-.046,.040,25)); x,y=C[k][0]+a,C[k][1]+bb
    f=lambda x,y:FRONT-RZ+RZ*np.sqrt(np.maximum(1-((x-C[k][0])/.108)**2-((y-C[k][1])/.074)**2,.02))+tilt(np.abs(x))+.0035*(1-ss(.012,.038,np.hypot(x-C[k][0],y-C[k][1])))
    z=f(x,y); e=1e-3; N=np.stack([-(f(x+e,y)-f(x-e,y))/2/e,-(f(x,y+e)-f(x,y-e))/2/e,1+0*x],2); N/=np.linalg.norm(N,axis=2,keepdims=True); p=px(x,y)-IR[k]; uv=np.c_[.5-k*p[:,0]/140,.5+p[:,1]/64]; i=np.arange(x.size).reshape(x.shape); a_,b2,c2,d2=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel()
    for kk,v_ in(('V',np.stack([x,y,z],2).reshape(-1,3)),('N',N.reshape(-1,3)),('uv',uv.clip(0,1)),('kind',np.full(x.size,9))): o_[kk].append(v_)
    Fo.append(np.r_[np.c_[a_,b2,c2],np.c_[a_,c2,d2]]+nn); nn+=x.size
np.savez('bits_head.npz',F=np.concatenate(Fo),**{k:np.concatenate(v) for k,v in o_.items()})
