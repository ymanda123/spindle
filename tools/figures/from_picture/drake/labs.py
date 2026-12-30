import numpy as np
ss_=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
def seg(X,a,b): a,b=np.array(a),np.array(b); v=b-a; t_=np.clip((X-a)@v/(v@v),0,1); return np.linalg.norm(X-a-t_[:,None]*v,axis=1)
S_,E_,W_a,H_,H2=(.29,.60,-.10),(.325,.325,-.03),(.285,.47,.195),(.262,.56,.265),(.20,.565,.285)
def label(X,HW):
    """1 raised arm's skin, 2 its sleeve, 3 cloth where no skin can be, 0 anything"""
    up=seg(X,S_,E_); lo=np.minimum(seg(X,E_,W_a),np.minimum(seg(X,W_a,H_),seg(X,H_,H2))-.01); cuff=X[:,1]<.418+.45*np.clip(X[:,2]+.06,-.10,.02); L=np.zeros(len(X),int)
    L[(HW<.3)&(X[:,1]>-.03)&(X[:,1]<.76)&(X[:,0]>.11)]=3
    a=((lo<np.where(X[:,2]>.18,.08,.105))&(X[:,0]>np.where(X[:,2]>.18,.10,.238)))|((up<.095)&cuff&(X[:,0]>.25)); L[a&(HW<.3)]=1; L[(((up<.115)&(X[:,0]>.268))|((up<.14)&(X[:,0]>.232)&(X[:,2]<-.09)&(X[:,1]<.56)))&~cuff&(X[:,1]<.63)&~a]=2; return L
if __name__=='__main__':
    from pv import *; D=np.load('thin.npz'); n=int(D['main']); V=D['V'].astype(float); F=D['F'][:n]; L=label(V,(V[:,1]>.78)*1.); C=np.array([(.8,.8,.8),(1,.5,.3),(.3,.4,1),(.9,.9,.6)])[L]
    Image.fromarray((np.hstack([ras(V,D['N'],C,F,q,(-.42,.42,.1,.8),520,.05) for q in(0,-.0+.5,1.1,1.57,2.3,3.14)])*255).astype(np.uint8)).save('/tmp/ref/l.jpg',quality=90)
