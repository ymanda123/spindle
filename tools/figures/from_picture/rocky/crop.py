from PIL import Image
import glob
S=Image.open(glob.glob('sheet.jpeg')[0]).convert('RGB'); print(S.size); f=S.width/1344
B=dict(front=(10,30,334,343),back=(339,30,670,343),left=(675,30,1006,343),right=(1011,30,1343,343),top=(10,380,334,720),q=(675,390,1006,720),hshot=(1020,384,1343,720))
for k,b in B.items(): S.crop([int(v*f) for v in b]).save(f'raw/{k}.png')
