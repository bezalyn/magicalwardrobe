# Cuts out each garment and warps it onto the avatar (560x1000 space, rendered at 1.6x). Writes worn/*.webp + table
import cv2,numpy as np,json,re,os,sys
from scipy.interpolate import RBFInterpolator
R='../../';S=2.4;W,H=int(560*S),int(1000*S)
closet=json.loads(re.search(r'\[.*\]',open(R+'js/closet.js').read(),re.S).group(0))
exec(open('./spec.py').read())
os.makedirs(R+'worn',exist_ok=True)
def cut(k,im):
    h,w=im.shape[:2];sp=SPEC[k];b=cv2.copyMakeBorder(im,2,2,2,2,cv2.BORDER_CONSTANT,value=(255,)*3)
    m=np.zeros((h+6,w+6),np.uint8);t=sp.get('tol',14)
    cv2.floodFill(b.copy(),m,(0,0),0,(t,)*3,(t,)*3,4|cv2.FLOODFILL_MASK_ONLY|cv2.FLOODFILL_FIXED_RANGE|(1<<8))
    bg=m[3:-3,3:-3].astype(np.uint8)
    if sp.get('holes',1):
        n,l,st,_=cv2.connectedComponentsWithStats((im.min(2)>=250).astype(np.uint8))
        for i in range(1,n):
            if st[i,4]>350: bg[l==i]=1
    for poly in sp.get('erase',[]): cv2.fillPoly(bg,[np.int32(np.array(poly)*[w,h])],1)
    fg=1-bg;n,l,st,_=cv2.connectedComponentsWithStats(fg)
    big=st[1:,4].max();fg=np.isin(l,[i for i in range(1,n) if st[i,4]>big*.02]).astype(np.uint8)
    fg=cv2.erode(fg,np.ones((3,3),np.uint8),iterations=sp.get('erode',2))
    # pull edge colours outward so no pale halo survives
    solid=cv2.erode(fg,np.ones((3,3),np.uint8),iterations=2);c=im.astype(np.float32)*solid[...,None];ws=cv2.GaussianBlur(solid.astype(np.float32),(0,0),3);cb=cv2.GaussianBlur(c,(0,0),3)/np.maximum(ws,1e-3)[...,None]
    im2=np.where(solid[...,None]>0,im,np.where(ws[...,None]>1e-3,cb,im)).clip(0,255).astype(np.uint8)
    a=cv2.GaussianBlur(fg*255,(0,0),.8)
    return im2,a
def place(k,im=None):
    im=cv2.imread(R+f'photos/{k}.jpg') if im is None else im;sp=SPEC[k];im,a=cut(k,im)
    if sp.get('rot'): im=cv2.rotate(im,cv2.ROTATE_180);a=cv2.rotate(a,cv2.ROTATE_180)
    h,w=a.shape
    if 'pts' in sp: src=np.array([p[:2] for p in sp['pts']],float)*[w,h];dst=np.array([p[2:] for p in sp['pts']],float)+[280,0]
    else:
        ys,xs=np.where(a>128);y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max()
        if 'row' in sp:
            f,tw,top,ht=sp['row'];r=int(y0+f*(y1-y0));q=np.where((a[max(0,r-4):r+5]>128).any(0))[0];sc=tw/(q[-1]-q[0]);cx=(q[-1]+q[0])/2;X0=280-(cx-x0)*sc;X1=280+(x1-cx)*sc
            if ht<5: ht=(y1-y0)*sc*ht
        else: X0,top,wd,ht=sp['box'];X1=X0+wd
        src=np.array([[x0,y0],[x1,y0],[x0,y1],[x1,y1]],float);dst=np.array([[X0,top],[X1,top],[X0,top+ht],[X1,top+ht]],float)
    f=RBFInterpolator(dst*S,src,kernel='thin_plate_spline',smoothing=0)
    gy,gx=np.mgrid[0:H,0:W];m=f(np.c_[gx[::8,::8].ravel(),gy[::8,::8].ravel()].astype(float)).reshape(gx[::8,::8].shape+(2,)).astype(np.float32)
    m=cv2.resize(m,(m.shape[1]*8,m.shape[0]*8),interpolation=cv2.INTER_LINEAR)
    # resize centres are offset: correct with an exact evaluation shift
    M=np.float32([[1,0,-3.5],[0,1,-3.5]]);m=cv2.warpAffine(m,M,(m.shape[1],m.shape[0]),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE) if False else m
    grid=np.c_[gx.ravel(),gy.ravel()].astype(float)
    m=f(grid).reshape(H,W,2).astype(np.float32) if len(src)>4 else (lambda A:(np.c_[grid,np.ones(len(grid))]@A).reshape(H,W,2).astype(np.float32))(np.linalg.lstsq(np.c_[dst*S,np.ones(len(dst))],src,rcond=None)[0])
    sc=max(1,np.ptp(src[:,0])/np.ptp(dst[:,0])/S);bl=(sc-1)*.45
    if bl>.3: im=cv2.GaussianBlur(im,(0,0),bl);a=cv2.GaussianBlur(a,(0,0),bl)
    o=cv2.remap(im,m,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);oa=cv2.remap(a,m,None,cv2.INTER_LINEAR,borderValue=0)
    return np.dstack([o,oa])
if __name__=='__main__':
    keys=sys.argv[1:] or list(SPEC);tab={}
    for k in keys:
        o=place(k);ys,xs=np.where(o[...,3]>8);x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
        cv2.imwrite(R+f'worn/{k}.webp',o[y0:y1,x0:x1],[cv2.IMWRITE_WEBP_QUALITY,84]);tab[k]=[round(v/S,1) for v in(x0,y0,x1-x0,y1-y0)]
    p='./worn.json';old=json.load(open(p)) if os.path.exists(p) else {};old.update(tab);json.dump(old,open(p,'w'))
    print(len(tab),sum(os.path.getsize(R+'worn/'+f) for f in os.listdir(R+'worn'))//1024,'KB')
