# the app looks down at the figure, so the head tips back to meet the eye: all of the head turns as one piece, the neck bends, hair on the shoulders stays
TILT=.31; pv=np.array([0,.655,-.02]); lo_y=.597+.02*np.clip((-V3[:,2]-.02)/.05,0,1); tw=np.clip((V3[:,1]-lo_y)/.052,0,1); tw=tw*tw*(3-2*tw); an_=-TILT*tw; ca,sa=np.cos(an_),np.sin(an_)
def rx(q): return np.stack([q[:,0],q[:,1]*ca-q[:,2]*sa,q[:,1]*sa+q[:,2]*ca],-1)
V3=rx(V3-pv)+pv; N3=rx(N3)
