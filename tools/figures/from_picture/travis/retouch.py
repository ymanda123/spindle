"""After canv.py and canvw.py: the waist lettering stays on the finer waist piece only, and the back-light line along the forearms is taken off. (First: cp body/front_h.png body/front_h_duke.png)"""
import cv2,numpy as np
a=cv2.imread('body/front_h_duke.png',-1); m=np.zeros(a.shape[:2],np.uint8); m[1040:1077,516:632]=255
b=cv2.inpaint(a[...,:3],m,9,cv2.INPAINT_TELEA); b[m>0]=cv2.GaussianBlur(b,(0,0),5)[m>0]; a[...,:3]=b; cv2.imwrite('body/front_h.png',a)
H=1.32
for k,pl in (('right',[[285,20],[335,86],[384,164],[425,245],[475,315],[545,398]]),('left',[[400,0],[335,95],[290,160],[240,240],[190,310],[140,355]])):
    import os; f=f'hand/{k}_h.png'; o=f'hand/{k}_h0.png'
    if not os.path.exists(o): os.rename(f,o)
    a=cv2.imread(o,-1); m=np.zeros(a.shape[:2],np.uint8); cv2.polylines(m,[np.int32(np.float32(pl)*H)],False,255,int(34*H)); l=a[...,:3].astype(float).mean(2); bg=cv2.medianBlur(a[...,:3],41).astype(float).mean(2); hit=((l>bg+22)&(l>125)&(m>0)).astype(np.uint8)*255; hit=cv2.dilate(hit,np.ones((9,9)))&m; print(k,(hit>0).sum())
    a[...,:3]=cv2.inpaint(a[...,:3],hit,7,cv2.INPAINT_TELEA); cv2.imwrite(f,a); cv2.imwrite(f'/tmp/ref/l_{k}.jpg',a[:700])
