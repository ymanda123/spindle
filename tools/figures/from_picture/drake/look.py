"""The owner's own settings from the figure editor (look.txt), laid on the finished shape and picture. Same formulas as the editor page."""
import re,numpy as np
from collections import defaultdict
def read(p): d=defaultdict(float); d.update({k:int(v)/100 for k,v in re.findall(r'(\w+)=(-?\d+)',open(p).read())}); return d
def ss(a,b,t): t=np.clip((t-a)/(b-a),0,1); return t*t*(3-2*t)
def move(q,v,metal):
    x,y,z=q.T; bump=lambda r:np.where(r<1,(1-np.minimum(r,1)**2)**2,0); X=np.abs(x); sg=np.where(x<0,-1,1); face=ss(.2,.4,z); nx,ny,nz=x.copy(),y.copy(),z.copy()
    f=bump(np.hypot((X-.265)/.30,(y-.216)/.24))*face*~metal; ex=nx-sg*.265; ey=ny-.216; nx+=ex*f*.40*v['eyeSize']+sg*f*.06*v['eyeGap']; ny+=ey*f*(.40*v['eyeSize']+.55*v['eyeOpen'])
    ny+=bump(np.hypot((X-.28)/.36,(y-.35)/.20))*face*~metal*.09*v['brow']
    f=bump(np.hypot(x/.34,(y+.10)/.26))*face; nx+=x*f*.45*v['noseWidth']; nz+=f*.13*v['noseOut']
    f=bump(np.hypot(x/.42,(y+.385)/.20))*face; nx+=x*f*.40*v['mouthWidth']; ny+=(y+.385)*f*.60*v['lips']
    nx+=x*ss(.0,-.45,y)*ss(-.35,.1,z)*.22*v['jaw']; ny+=np.where(y<-.45,np.maximum(y+.45,-.42)*ss(-.15,.25,z)*.60*v['beard'],0)
    ny+=np.where(y>.326,np.minimum(y-.326,.441)*.40*v['forehead'],0)+np.where(y>.767,(y-.767)*.60*v['headTop'],0); nz+=np.where(z<.1,(z-.1)*.28*v['headBack'],0)
    nx*=1+.20*v['headWidth']; k=1+.28*v['headSize']; nx*=k; ny=-.6+(ny+.6)*k; nz=-.1+(nz+.1)*k; a=.24*v['headTilt']; c,s=np.cos(a),np.sin(a); py,pz=ny+.5,nz+.1
    return np.c_[nx,-.5+py*c+pz*s+.16*v['neck'],-.1+pz*c-py*s]-q
APP=np.array([.89,.965,1.015])  # the app's lights are warmer than the editor's: this lands on the colour picked there
def skin(I,head,v):
    r=I[...,0]/np.maximum(I[...,2],.01); l=I.mean(-1); k=np.where(head,ss(1.,1.12,r)*ss(.14,.28,l),ss(1.2,1.45,r)*ss(.16,.30,l))[...,None]
    return (I*(1+k*((1+.35*v['skinLight'])*np.array([1+.10*v['skinWarm'],1,1-.22*v['skinWarm']])*APP-1))).clip(0,1)
