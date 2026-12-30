import sys; sys.argv=['up.py','none_']
src=open('up.py').read().split('A,B=[')[0]; exec(src); import numpy as np
from PIL import Image
A=Image.open('ref/s2.jpg').convert('RGB'); B=Image.open('ref/s1.jpg').convert('RGB'); H=1440
BX=dict(hfront=(A,(70,28,278,318),0),hback=(A,(402,28,610,318),0),hleft=(A,(716,28,986,318),0),hright=(A,(1030,28,1300,318),0),htop=(A,(730,415,950,700),0),hq=(A,(48,400,298,690),0),c7=(B,(20,508,430,728),3),c8=(B,(500,508,840,728),3))
import os
for k,(S,b,m_) in BX.items():
    c=S.crop(b); u=x4(c); s=m_ or H/290
    if s>4: u=x4(u.resize((round(c.width*s/4)+0,round(c.height*s/4)),Image.LANCZOS)) if 0 else u
    u=u.resize((round(c.width*s),round(c.height*s)),Image.LANCZOS); u.save(f'{k}_u.png'); print(k,u.size,flush=True)
