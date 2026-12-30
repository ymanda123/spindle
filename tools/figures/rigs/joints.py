"""python joints.py out.json ids...: joints and head frame of the figures made by make.py (needs bpy, AVATAR_ASSETS)."""
import sys,types,json,zlib,traceback
import os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))

import bpy
import numpy as np
from artists import *
import looks, struct
FIN=[]
def one(id):
    a=dict(LOOKS[id]); L=Dressed(a,zlib.crc32(id.encode())%9999); m=L.f.finish(); V=m['V']; dy=-(V[:,1].min() if a.get('lean') else np.percentile(V[:,1],.2)); dz=-(.19 if a.get('lean') else .16); d=np.array([0,dy,dz])
    n=L.ps['n']; H=lambda k:(L.ps['X'][n[k]]+d).round(4).tolist()
    top=(V[:,1]+dy).max()
    hd=L.hd; q=(L.P[hd]/10-L.c)/L.h
    return dict(j={k:H(k) for k in ('pelvis','spine_02','neck_01','head','upperarm_l','lowerarm_l','hand_l','middle_01_l','upperarm_r','lowerarm_r','hand_r','middle_01_r','thigh_l','calf_l','foot_l','ball_l','thigh_r','calf_r','foot_r','ball_r')},c=(L.head([0,0,0])+d).tolist(),R=L.hR.tolist(),h=L.h.tolist(),eye=[float(x) for x in L.eye],top=float(top),n=len(V)), (hd,q)
if __name__=='__main__':
    ids=sys.argv[2:]; out={}
    for id in ids:
        try:
            r,(hd,q)=one(id); out[id]=r; print(id,r['top'],r['n'],flush=True)
        except Exception: traceback.print_exc(); print('FAIL',id,flush=True)
    json.dump(out,open(sys.argv[1],'w'))
