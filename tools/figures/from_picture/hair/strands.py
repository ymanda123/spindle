from load import *
def strands(f='g.bin'):
    b=open(f,'rb').read(); n,m=np.frombuffer(b,'<u4',2); at=8; o=np.frombuffer(b,'<i4',n+1,at); at+=4*(n+1); P=np.frombuffer(b,'<f4',m*3,at).reshape(-1,3); at+=12*m; C=np.frombuffer(b,'<f4',m*4,at).reshape(-1,4); at+=16*m; l=np.frombuffer(b,'<i4',n,at)
    return o,np.c_[P[:,0],P[:,2],-P[:,1]].astype(float),C,l
