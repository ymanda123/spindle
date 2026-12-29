"""Forearms and hands from MakeHuman, both fists closed round a microphone. Out: hands.npz (model units), wrists.json"""
from mh import *; from scipy.optimize import minimize,least_squares; import json
H0=pose(B,P,{}); n=H0['n']; bn=B.rig['bones']; par=[b['parent'] for b in bn]
at=lambda e: P[B.rig['cubes'][e['cube']]].mean(0) if 'cube' in e else P[e['mean']].mean(0) if 'mean' in e else P[list(e.values())[0]].mean(0)
HH=np.array([at(b['head']) for b in bn])/10; TT=np.array([at(b['tail']) for b in bn])/10
EL=np.array([.255,.150,-.075]); WR=np.array([.118,-.055,.165])           # elbow and wrist, left; the right mirrors it
AX=unit([-.10,.74,.66]); C0=np.array([-.004,-.090,.232]); RM=.0165*K     # the microphone's axis, a point on it between the fists, its radius
def limb(side,wr,h,q):
    """bones of one arm from the elbow on, wrist where it should be, hand pointing along h with the palm along q"""
    s=1 if side=='l' else -1; R=np.tile(np.eye(3),(len(bn),1,1)); X=np.zeros((len(bn),3)); e,w=n['lowerarm_'+side],n['hand_'+side]
    el=EL*[s,1,1]; f=wr-el; r0=HH[w]-HH[e]; pal=np.cross(TT[w]-HH[w],HH[n['index_01_'+side]]-HH[n['pinky_01_'+side]]); pal=unit(pal if pal[1]<0 else -pal)
    R[w]=frame(h,q)@frame(TT[w]-HH[w],pal).T; X[w]=wr/K; 
    # the forearm turns half way with the hand
    ra=frame(f,q)@frame(r0,pal).T; rb=frame(f,[0,0,1])@frame(r0,[0,0,1]).T; R[e]=ra; X[e]=wr/K-ra@(HH[w]-HH[e]); return R,X,pal
def chain(R,X,nm,rots):
    for k,r in enumerate(rots,1): i=n[nm%k]; p=par[i]; R[i]=R[p]@r; X[i]=X[p]+R[p]@(HH[i]-HH[p])
    return X[i]+R[i]@(TT[i]-HH[i])
def dist(p): v=p*K-C0; a=v@AX; return np.linalg.norm(v-a*AX),a,unit(v-a*AX)
def grip(side,lv,roll,s):
    ah=np.array([-s,0,0.]); # the hand runs across the handle, palm to the handle
    h=unit(np.array([-s*.80,-.10,.45])); h=unit(h-AX*(h@AX)*.92); q=np.cross(h,AX)*(1 if s<0 else -1); q=unit(q)
    if (q@np.array([0,0,1.]))>0: q=-q
    c=C0+AX*lv; pw=.0150*K+RM; wr=c-h*.078*K-q*pw; R,X,pal=limb(side,wr,h,q); print(side,'wrist',wr.round(3),'h',h.round(2),'q',q.round(2))
    for f,rf in(('index',.0085),('middle',.0088),('ring',.0082),('pinky',.0072)):
        nm=f+'_%02d_'+side; ds=[unit(np.cross(unit(TT[n[nm%k]]-HH[n[nm%k]]),pal)) for k in(1,2,3)]; tr=RM+rf*K
        def res(a): 
            ch=[rot(d,x) for d,x in zip(ds,a)]; out=[]
            for k in(1,2,3): i=n[nm%k]; p=par[i]; R[i]=R[p]@ch[k-1]; X[i]=X[p]+R[p]@(HH[i]-HH[p]); e=X[i]+R[i]@(TT[i]-HH[i]); m_=(X[i]+e)/2; out+=[(dist(e)[0]-tr)*30,(dist(m_)[0]-tr)*20]
            return np.r_[out,(a-np.array([.95,1.25,.7]))*.10]
        a=least_squares(res,[.9,1.2,.7],bounds=([-.1,.2,.1],[1.65,1.8,1.3])).x; res(a); print(f,a.round(2),end=' ')
    # the thumb closes over the other side
    nm='thumb_%02d_'+side; ti=n['index_02_'+side]; ai=dist(X[ti])[1]; tgt=C0+AX*(ai+.004*K)+(RM+.0105*K)*unit(q*.75+h*.65); 
    def rt(a):
        v=a.reshape(3,3); e=chain(R,X,nm,[rot(w,np.linalg.norm(w)) if np.linalg.norm(w)>1e-6 else np.eye(3) for w in v]); o=[(e*K-tgt)*25]
        for k in(1,2,3): i=n[nm%k]; ee=X[i]+R[i]@(TT[i]-HH[i]); o.append([min(0,dist((X[i]+ee)/2)[0]-RM-.0105*K)*40,min(0,dist(ee)[0]-RM-.0095*K)*40])
        return np.r_[np.concatenate([np.ravel(z) for z in o]),a*.16]
    a=least_squares(rt,np.r_[np.zeros(9)+.01]).x; rt(a); print('thumb',np.linalg.norm(a.reshape(3,3),axis=1).round(2))
    idx=[i for i in range(len(bn)) if bn[i]['name'].endswith('_'+side) and bn[i]['name'].split('_')[0] in('lowerarm','hand','index','middle','ring','pinky','thumb')]
    w=W.copy(); w=w[:,idx]; tot=w.sum(1); keep=tot>.45; w/=np.maximum(tot,1e-6)[:,None]; V=np.zeros_like(P)
    for j,i in enumerate(idx): V+=w[:,j:j+1]*((P/10-HH[i])@R[i].T+X[i])
    # twist runs out towards the elbow by itself: the forearm keeps the hand's roll
    vk=np.zeros(B.N,bool); vk[:]=keep; g=F[vk[F].all(1)]; return V*K,g,wr,glove(side)
def glove(side):
    """1 where a fingerless glove sits: hand, first finger bones, a short cuff"""
    g=np.zeros(B.N)
    for j,b in enumerate(bn):
        nm=b['name']
        if nm in['hand_'+side]+[f'{f}_01_{side}' for f in('index','middle','ring','pinky','thumb')]: g+=W[:,j]
        if nm=='thumb_02_'+side: g+=.3*W[:,j]
    w=n['hand_'+side]; ax=unit(HH[w]-HH[n['lowerarm_'+side]]); c=(P/10-HH[w])@ax; m_=W[:,n['lowerarm_'+side]]>.3; g=np.where(m_,np.clip(.5+(c+.018)/.012,0,1),g); return g.clip(0,1) if side=='r' else g*0
if __name__=='__main__':
    out=[]; J={}; U_=np.zeros((B.N,2)); U_[B.src]=B.uv
    for side,lv,s in(('r',.062,-1),('l',-.062,1)): V,g,wr,gl=grip(side,lv,0,s); u=np.unique(g); mp=np.full(len(V),-1); mp[u]=np.arange(len(u)); out.append((V[u],mp[g],s,U_[u],gl[u])); J[str(s)]=wr.tolist()
    np.savez('hands.npz',**{f'{k}{i}':v for i,(a,b,s,u,gl) in enumerate(out) for k,v in(('V',a),('F',b),('U',u),('G',gl))},ax=AX,c=C0,rm=RM,wr=np.array([J['-1'],J['1']])); print([o[0].shape for o in out])
