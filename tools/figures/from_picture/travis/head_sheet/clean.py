"""Profiles without the braid that hangs over the face (it becomes a real 3D braid) and without the black top (the figure stays bare-chested)."""
import cv2,numpy as np,json
SC=json.load(open('head/scale.json')); B=dict(left=[(362,95),(412,95),(425,170),(440,260),(455,340),(478,430),(500,508),(470,508),(440,430),(415,340),(395,240),(380,160)],right=[(535,95),(585,95),(570,180),(558,270),(530,360),(510,430),(490,508),(458,508),(478,420),(495,340),(512,260),(528,160)])
T=dict(left=[[(690,720),(748,585),(965,690),(965,720)],[(300,720),(385,655),(402,720)]],right=[[(-5,720),(-5,680),(70,630),(210,590),(262,720)],[(512,720),(538,648),(630,720)]])
for k in B:
    import os; f=f'head/{k}_h.png'; 
    if not os.path.exists(f'head/{k}_h0.png'): cv2.imwrite(f'head/{k}_h0.png',cv2.imread(f)); cv2.imwrite(f'head/{k}_ha0.png',cv2.imread(f'head/{k}_ha.png',0))
    im=cv2.imread(f'head/{k}_h0.png'); a=cv2.imread(f'head/{k}_ha0.png',0); s=SC[k]; m=np.zeros(a.shape,np.uint8); cv2.fillPoly(m,[np.int32(np.array(B[k])*s)],255); sm=cv2.resize(im,None,fx=1/s,fy=1/s,interpolation=cv2.INTER_AREA); mm=cv2.resize(m,sm.shape[1::-1]); y=cv2.inpaint(sm,(mm>60).astype(np.uint8)*255,9,cv2.INPAINT_NS); w=(cv2.GaussianBlur(m,(0,0),2)/255.)[...,None]; r=np.random.default_rng(0).normal(0,2.5,a.shape)[...,None]; im=im*(1-w)+(cv2.resize(y,im.shape[1::-1],interpolation=cv2.INTER_CUBIC)+r)*w; cv2.imwrite(f,im.clip(0,255).astype(np.uint8))
    for t in T[k]: cv2.fillPoly(a,[np.int32(np.array(t)*s)],0)
    cv2.imwrite(f'head/{k}_ha.png',a)
