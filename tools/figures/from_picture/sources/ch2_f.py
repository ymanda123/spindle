import cv2,numpy as np
s=open('sims2.py').read().split("S=896;")[0]; exec(s)
f=np.asarray(Image.open('ch2_face.png').convert('RGB')).astype(np.float32); h=np.asarray(Image.open('ch2_21.png').resize((1080,1080),Image.LANCZOS)).astype(np.float32)
yy,xx=np.mgrid[0:1080,0:1080]; m=np.zeros((1080,1080),np.float32); cv2.ellipse(m,(537,500),(128,192),0,0,360,1,-1); m=cv2.GaussianBlur(m,(0,0),14)[...,None]
j=f*m+h*(1-m); al=np.asarray(Image.open('charli_in.png').getchannel('A').crop((240,60,780,600)).resize((1080,1080))); out=(cv2.dilate((al>100).astype(np.uint8),np.ones((13,13)))==0)&(yy<470)&(xx<540); k=cv2.GaussianBlur(out.astype(np.float32),(0,0),3)[...,None]; j=j*(1-k)+np.float32([150,155,160])*k
J=Image.fromarray(np.clip(j,0,255).astype(np.uint8)); J.save('ch2_j.png'); c=J.crop((290,240,790,740)).resize((832,832),Image.LANCZOS); o=[c]
pr='stylized 3d game character, Charli XCX face close up, thick straight flat dark eyebrows, heavy lidded brown eyes, full nude lips, olive skin, small moles, calm bored expression, curly black hair, soft even light'
ng='photo, arched brows, angled brows, angry, heavy makeup, blush, false lashes, big eyes, child, open mouth, deformed, text'
for st,seed in ((.28,4),(.36,11),(.36,3)):
    with torch.autocast('cpu',torch.bfloat16): r=p(prompt=pr,negative_prompt=ng,image=c,strength=st,guidance_scale=6,num_inference_steps=round(12/st),generator=torch.manual_seed(seed)).images[0]
    r.save(f'ch2_f{seed}.png'); o.append(r); print(st,round(time.time()-t),flush=True)
g=Image.new('RGB',(1600,1600)); [g.paste(i.resize((800,800),3),(800*(k%2),800*(k//2))) for k,i in enumerate(o)]; g.save('/tmp/ref/c3.png')
