import sys; sys.path.insert(0,'/tmp/rk')
from vw import *
w=sys.argv[1]
if 'h' in w: A=[cam(y,.08,(.015,.80,0),.56,640,640) for y in(0,.75,1.57)]; B=[cam(y,.08,(.015,.80,0),.56,640,640) for y in(3.14,-1.57,-.75)]; Image.fromarray(np.vstack([np.hstack(A),np.hstack(B)])).save('/tmp/ref/vh.jpg',quality=92)
if 'b' in w: Image.fromarray(np.hstack([cam(y,.08,(.05,.08,0),1.45,480,790) for y in(0,1.0,3.14,-1.2)])).save('/tmp/ref/vb.jpg',quality=92)
