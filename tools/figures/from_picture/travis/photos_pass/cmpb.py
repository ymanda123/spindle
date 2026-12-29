from shot import *
A=Scene(head=False); ph=Image.open('ref/body.jpg').convert('RGB').crop((60,100,540,620)); ph=ph.resize((int(ph.width*750/ph.height),750),3)
v=[np.asarray(ph)]+[A.cam(yaw=y,pitch=p,c=(0,.27,-.1),w=1.0,W=620,H=750) for y,p in((0,.1),(-.6,.1),(.6,.1))]
Image.fromarray(np.hstack(v)).save('/tmp/ref/cb.jpg',quality=90)
