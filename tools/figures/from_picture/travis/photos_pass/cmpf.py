from shot import *; import cv2
if __name__=="__main__": A=Scene(); C=Scene(clay=True); E=Scene(clay=True,noglass=True)
def fit(p,box,W=600,H=750): a=Image.open('ref/'+p).convert('RGB').crop(box); k=min(W/a.width,H/a.height); a=a.resize((int(a.width*k),int(a.height*k)),3); o=Image.new('RGB',(W,H)); o.paste(a,((W-a.width)//2,(H-a.height)//2)); return np.asarray(o)
ye=dict(yaw=1.18,pitch=-.02,c=(0,.05,.1),w=1.55,W=600,H=750,roll=.0); fr=dict(yaw=0,pitch=0,c=(0,.10,.1),w=1.25,W=600,H=750); tq=dict(yaw=.55,pitch=.0,c=(0,.10,.1),w=1.35,W=600,H=750)
if __name__=="__main__": rows=[np.hstack([fit('yell.jpg',(150,60,640,700)),A.cam(**ye),E.cam(**ye)]),np.hstack([fit('front.jpg',(180,60,900,1000)),A.cam(**fr),E.cam(**fr)])]
if __name__=="__main__": Image.fromarray(np.vstack(rows)).save('/tmp/ref/cf.jpg',quality=92)
