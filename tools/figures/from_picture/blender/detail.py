import os; W=os.path.join(os.path.abspath(os.environ.get('WORK','work')),'')
import numpy as np,cv2      # the old sheet as gray creases only: .5 = plain cloth
T=cv2.cvtColor(cv2.imread(W+'base.png'),cv2.COLOR_BGR2GRAY).astype(np.float32)+1
hole=cv2.dilate(cv2.morphologyEx((T<8).astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,9))),np.ones((13,13))); ok=((T>3)&(hole==0)).astype(np.float32); b=cv2.GaussianBlur(np.minimum(T,60)*ok,(0,0),22)/np.maximum(cv2.GaussianBlur(ok,(0,0),22),.02)
d=cv2.GaussianBlur(np.where(hole>0,b,np.minimum(T,60)),(0,0),1.0)/np.maximum(b,4); print('holes',hole.mean()); cv2.imwrite(W+'detail.png',(np.clip(.5+.5*(d-1)*1.1,.17,.9)*255).astype(np.uint8))
