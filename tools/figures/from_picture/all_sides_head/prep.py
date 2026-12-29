import numpy as np,cv2
from PIL import Image
k=1.28
pl=dict(left=[(60,882),(110,865),(262,878),(262,925),(212,945),(207,962),(115,966),(108,935),(118,918),(60,918)],right=[(x-375,y) for x,y in[(453,885),(610,858),(653,895),(653,918),(606,921),(607,960),(560,966),(500,957),(465,937),(453,930)]])
for n,p in pl.items():
    a=np.asarray(Image.open(n+'_a.png')).copy(); m=np.zeros_like(a); cv2.fillPoly(m,[np.int32(np.array(p)*k)],255); y0=int(882*k); a[y0:]=np.minimum(a[y0:],m[y0:]) ; 
    f=np.zeros_like(a); cv2.fillPoly(f,[np.int32(np.array(p)*k)],255); a[y0:]=np.maximum(a[y0:],cv2.erode(f,np.ones((9,9)))[y0:]); 
    l,c,s,_=cv2.connectedComponentsWithStats((a>100).astype(np.uint8)); a[c!=1+s[1:,4].argmax()]=0; Image.fromarray(a).save(n+'_a.png')
# heads, all to the same height: crown to collar
S=Image.open('sheet_in.png')
for n in('left','right'):
    x0,y0={'left':(785,18),'right':(1125,18)}[n]; b={'left':(805,24,880,85),'right':(1143,24,1220,85)}[n]; c=[(v-w)*4 for v,w in zip(b,(x0,y0,x0,y0))]
    for t in 'ua': Image.open(f'{n}_{t}.png').crop(c).resize(((c[2]-c[0])*3,(c[3]-c[1])*3),3).save(f'h{n}_{t}.png')
c=(96,0,284,187); h=Image.open('/tmp/wy/back_h.png').crop([v*4 for v in c]); h.save('hback_u.png'); Image.open('/tmp/wy/back_a.png').crop(c).resize(h.size,3).save('hback_a.png')
for t in 'ua': Image.open(f'face_{t}.png').save(f'hfront_{t}.png')
for n in('front','back'):
    for t in 'uah': Image.open(f'/tmp/wy/{n}_{t}.png').save(f'{n}_{t}.png')
g=Image.new('RGB',(2400,1400),(0,140,0))
for i,n in enumerate(('front','back','left','right')):
    for j,p in enumerate(('','h')): u=Image.open(p+n+'_u.png').convert('RGB'); a=Image.open(p+n+'_a.png'); u.thumbnail((600,700)); g.paste(u,(600*i,700*j),a.resize(u.size))
g.save('c.jpg')
