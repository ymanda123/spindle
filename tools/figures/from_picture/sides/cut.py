import sys,numpy as np,onnxruntime as o,time
from PIL import Image
from rembg import new_session,remove
import rembg
so=o.SessionOptions()
so.enable_cpu_mem_arena=False; so.enable_mem_pattern=False
S=new_session(sys.argv[1],sess_opts=so) if 0 else new_session(sys.argv[1])
S.inner_session=o.InferenceSession(S.inner_session._model_path,sess_options=so,providers=['CPUExecutionProvider'])
for k in sys.argv[2:]:
    r=Image.open(k+'_u.png'); g=Image.fromarray(np.clip((np.asarray(r)/255.)**.55*255,0,255).astype(np.uint8)); remove(g,session=S).split()[3].save(k+'_a.png'); print(k,flush=True)
