import sys; from fit import *
def rend(p,V,N,S=960):
    n=N@axes(p).T; q=proj(p,V); x=(q[:,0]*S).astype(int); y=(q[:,1]*S).astype(int); ok=(n[:,2]>0)&(x>=0)&(x<S-1)&(y>=0)&(y<S-1); o=np.argsort(q[ok,2]); l=np.clip(n[ok]@np.array([-.45,.55,.7]),0,1)[o]*.85+.12; im=np.zeros((S,S)); x,y=x[ok][o],y[ok][o]
    im[y,x]=l; im[y,x+1]=l; im[y+1,x]=l; im[y,x]=l; return im
if __name__=='__main__':
    m=trimesh.load(sys.argv[1],process=False); C=json.load(open(sys.argv[2])); s,f=trimesh.sample.sample_surface(m,1500000,seed=0); N=np.asarray(m.face_normals)[f]; rows=[]
    for k,p in C.items():
        r=rend(np.array(p),s,N); u=np.asarray(Image.open(k+'_u.png').convert('L')); g=np.zeros((960,960)); g[:u.shape[0],:u.shape[1]]=(u[:960]/255.)**.55; T=mask(k)>127; g=g*T; a=(r>0); ov=np.dstack([g,g,g]); e=cv2.morphologyEx(cv2.morphologyEx(a.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((7,7))),cv2.MORPH_GRADIENT,np.ones((4,4)))>0; ov[e]=[1,.1,.1]; rows.append(cv2.resize(np.vstack([ov,np.dstack([r]*3)]),(480,960),interpolation=cv2.INTER_AREA))
    while len(rows)<8: rows.append(rows[0]*0)
    Image.fromarray((np.vstack([np.hstack(rows[:4]),np.hstack(rows[4:])])*255).astype(np.uint8)).save(sys.argv[3],quality=88)
