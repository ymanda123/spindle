"""How the face and body move from the first shape to the one in the photos. One smooth field, so jewellery, teeth and braids can follow it."""
import numpy as np
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); G=lambda v,s:np.exp(-(v/s)**2)
def face(H):
    x,y,z=H.T; ax=np.abs(x+.01); fr=ss(.0,.42,z); d=np.zeros_like(H); xc=x+.01
    d[:,1]+=fr*np.interp(y,[-.95,-.76,-.62,-.44,-.30,-.10,-.02,.045,.14,.24],[0,-.02,-.066,-.066,-.052,-.030,-.032,-.036,-.012,0])
    lip=ss(.55,.66,z)*(1-ss(.10,.21,ax)); d[:,2]+=lip*(.030*G(y+.028,.038)); d[:,2]+=ss(.42,.55,z)*(1-ss(.12,.22,ax))*.024*G(y+.362,.040)
    d[:,0]-=xc*.15*ss(-.52,-.40,y)*(1-ss(-.02,.03,y))*(1-ss(.22,.33,ax))*ss(.35,.5,z)   # a narrower, taller mouth
    side=ss(.20,.30,ax); d[:,0]+=xc*side*fr*(.045*G(y-.10,.09)-.075*G(y+.14,.13)-.05*ss(-.25,-.45,y)*(1-ss(-.62,-.8,y)))   # cheekbones out, cheeks in, jaw tapers
    d[:,0]-=xc*.085*ss(.36,.60,y)*(1-ss(.85,1.0,y))*ss(.15,.45,z)*ss(.1,.3,ax)      # forehead rounds off at the top
    return H+d
def smax(a,b,k): h=np.clip(.5+.5*(a-b)/k,0,1); return b+(a-b)*h+k*h*(1-h)
def nose(H,top=(.17,.235)):
    """The nose from the front and side photos: broad round tip, full wings, straight broad bridge."""
    x,y,z=H[:,0]+.010,H[:,1],H[:,2]; ax=np.abs(x)
    el=lambda xc,yc,rx,ry,zc,rz: np.where((q:=1-((x-xc)/rx)**2-((y-yc)/ry)**2)>0,zc+rz*np.sqrt(np.maximum(q,0)),.60)
    base=.768-.9*np.maximum(ax-.02,0)**1.5; zr=np.interp(y,[.0,.045,.07,.10,.13,.16,.20,.25],[.80,.872,.880,.864,.840,.812,.774,.770]); br=zr-.5*x**2/np.interp(y,[.05,.12,.2],[.050,.034,.030]); br=np.where(y>.035,br,.6)
    T=smax(el(0,.048,.073,.058,.812,.088),br,.024); w=np.maximum(el(.092,.034,.047,.043,.770,.076),el(-.092,.034,.047,.043,.770,.076)); T=smax(T,w,.022); T=smax(T,base,.014)
    T-=.034*np.maximum(G(x-.047,.022)*G(y-.004,.010),G(x+.047,.022)*G(y-.004,.010))
    k=(1-ss(.145,.18,ax))*ss(-.040,-.020,y)*(1-ss(*top,y))*ss(.62,.66,z); O=H.copy(); O[:,2]=z+(T-z)*k; return O
S=np.array([[.262,.40,-.115],[.270,.28,-.085],[.262,.20,-.085],[.258,.145,-.06],[.225,.07,-.01],[.184,0,.055],[.146,-.05,.135]]); RAD=[.115,.105,.10,.10,.095,.085,.08]; WT=[.05,.12,.13,.13,.12,.09,0]
def body(X):
    Y=X.copy(); x,y,z=X.T; sg=np.where(x<0,-1.,1.); P=np.c_[np.abs(x),y,z]; best=np.full(len(X),9.); foot=P.copy(); w=np.zeros(len(X))
    for i in range(len(S)-1):
        a,b=S[i],S[i+1]; u=b-a; t=np.clip(((P-a)@u)/(u@u),0,1); q=a+t[:,None]*u; d=np.linalg.norm(P-q,axis=1); r=RAD[i]+(RAD[i+1]-RAD[i])*t; k=d<best; best[k]=d[k]; foot[k]=q[k]; w[k]=((WT[i]+(WT[i+1]-WT[i])*t)*(1-ss(r*1.02,r*1.35,d)))[k]
    w*=ss(.13,.19,np.abs(x))*(1-ss(.40,.46,y)); Z=P-(P-foot)*w[:,None]; k=ss(.20,.34,y)*(1-ss(.52,.60,y))*ss(.15,.30,np.abs(x)); Z[:,0]-=.020*k*ss(.15,.33,np.abs(x))
    k2=ss(.33,.42,y)*(1-ss(.50,.56,y))*ss(.17,.28,np.abs(x)); Z[:,1]-=.010*k2; Y[:,0]=sg*Z[:,0]; Y[:,1]=Z[:,1]; Y[:,2]=Z[:,2]; return Y
def move(X,R,s,t):
    H=(X-t)@R/s; k=(H[:,1]>-1.0)&(H[:,2]>0); Y=X.copy(); Y[k]+=s*(face(H[k])-H[k])@R.T; k=X[:,1]<.60; Y[k]=body(Y[k]); return Y
