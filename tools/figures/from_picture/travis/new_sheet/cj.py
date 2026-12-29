from PIL import Image
g=Image.new('RGB',(2400,1700),(0,140,0))
for i,n in enumerate(('front','back','left','right')):
    for j,p in enumerate(('','h')): u=Image.open(p+n+'_u.png').convert('RGB'); a=Image.open(p+n+'_a.png').convert('L').resize(u.size); f=(1050/u.height if j==0 else 600/max(u.size)); z=(int(u.width*f),int(u.height*f)); g.paste(u.resize(z),(600*i,1050*j),a.resize(z))
g.save('c.jpg')
