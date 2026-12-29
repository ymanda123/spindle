from see import *; from PIL import ImageDraw
m=trimesh.load('../out/hd_1.ply',process=False); s,f=trimesh.sample.sample_surface(m,5000000,seed=0); N=np.asarray(m.vertex_normals); b=trimesh.triangles.points_to_barycentric(m.triangles[f],s); N=(N[m.faces[f]]*b[...,None]).sum(1)
VW=dict(front=[0,0,0,0,.62,0,-.02],left=[.95,0,0,0,.62,0,-.02],right=[-.95,0,0,0,.62,0,-.02],back=[np.pi,0,0,0,.45,0,-.02])
if __name__=='__main__':
    for k,p in VW.items():
        p=np.array(p); r=cv2.GaussianBlur(rend(p,s,N),(3,3),0); u=np.zeros((960,960,3),np.uint8); q=np.asarray(Image.open(k+'_u.png').convert('RGB'))[:960]; u[:q.shape[0],:q.shape[1]]=((q/255.)**.6*255).astype(np.uint8)
        im=Image.fromarray(np.hstack([u,np.dstack([(r*255).astype(np.uint8)]*3)])); D=ImageDraw.Draw(im)
        for x in range(0,1920,50): D.line([x,0,x,960],fill=(255,255,0) if x%100==0 else (90,90,0)); D.text((x+1,1),str(x%960 if x<960 else x-960) if 1 else '',fill=(0,255,255))
        for y in range(0,960,50):
            D.line([0,y,1920,y],fill=(255,255,0) if y%100==0 else (90,90,0)); D.text((1,y),str(y),fill=(0,255,255)); D.text((961,y),str(y),fill=(0,255,255))
        im.save(f'/tmp/ref/p_{k}.png')
