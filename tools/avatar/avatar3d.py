from mesh3d import *
from scipy.interpolate import CubicSpline
rng=np.random.default_rng(4);G=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
hx=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],np.float32)/255
# ---- body
X,Y,Z,o=grid((-185,185),(188,935),(-62,86),2.5);p,t=surf(body(X,Y,Z),o,2.5,30000);t,n=outward(p,t,body);print('body',len(p),len(t),pack('body.bin',p,n,t)//1024,'KB')
X,Y,Z,o=grid((-54,54),(36,206),(-68,68),1.5);p,t=surf(head(X,Y,Z),o,1.5,22000);t,n=outward(p,t,head)
# ---- face picture: extend skin past the oval so the sides of the head are covered
q=np.load('face.npz');K=3;y0,y1,x0,x1=36,212,-56,56
c=q['c'][y0*K:y1*K,(280+x0)*K:(280+x1)*K,::-1].astype(np.float32);m=q['m'][y0*K:y1*K,(280+x0)*K:(280+x1)*K].astype(np.float32)
m=cv2.erode((m>.98).astype(np.uint8),np.ones((9,9),np.uint8)).astype(np.float32);skin=hx('#e0ab8e')
f=c*m[...,None];w=m.copy()
for s in(4,10,24): f+=G(c*m[...,None],s)*.02;w+=G(m,s)*.02
f=f/np.maximum(w,1e-4)[...,None];far=np.clip(cv2.distanceTransform((m<.5).astype(np.uint8),cv2.DIST_L2,5)/40,0,1)[...,None];f=f*(1-far)+skin*far
f=cv2.resize(f,(560,880),interpolation=cv2.INTER_CUBIC);cv2.imwrite(OUT+'face.webp',np.uint8(np.clip(f[...,::-1],0,1)*255),[cv2.IMWRITE_WEBP_QUALITY,90])
uvh=np.c_[(p[:,0]-x0)/(x1-x0),(p[:,1]-y0)/(y1-y0)];HS=lambda q:(q-[0,204,-6])*.90+[0,204,-6]
print('head',len(p),pack('head.bin',HS(p),n,t,uv=uvh)//1024,'KB')
# ---- body picture (front projection): skin with warm and cool patches, plus a plain sports top and shorts
S=2;H,W=1000*S,440*S;yy,xx=np.mgrid[0:H,0:W].astype(np.float32)/S;xx-=220
im=np.ones((H,W,3),np.float32)*skin
def blob(x,y,rx,ry,col,a):
    global im;g=np.exp(-(((xx-x)/rx)**2+((yy-y)/ry)**2))[...,None]*a;im=im*(1-g)+hx(col)*g
for s in(-1,1):
    blob(29*s,696,15,18,'#c9705f',.5);blob(29*s,670,12,30,'#f3bd93',.4);blob(30*s,780,10,50,'#efb48c',.35);blob(33*s,925,20,8,'#cf6f60',.6)
    blob(103*s,372,14,18,'#c9705f',.45);blob(152*s,560,14,26,'#cf7463',.55);blob(70*s,222,20,16,'#e59a7c',.6);blob(34*s,212,24,6,'#f6c79c',.6);blob(34*s,221,24,4,'#a8584f',.45)
    blob(14*s,385,5,34,'#b4685a',.35);blob(6*s,372,5,30,'#f0b991',.5);blob(38*s,425,6,24,'#b4685a',.35)
blob(0,385,2.2,40,'#a05a50',.5);blob(0,412,2.4,3.5,'#5e2b34',.95);blob(0,205,26,14,'#a8584f',.5)
# brush marks
for rad,cnt in((9,9000),(4,16000)):
    src=G(im,rad*.5)
    for _ in range(cnt):
        x,y=rng.integers(0,W),rng.integers(0,H);a=rng.normal(1.35,.35);l=rad*rng.uniform(1.6,4);col=np.clip(src[y,x]*(1+rng.normal(0,.014)),0,1);d=np.array([np.cos(a),np.sin(a)])*l
        if abs(src[min(H-1,y+rad),x]-src[max(0,y-rad),x]).sum()>.12: continue
        cv2.line(im,tuple(np.int32((np.array([x,y])-d)*8).tolist()),tuple(np.int32((np.array([x,y])+d)*8).tolist()),col.tolist(),int(rad*rng.uniform(.5,1.1))+1,cv2.LINE_AA,3)
top=np.float32([(-30,196),(-20,240),(0,250),(20,240),(30,196),(46,196),(47,236),(58,278),(63,300),(63,342),(-63,342),(-63,300),(-58,278),(-47,236),(-46,196)]);sho=np.float32([(-90,436),(90,436),(90,522),(2,526),(-2,526),(-90,522)])
for poly in(top,sho):
    k=np.zeros((H,W),np.uint8);cv2.fillPoly(k,[np.int32((poly+[220,0])*S)],255);k=G(k.astype(np.float32)/255,1.2);e=cv2.morphologyEx(k,cv2.MORPH_GRADIENT,np.ones((5,5)))
    tone=G(rng.random((H//8,W//8)).astype(np.float32),2.4);tone=cv2.resize((tone-tone.mean())/tone.std(),(W,H))[...,None]*.035+1;im=im*(1-k[...,None])+hx('#3a4354')*tone*k[...,None];im=im*(1-e[...,None]*.6)+hx('#171a26')*e[...,None]*.6
for y in(331,447,514): im=np.where((abs(yy-y)<1.0)[...,None]&((im@[1,1,1])<1.1)[...,None],hx('#6f7f92'),im)
cv2.imwrite(OUT+'skin.webp',np.uint8(np.clip(im[...,::-1],0,1)*255),[cv2.IMWRITE_WEBP_QUALITY,86])
# ---- hair: a cap, then clumps combed from the parting
X,Y,Z,o=grid((-60,60),(34,172),(-74,60),2)
cutz=lambda y:37-np.maximum(0,y-50)*.80
hf=lambda X,Y,Z:np.maximum(head(X,Y,Z)-4.4,np.maximum((Z-cutz(Y))*.7,Y-165))
p,t=surf(hf(X,Y,Z),o,2,5000);t,n=outward(p,t,hf);P=[p];N=[n];T=[t];Cc=[np.tile(np.r_[hx('#33201f'),1.],(len(p),1))];base=len(p)
cen=np.array([0,98,-7.]);rad=np.array([44,56,51.])
def clump(phi,off,end,wid,front=False):
    global base
    s=np.sin(phi);co=np.cos(phi);side=1 if s>0 else -1
    r0=np.array([-.12+.05*s,-1,.62*co if abs(co)<.98 else .6*co]);r1=np.array([s,.05,co]);r0/=np.linalg.norm(r0);r1/=np.linalg.norm(r1);om=np.arccos(np.clip(r0@r1,-1,1));pts=[]
    for u in np.linspace(0,1,7): d=(np.sin((1-u)*om)*r0+np.sin(u*om)*r1)/np.sin(om);q=d*(rad+off+2*np.sin(u*3.1));pts.append(cen+q/np.sqrt(1))
    b=pts[-1];
    if front: pts+=[np.array([b[0]*.99,130,b[2]-1]),np.array([b[0]*.93,(130+end)/2,b[2]-4]),np.array([b[0]*(.95),end,b[2]-3])]
    else:
        zf=(1 if np.cos(phi)>-.05 else -1);ze=(27+off*.5) if zf>0 else -40-off*.6+8*abs(s);xe=(43 if zf>0 else 46)*s*(1.0 if zf>0 else .95);xe+=side*2*(zf>0)
        pts+=[np.array([b[0]*1.0,135,b[2]*.98-1]),np.array([b[0]*.94+0,172,b[2]*.55+ze*.45]),np.array([xe,205,ze]),np.array([xe*1.0+rng.normal(0,2.5),end,ze-(1 if zf>0 else -3)+rng.normal(0,1.5)])]
    pts=np.array(pts);k=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))];M=15;u=np.linspace(0,1,M);cv=CubicSpline(k,pts)(u*k[-1]);tg=np.gradient(cv,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True)
    out=cv-np.c_[np.zeros(M),cv[:,1],np.full(M,-7.)];out[:,1]=np.where(cv[:,1]<98,(cv[:,1]-98)*.8,0);out-=tg*(out*tg).sum(1,keepdims=True);out/=np.linalg.norm(out,axis=1,keepdims=True)+1e-6;sd=np.cross(tg,out)
    w=wid*np.clip(.35+u*4,0,1)*np.clip((1-u)/.22,0,1)**.7;th=np.minimum(3.4,w*.42)+.25;Q=6;a=np.arange(Q)/Q*2*np.pi
    v=(cv[:,None]+sd[:,None]*(np.cos(a)[None,:,None]*w[:,None,None])+out[:,None]*(np.sin(a)[None,:,None]*th[:,None,None])).reshape(-1,3)
    i=np.arange(M-1)[:,None]*Q+np.arange(Q)[None];j=np.arange(M-1)[:,None]*Q+(np.arange(Q)[None]+1)%Q;tt=np.r_[np.c_[i.ravel(),j.ravel(),(i+Q).ravel()],np.c_[j.ravel(),(j+Q).ravel(),(i+Q).ravel()]]
    nn=normals(v,tt);ctr=np.repeat(cv,Q,0)
    if ((v-ctr)*nn).sum()<0: tt=tt[:,::-1];nn=-nn
    tone=rng.uniform(0,1);sheen=np.exp(-((u-.27)/.10)**2)*.55+np.exp(-((u-.66)/.10)**2)*.25;c0=hx('#24141c')*(1-tone)+hx('#4b2b2c')*tone;col=c0[None]*(1-sheen[:,None])+hx('#8a5347')[None]*sheen[:,None];col=col*(1-.35*np.clip((u-.8)/.2,0,1))[:,None]
    P.append(v);N.append(nn);T.append(tt+base);Cc.append(np.c_[np.repeat(col,Q,0),np.ones(len(v))]);base+=len(v)
D=np.pi/180
for off,cnt,wd in((3.5,64,8.5),(6.5,58,7.0),(9.0,34,4.6)):
    for a in np.linspace(56,304,cnt): clump((a+rng.normal(0,1.6))*D,off+rng.normal(0,.7),233+rng.normal(0,7)-(8 if 120<a<240 else 0),wd*rng.uniform(.8,1.15))
for a,e in((44,150),(50,172),(56,196),(-46,158),(-52,180),(-58,200),(38,128)): clump(a*D,5.5,e,5.6,True)
P,N,T,Cc=map(np.concatenate,(P,N,T,Cc));print('hair',len(P),len(T),pack('hair.bin',HS(P),N,T,col=Cc)//1024,'KB')
# ---- plinth
rows=[(0,930),(122,930),(128,934),(128,942),(120,947),(120,972),(130,977),(130,988),(0,988)];A=72;P=[];T=[];Cc=[]
for a,b,c in((rows[i],rows[i+1],i) for i in range(len(rows)-1)):
    th=np.arange(A+1)/A*2*np.pi;k=len(P);P+=[(r*np.sin(q),y,r*np.cos(q)) for r,y in(a,b) for q in th];brass=c in(2,6);g=hx('#c79a4e') if brass else hx('#6d7489');Cc+=[np.r_[g*(1+rng.normal(0,.05)),1] for _ in range(2*(A+1))]
    for i in range(A): T+=[(k+i,k+i+A+1,k+i+1),(k+i+1,k+i+A+1,k+i+A+2)]
P=np.array(P,float);T=np.array(T);n=normals(P,T);
if (n[A+1+5]@np.array([0,-1,0]))<0: T=T[:,::-1];n=-n
print('plinth',pack('plinth.bin',P,n,T,col=np.array(Cc))//1024,'KB')
