"""Makes figures lighter to download and hold: python slim.py <figure.bin> ... (rewrites each file).
Drops points no triangle uses, limits the picture to 2048 px, and packs the numbers as steps from one to the next (FIG2), which the web server's gzip shrinks far better."""
import sys,struct,io,gzip,numpy as np
from PIL import Image
pad=lambda x:x+b'\0'*(-len(x)%4)
def read(b):
    tag,n,m,big=struct.unpack('<4sIII',b[:16]); assert tag==b'FIG1',tag; at=16
    def take(t,k):
        nonlocal at
        a=np.frombuffer(b,t,k,at); at+=(a.nbytes+3)&~3; return a
    return take('<i2',n*3).reshape(-1,3),take('i1',n*4).reshape(-1,4),take('<u2',n*2).reshape(-1,2),take('u1',n),take('<u4' if big else '<u2',m).astype(np.int64),b[at:]
def step(a): a=a.astype(np.int64); return np.diff(a,axis=0,prepend=np.zeros_like(a[:1]))
def slim(b,size=2048,q=88):
    p,nor,uv,ao,idx,pic=read(b)
    # keep the points in the order the triangles meet them
    u,first,inv=np.unique(idx,return_index=True,return_inverse=True); o=np.argsort(first); rank=np.empty(len(o),np.int64); rank[o]=np.arange(len(o)); keep=u[o]; idx=rank[inv.reshape(-1)]; p,nor,uv,ao=p[keep],nor[keep],uv[keep],ao[keep]
    im=Image.open(io.BytesIO(pic))
    if im.width>size: im=im.resize((size,round(im.height*size/im.width)),Image.LANCZOS); f=io.BytesIO(); im.save(f,'WEBP',quality=q,method=6); pic=f.getvalue()
    big=int(len(p)>65535); parts=[step(p).T.astype('<i2'),step(nor).T.astype('i1'),step(uv).T.astype('<i2'),step(ao).astype('i1'),step(idx).astype('<i4' if big else '<i2')]
    return struct.pack('<4sIII',b'FIG2',len(p),len(idx),big)+b''.join(pad(np.ascontiguousarray(x).tobytes()) for x in parts)+pic
def check(a,b):
    """the packed file holds the same triangles"""
    p,nor,uv,ao,idx,_=read(a); _,n,m,big=struct.unpack('<4sIII',b[:16]); at=16
    def take(t,k):
        nonlocal at
        x=np.frombuffer(b,t,k,at); at+=(x.nbytes+3)&~3; return x
    P=np.cumsum(take('<i2',n*3).reshape(3,-1),1,dtype=np.int16).T; N=np.cumsum(take('i1',n*4).reshape(4,-1),1,dtype=np.int8).T; U=np.cumsum(take('<i2',n*2).reshape(2,-1),1,dtype=np.uint16).T; A=np.cumsum(take('i1',n),dtype=np.uint8); I=np.cumsum(take('<i4' if big else '<i2',m),dtype=np.uint32 if big else np.uint16).astype(int)
    return all((x[idx]==y[I]).all() for x,y in((p,P),(nor,N),(uv,U),(ao,A)))
if __name__=='__main__':
    z=lambda b:len(gzip.compress(b,6)); t0=t1=0
    for f in sys.argv[1:]:
        a=open(f,'rb').read()
        if a[:4]!=b'FIG1': print(f,'already packed'); continue
        b=slim(a); assert check(a,b),f; open(f,'wb').write(b); t0+=z(a); t1+=z(b); print(f.split('/')[-1],len(a)//1024,'->',len(b)//1024,'KB; on the wire',z(a)//1024,'->',z(b)//1024,'KB')
    print('all on the wire',t0//1024,'->',t1//1024,'KB')
