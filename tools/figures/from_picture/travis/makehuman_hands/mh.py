"""A MakeHuman body with this build, in this stance. Units of the model, K of them to a metre."""
import sys,numpy as np; sys.path.insert(0,'/home/user/spindle/tools/figures'); from body import *
B=Base(); K=1.36; O=np.array([0,.015,-.17])   # the pelvis in the model
P=B.morph(1.,.55,.74,.40,dict(african=1),{}); BN=[b['name'] for b in B.rig['bones']]
W=np.zeros((B.N,len(BN)))
for j in range(B.J.shape[1]): np.add.at(W,(np.arange(B.N),B.J[:,j]),B.W[:,j])
W/=W.sum(1,keepdims=True); F=B.src[B.idx]
def body(spec): ps=pose(B,P,spec); return apply(ps,P,W)*K+O,ps
def m(p): return (np.array(p,float)-O)/K
if __name__=='__main__':
    print(BN); ps=pose(B,P,{}); 
    for n in('pelvis','spine_01','spine_02','spine_03','neck_01','head','clavicle_l','upperarm_l','lowerarm_l','hand_l','middle_01_l','thigh_l','calf_l','foot_l'): print(n,(ps['H'][ps['n'][n]]-ps['o']).round(3))
    print(len(P),len(B.idx),(P/10).min(0),(P/10).max(0))
