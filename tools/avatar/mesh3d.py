import numpy as np,struct,json,cv2,re,os,sys
from skimage.measure import marching_cubes
import fast_simplification as fs
sys.path.insert(0,'/tmp/av')
from body3d import *
R='../../';OUT=R+'models/';os.makedirs(OUT,exist_ok=True)
def grid(x,y,z,v):
    ax=[np.arange(a,b+v,v,dtype=np.float32) for a,b in(x,y,z)];return list(np.meshgrid(*ax,indexing='ij'))+[(x[0],y[0],z[0])]
def surf(f,o,v,keep=None):
    if f.min()>=0 or f.max()<=0: raise SystemExit('empty field')
    p,t,_,_=marching_cubes(f,0,spacing=(v,)*3);p=p+np.array(o)
    if keep and len(t)>keep: p,t=fs.simplify(p.astype(np.float32),t.astype(np.int32),target_count=keep)
    return p,t
def normals(p,t):
    n=np.zeros_like(p);q=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]])
    for i in range(3): np.add.at(n,t[:,i],q)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-6)
def outward(p,t,fn):
    n=normals(p,t);e=1.5;c=p[::7];d=fn(*(c+n[::7]*e).T)-fn(*(c-n[::7]*e).T);return (t[:,::-1],-n) if np.median(d)<0 else (t,n)
def pack(name,p,n,t,uv=None,col=None):
    "header: vertices, triangles, flags; then int16 xyz(*32), int8 normal+pad, optional uint16 uv, optional uint8 rgba, uint32/uint16 index"
    nv=len(p);b=struct.pack('<4sIII',b'MWR1',nv,len(t),(1 if uv is not None else 0)|(2 if col is not None else 0))
    q=np.zeros((nv,4),np.int16);q[:,:3]=np.clip(np.round(p*32),-32768,32767);b+=q.tobytes();m=np.zeros((nv,4),np.int8);m[:,:3]=np.round(n*127);b+=m.tobytes()
    if uv is not None: b+=np.uint16(np.clip(uv,0,1)*65535).tobytes()
    if col is not None: b+=np.uint8(np.clip(col,0,1)*255).tobytes()
    b+=t.astype(np.uint16 if nv<65536 else np.uint32).tobytes();open(OUT+name,'wb').write(b);return len(b)
