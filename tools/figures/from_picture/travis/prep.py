import numpy as np,cv2; from PIL import Image; from scipy import ndimage as nd
"""Clean the cut-outs and take the head out of every side."""
for n in('front','back','left','right'):
    u=np.asarray(Image.open(n+'_u.png').convert('RGB')).astype(int); a=np.asarray(Image.open(n+'_a.png')).copy(); H=a.shape[0]
    if n=='back':  # the scalp and hair are dark on dark: filled in
        m=(a[:260]>60).astype(np.uint8); m=cv2.morphologyEx(cv2.copyMakeBorder(m,40,40,40,40,cv2.BORDER_CONSTANT),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(35,35)))[40:-40,40:-40]; m=nd.binary_fill_holes(m); a[:260]=np.maximum(a[:260],(m*255).astype(np.uint8))
    # marble next to the shoes: bright and colourless
    y=np.arange(H)[:,None]; mb=(u.min(2)>150)&((u.max(2)-u.min(2))<26)&(y>H*.90); mb=cv2.morphologyEx(mb.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3))); l,c,s,_=cv2.connectedComponentsWithStats(mb); 
    for i in range(1,l):
        k=c==i; ring=cv2.dilate(k.astype(np.uint8),np.ones((5,5)))>0
        if s[i,4]>25 and (a[ring&~k]<60).mean()>.25: a[k]=0
    a=np.minimum(a,cv2.dilate((cv2.morphologyEx((a>110).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3))))*255,np.ones((3,3)))) if n!='x' else a
    l,c,s,_=cv2.connectedComponentsWithStats((a>90).astype(np.uint8)); a[c!=1+s[1:,4].argmax()]=0; Image.fromarray(a).save(n+'_a.png'); Image.fromarray(u.astype(np.uint8)).save(n+'_h.png')
for n,c in dict(left=(125,30,360,274),right=(95,30,372,274),back=(157,30,395,274)).items():
    for t in 'ua': i=Image.open(f'{n}_{t}.png').crop(c); i.resize((i.width*3,i.height*3),3).save(f'h{n}_{t}.png')
for t in 'ua': Image.open(f'face_{t}.png').save(f'hfront_{t}.png')
g=Image.new('RGB',(2400,1400),(0,140,0))
for i,n in enumerate(('front','back','left','right')):
    for j,p in enumerate(('','h')): u=Image.open(p+n+'_u.png').convert('RGB'); a=Image.open(p+n+'_a.png'); u.thumbnail((600,700)); g.paste(u,(600*i,700*j),a.resize(u.size))
g.save('c.jpg')
