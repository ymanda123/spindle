import sys; from vw import *; from PIL import ImageDraw
from trimesh import load
c=[float(v) for v in sys.argv[2].split(',')]; w=float(sys.argv[3]); S=900; o=[]
for y in (0,1.57):
    a=cam(y,0,c,w,S,S); im=Image.fromarray(a); d=ImageDraw.Draw(im); cc=c[0] if y==0 else -c[2]
    for k in range(-60,61):
        q=k*.05; px=((q-cc)/w+.5)*S; py=(.5-(q-c[1])/w)*S
        if 0<px<S: d.line([(px,0),(px,S)],fill=(255,200,0) if k%2==0 else (120,90,0)); d.text((px+2,2),f'{q if y==0 else -q:.2f}',fill=(0,255,0))
        if 0<py<S: d.line([(0,py),(S,py)],fill=(255,200,0) if k%2==0 else (120,90,0)); d.text((2,py+2),f'{q:.2f}',fill=(0,255,0))
    o.append(np.asarray(im))
Image.fromarray(np.hstack(o)).save(sys.argv[1])
