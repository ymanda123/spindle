"""Writes js/figures.js, the list of artists the app has a figure for."""
import bpy, os, json, hashlib
from artists import LOOKS
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')); T = dict(carti='Playboi Carti', charli='Charli xcx', sza='SZA', mj='Michael Jackson', cole='J. Cole', rocky='A$AP Rocky', savage='21 Savage', cardi='Cardi B', karol='Karol G', youngboy='YoungBoy Never Broke Again', lana='Lana Del Rey', beyonce='Beyoncé', ye='Kanye West', donda='Kanye West (Donda)', pink='PinkPantheress', tate='Tate McRae', tyler='Tyler, The Creator', djo='Djo', juice='Juice WRLD', weeknd='The Weeknd')
rows = []
for id, a in LOOKS.items():
    n = [x for x in a['names'].split('|') if x]; b = open(f'{R}/figures/{id}.bin', 'rb').read(); r = dict(id=id, name=T.get(id) or a.get('title') or n[0].title(), names=n, v=hashlib.md5(b).hexdigest()[:6], rain=a['rain'], beams=[[round(int(c[i:i + 2], 16) / 255, 2) for i in (1, 3, 5)] for c in a['beams']])
    for k in ('moon', 'ball', 'marble', 'size'):
        if a.get(k): r[k] = a[k]
    if a.get('of'): r.update(of=a['of'], album=a['album'], songs=a['songs'].split('|'))
    rows.append(r)
rows.sort(key=lambda r: r['name'].lower()); open(R + '/js/figures.js', 'w').write('// Made by tools/figures/index.py.\nexport const FIGURES = [\n' + ''.join('  ' + json.dumps(r, ensure_ascii=False) + ',\n' for r in rows) + '];\n'); print(len(rows))
