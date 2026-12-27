"""The figure made from the picture, turned to face forward: base.py <figure.bin> <turn>"""
import os; W=os.path.join(os.path.abspath(os.environ.get('WORK','work')),'')
import sys; from load import *
V,N,mt,uv,ao,F,T=load(sys.argv[1]); y=-float(sys.argv[2]); c,s=np.cos(-y),np.sin(-y); R=np.array([[c,0,s],[0,1,0],[-s,0,c]])
P=V@R.T; Nb=N@R.T; np.savez(W+'base.npz',P=P,N=Nb,uv=uv,F=F,R=R); Image.fromarray(T).save(W+'base.png')
