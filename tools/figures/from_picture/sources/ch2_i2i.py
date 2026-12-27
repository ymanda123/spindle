s=open('sims2.py').read().split("S=896;")[0]; exec(s)
S=896; c=Image.open('ch2_draw.png').convert('RGB').resize((S,S),Image.LANCZOS)
pr='stylized 3d game character portrait of Charli XCX, long loose curly black hair with pale blonde ends, thick straight dark natural eyebrows, heavy lidded brown eyes, full nude lips, soft face, calm relaxed expression, white crew neck t-shirt, one hand behind head, soft even light, plain grey background'
ng='photo, arched brows, angry, heavy makeup, blush, false lashes, cleavage, nude, child, open mouth, hat, headphones, deformed, text, extra fingers'
o=[c]
for st,seed in ((.42,4),(.5,11),(.5,21)):
    with torch.autocast('cpu',torch.bfloat16): h=p(prompt=pr,negative_prompt=ng,image=c,strength=st,guidance_scale=6.5,num_inference_steps=round(15/st),generator=torch.manual_seed(seed)).images[0]
    h.save(f'ch2_{seed}.png'); o.append(h); print(st,round(time.time()-t),flush=True)
g=Image.new('RGB',(1600,1600)); [g.paste(i.resize((800,800),3),(800*(k%2),800*(k//2))) for k,i in enumerate(o)]; g.save('/tmp/ref/c2.png')
