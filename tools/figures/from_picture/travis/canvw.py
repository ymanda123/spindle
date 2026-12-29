"""The waist and hands cut out of the inked pictures, for painting the finer piece."""
from PIL import Image; import json
C=dict(front=(120,450,480,760),back=(75,450,475,760),left=(130,450,400,760),right=(120,450,390,760)); K={}
for n,c in C.items():
    c=[v*2 for v in c]; u=Image.open(n+'_ink.png').crop(c); a=Image.open(n+'_a.png'); a=a.resize((a.width*2,a.height*2),3).crop(c); s=(u.width*2,u.height*2); u=u.resize(s,3); a=a.resize(s,3); K[n]=max(s)/940; u.save(f'hand/{n}_h.png'); a.save(f'hand/{n}_ha.png')
json.dump(K,open('hand/scale.json','w')); print(K)
