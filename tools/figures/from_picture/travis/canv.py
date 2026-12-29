from PIL import Image; import json
for d,pre in(('body',''),('head','h')):
    K={}
    for n in('front','back','left','right'):
        h=Image.open(f'{n}_ink.png' if d=='body' else f'{pre}{n}_u.png').convert('RGB'); a=Image.open(f'{pre}{n}_a.png').resize(h.size,3); k=940/max(h.size); s=(round(h.width*k),round(h.height*k)); h.save(f'{d}/{n}_h.png'); a.save(f'{d}/{n}_ha.png'); h.resize(s,Image.LANCZOS).save(f'{d}/{n}_u.png'); a.resize(s,Image.LANCZOS).save(f'{d}/{n}_a.png'); K[n]=1/k
    json.dump(K,open(d+'/scale.json','w')); print(d,K)
