"""rigs_raw.json (all joints.py outputs merged) + hand marks for figures made from pictures (E: eyes, mouth, nose; B: joints) -> js/rigs.js"""
import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"../../.."))
import json,struct,numpy as np
from scipy.spatial import cKDTree
raw=json.load(open('rigs_raw.json')); out={}
def load(id):
    b=open(f'{ROOT}/figures/{id}.bin','rb').read(); tag,n,m,big=struct.unpack('4I',b[:16]); return np.cumsum(np.frombuffer(b,np.int16,n*3,16).reshape(3,n).astype(int),1).astype(np.int16).T*1e-4
def frame(eL,eR,mouth,nose,flat=None):
    """canonical head: eyes at y .216 and x +-.265, mouth y -.372, nose tip z .89"""
    eL,eR,mouth,nose=map(np.array,(eL,eR,mouth,nose)); mid=(eL+eR)/2; X=eL-eR; g=np.linalg.norm(X)/2; X=X/np.linalg.norm(X); Y=mid-mouth; Y-=X*(Y@X); h=np.linalg.norm(Y); Y/=h; Z=np.cross(X,Y); sx,sy=g/.265,h/.588; sz=(sx+sy)/2
    o=mid-Y*.216*sy; o=o+Z*((nose-o)@Z-.89*sz); return [round(float(v),4) for v in np.r_[o,X*sx,Y*sy,Z*sz]]
J=('pelvis','neck_01','upperarm_l','lowerarm_l','hand_l','middle_01_l','upperarm_r','lowerarm_r','hand_r','middle_01_r','thigh_l','calf_l','foot_l','ball_l','thigh_r','calf_r','foot_r','ball_r')
for id,r in raw.items():
    R,h,c=np.array(r['R']),np.array(r['h']),np.array(r['c']); w=lambda q:(np.array(q)*h)@R.T+c; ex,ey=r['eye']
    out[id]=dict(h=frame(w([ex,ey,.8]),w([-ex,ey,.8]),w([0,-.545,.8]),w([0,-.316,1.])),j=[round(v,3) for k in J for v in r['j'][k]])
# front view marks (x,y): left eye, right eye, mouth, nose tip
E=dict(drake=((0,.752),(-.0315,.752),(-.0155,.723),(-.0155,.738)),travis=((.0165,.74),(-.0165,.74),(0,.708),(0,.723)),wayne=((.0275,.738),(-.0065,.735),(.0155,.705),(.015,.724)),
 mj=((-.048,.709),(-.109,.716),(-.070,.660),(-.058,.684)),charli=((.014,.903),(-.042,.903),(-.019,.847),(-.020,.880)),donda=((.0247,.694),(-.026,.694),(-.0007,.634),(-.0007,.663)),doja=((.015,.659),(-.022,.659),(-.006,.623),(-.006,.640)),lana=((.0353,.766),(-.0233,.767),(.0047,.711),(.0113,.734)))
B=dict(
 drake=[(-.016,.40,-.045),(-.016,.675,-.05),(.07,.635,-.045),(.135,.53,.0),(.12,.585,.055),(.085,.635,.10),(-.105,.635,-.05),(-.135,.51,-.065),(-.133,.395,-.03),(-.13,.35,-.015),(.03,.38,-.045),(.045,.23,-.045),(.05,.07,-.06),(.055,.025,.02),(-.065,.38,-.045),(-.08,.23,-.045),(-.09,.07,-.06),(-.095,.025,.02)],
 travis=[(0,.42,-.02),(0,.68,-.02),(.085,.64,-.025),(.115,.52,-.02),(.095,.42,.035),(.055,.37,.055),(-.085,.64,-.025),(-.115,.52,-.02),(-.09,.42,.035),(-.05,.37,.055),(.045,.39,-.015),(.065,.23,-.01),(.075,.07,-.03),(.09,.025,.05),(-.045,.39,-.015),(-.065,.23,-.01),(-.075,.07,-.03),(-.09,.025,.05)],
 wayne=[(.012,.40,-.02),(.02,.665,-.03),(.105,.62,-.04),(.125,.50,-.03),(.08,.41,.04),(.035,.375,.055),(-.075,.62,-.04),(-.09,.50,-.03),(-.055,.40,.04),(-.01,.375,.055),(.055,.37,-.02),(.07,.22,-.005),(.075,.07,-.03),(.10,.025,.06),(-.045,.37,-.02),(-.065,.22,-.005),(-.08,.07,-.03),(-.11,.025,.06)],
 donda=[(0,.24,-.01),(0,.60,.005),(.165,.53,-.01),(.22,.37,.01),(.30,.235,.07),(.35,.18,.11),(-.165,.53,-.01),(-.22,.37,.01),(-.30,.235,.07),(-.35,.18,.11),(.08,.22,.0),(.15,.07,.15),(.11,.07,-.12),(.09,.07,-.18),(-.08,.22,.0),(-.15,.07,.15),(-.11,.07,-.12),(-.09,.07,-.18)],
 doja=[(.012,.383,.036),(-.003,.594,.129),(.097,.572,.110),(.186,.494,.099),(.206,.451,.206),(.215,.431,.265),(-.099,.568,.099),(-.162,.487,.021),(-.203,.512,.147),(-.225,.527,.191),(.071,.357,.029),(.152,.217,.232),(.219,.069,-.045),(.226,.013,.007),(-.058,.365,.036),(-.188,.224,.129),(-.195,.069,.010),(-.232,.013,.066)],
 mj=[(-.17,.12,-.25),(-.13,.60,-.17),(.0,.53,-.17),(.13,.40,-.08),(.26,.24,.10),(.33,.18,.17),(-.28,.53,-.14),(-.24,.34,.03),(-.06,.50,.05),(.0,.55,.01),(-.08,.11,-.20),(.27,.12,.10),(-.03,.05,.22),(-.09,.03,.30),(-.25,.11,-.20),(-.10,.37,.17),(.05,.09,.29),(.15,.05,.35)],
 lana=[(-.02,.14,-.10),(0,.61,-.06),(.15,.57,-.06),(.22,.42,.02),(.31,.23,.12),(.38,.17,.17),(-.18,.57,-.03),(-.19,.44,.13),(-.07,.40,.26),(-.04,.34,.28),(.08,.14,-.06),(.30,.15,.10),(-.05,.05,.25),(-.12,.03,.30),(-.10,.14,-.06),(-.13,.33,.18),(-.12,.08,.35),(-.06,.02,.42)],
 charli=[(-.02,.50,-.22),(-.02,.78,-.37),(.12,.74,-.38),(.25,.85,-.36),(.10,.97,-.38),(.06,1.03,-.38),(-.17,.72,-.36),(-.29,.62,-.22),(-.24,.75,-.12),(-.22,.80,-.10)])
# how far the figure's own body reaches past its joints before the furniture starts
CUT=dict(charli=.09)
for id,e in E.items():
    P=load(id); f=P[P[:,2]>np.percentile(P[:,2],2)] if id!='charli' else P
    def z(p,r=.004 if id in('drake','travis','wayne') else .008):
        k=np.hypot(P[:,0]-p[0],P[:,1]-p[1])<r; c=B[id][1][2]; s=.09 if r<.005 else .25; k&=abs(P[:,2]-c)<s; return [p[0],p[1],float(np.percentile(P[k][:,2],97))]
    h=frame(*map(z,e)); print(id,[ [round(v,3) for v in z(p)] for p in e],h)
    out[id]=dict(h=h,j=[v for p in B[id] for v in p]);
    if id in CUT: out[id]['cut']=CUT[id]
s='// Where the face and the joints are on every figure, for js/shape.js. h: middle of the head, then its side, up and forward directions.\n// j: pelvis, neck, left shoulder, elbow, wrist, hand, right ones, left hip, knee, ankle, toes, right ones.\nexport const RIGS = {\n'+''.join(f'  {k}: {json.dumps(v,separators=(",",":"))},\n' for k,v in sorted(out.items()))+'};\n'
open(f'{ROOT}/js/rigs.js','w').write(s); print(len(out),len(s)); print('weeknd',out['weeknd'])
