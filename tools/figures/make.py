"""python make.py [--preview] [ids...]: builds figures/*.bin for the app."""
import bpy, sys, os, time, json, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from artists import *
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../figures')); os.makedirs(OUT, exist_ok=True)
pv = '--preview' in sys.argv; ids = [i for i in sys.argv[1:] if i[0] != '-'] or [i for i in LOOKS if i not in ('mj', 'lana')]  # those two come from pictures, see from_picture/
for id in ids:
    t = time.time(); a = dict(LOOKS[id]); L = Dressed(a, zlib.crc32(id.encode()) % 9999); m = L.f.finish(); V = m['V']; V[:, 1] -= np.percentile(V[:, 1], .2); V[:, 2] -= .16
    if '--draft' in sys.argv: m['AO'] = np.ones(len(V))
    else: m['AO'] = occlusion(m)
    n, f = write(m, f'{OUT}/{id}.bin'); print(id, n, f, m['sheet'].size, os.path.getsize(f'{OUT}/{id}.bin') // 1024, 'KB', round(V[:, 1].max(), 2), round(time.time() - t, 1), 's', flush=True)
    if pv: preview(m, f'/tmp/ref/{id}_a.jpg', ((.35, .78, 2.5), (0, .52, .05), 20), (260, 330), 6)
