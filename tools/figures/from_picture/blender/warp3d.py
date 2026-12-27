"""Blender: moves every part of the model so that, from the picture's camera, it sits exactly on the picture."""
import os; WK=os.path.join(os.path.abspath(os.environ.get('WORK','work')),'')
import bpy,numpy as np,math
D=np.load(WK+'warp.npz'); C=D['cur']; p=D['p']; R=np.load(WK+'base.npz')['R']
def rx(a): c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a): c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
A=rz(p[2])@rx(p[1])@ry(-p[0])
def look(u):
    x=np.clip((u[:,0]*1024+64)/8,0,C.shape[1]-1.001); y=np.clip((u[:,1]*1024+64)/8,0,C.shape[0]-1.001); i,j=x.astype(int),y.astype(int); a,b=(x-i)[:,None],(y-j)[:,None]; return ((C[j,i]*(1-a)+C[j,i+1]*a)*(1-b)+(C[j+1,i]*(1-a)+C[j+1,i+1]*a)*b)/1024
def move(P):        # P: figure turned to face forward, y up
    q=(P@R)@A.T; w=1/(1-p[3]*q[:,2]); u=np.stack([.5+p[4]*q[:,0]*w+p[5],.5-p[4]*q[:,1]*w+p[6]],1); d=look(u)-u; q[:,0]+=d[:,0]/(p[4]*w); q[:,1]-=d[:,1]/(p[4]*w); return (q@A)@R.T
bpy.ops.wm.open_mainfile(filepath=WK+'scene.blend'); low=9
for o in bpy.data.objects:
    if o.type!='MESH': continue
    n=len(o.data.vertices); v=np.empty(n*3); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); P=np.c_[v[:,0],v[:,2],-v[:,1]]; P=move(P); o.data.vertices.foreach_set('co',np.c_[P[:,0],-P[:,2],P[:,1]].ravel()); o.data.update(); low=min(low,P[:,1].min())
for o in bpy.data.objects:
    if o.type=='MESH': o.data.transform(__import__('mathutils').Matrix.Translation((0,0,-low-.006)))
open(WK+'low.txt','w').write(str(-low-.006)); print('lowest',low); bpy.ops.wm.save_as_mainfile(filepath=WK+'scene.blend')
