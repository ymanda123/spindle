"""Stage light off the head pictures before painting: glare on the glasses, white streaks in the hair, shine beside nose and mouth."""
import numpy as np,cv2; from PIL import Image
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
import subprocess,sys; subprocess.run([sys.executable,'canv.py'])
GL=dict(left=[(125,325),(290,325),(325,365),(520,345),(520,362),(330,402),(300,430),(240,465),(195,440),(180,412),(130,432)],right=[(425,350),(770,365),(798,435),(768,440),(757,470),(722,515),(690,455),(600,425),(470,385)])
for k in('left','right','back','front'):
    p=f'head/{k}_h.png'; a=np.asarray(Image.open(p).convert('RGB')).astype(np.float32)/255; H,W=a.shape[:2]; f=max(H,W)/940; l=a.mean(2); sat=a[...,0]/np.maximum(a[...,2],.01)
    if k in GL:
        m=np.zeros((H,W),np.float32); cv2.fillPoly(m,[np.int32(np.array(GL[k])*f)],1.); m=cv2.GaussianBlur(m,(0,0),2*f); sk=ss(1.35,1.7,sat)*ss(.18,.3,l); w=m*(1-sk); n=.035+.12*l.clip(0,1); a=a*(1-w[...,None])+(n[...,None]*np.array([1,1,1.06]))*w[...,None]
        l=a.mean(2); sat=a[...,0]/np.maximum(a[...,2],.01)
    if k!='front':
        y=np.arange(H)[:,None]/f; hair=(1-ss(1.35,1.65,sat))*(y<790); n=np.where(l>.10,.10+(l-.10)*.30,l); a=a*(1+hair*(n/np.maximum(l,.01)-1))[...,None]
        a=a.astype(np.float32); l=a.mean(2); g=ss(.10,.2,l)*hair; t=l[...,None]*np.array([1.22,.98,.80]); a=a*(1-g[...,None])+t*g[...,None]
    if k=='front': pass
    sk=ss(1.25,1.5,a[...,0]/np.maximum(a[...,2],.01))*ss(.08,.15,a.mean(2)); l=a.mean(2).astype(np.float32); b=cv2.GaussianBlur(l*sk.astype(np.float32),(0,0),45*f)/np.maximum(cv2.GaussianBlur(sk.astype(np.float32),(0,0),45*f),.02); lim=np.maximum(b*1.18,.12); n=np.where(l>lim,lim+(l-lim)*.35,l); s2=ss(1.05,1.2,a[...,0]/np.maximum(a[...,2],.01))*ss(.1,.2,l)*(np.arange(H)[:,None]/f<740); a=a*(1+s2*(n/np.maximum(l,.01)-1))[...,None]
    Image.fromarray((a.clip(0,1)*255).astype(np.uint8)).save(p)
