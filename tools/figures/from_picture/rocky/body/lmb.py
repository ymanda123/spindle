from fit import *; from PIL import ImageDraw
import see
m=trimesh.load('../out/bd_2.ply',process=False); s,f=trimesh.sample.sample_surface(m,3000000,seed=0); N=np.asarray(m.face_normals)[f]; C=json.load(open('cams.json'))
for k in('front','back'):
    r=see.rend(np.array(C[k]),s,N); u=np.asarray(Image.open(k+'_u.png').convert('RGB'))/255.; g=np.zeros((960,960,3)); g[:u.shape[0],:u.shape[1]]=u[:960,:960]**.6
    im=Image.fromarray((np.hstack([g[:,:680],np.dstack([r]*3)[:,:680]])*255).astype(np.uint8)); d=ImageDraw.Draw(im)
    for o in(0,680):
        for v in range(0,960,40): c=(170,110,0) if v%80==0 else (80,55,0); d.line([(o+v,0),(o+v,960)],fill=c) if v<680 else 0; d.line([(o,v),(o+680,v)],fill=c); d.text((o+v+1,1),str(v),fill=(0,255,0)) if v<680 else 0; d.text((o+1,v+1),str(v),fill=(0,255,0))
    im.save(f'/tmp/ref/bl_{k}.png')
