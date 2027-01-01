import sys; from rembg import remove,new_session; from PIL import Image; import numpy as np
s=new_session('birefnet-portrait')
for k in sys.argv[1:]:
    u=Image.open(k+'_u.png').convert('RGB'); v=Image.fromarray(((np.asarray(u)/255.)**.7*255).astype(np.uint8)); remove(v,session=s,only_mask=True).save(k+'_a.png'); print(k,u.size,flush=True)
