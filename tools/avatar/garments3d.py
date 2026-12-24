import sys;from mesh3d import *
from fit import *;from scipy.ndimage import gaussian_filter,distance_transform_edt as edt
from scipy.interpolate import PchipInterpolator
V=4;tz=np.array(TORSO)
def pull(rgb,a):
    m=(a>200).astype(np.float32);f=rgb*m[...,None];w=m.copy()
    out=None
    f0,w0=f.astype(np.float32),w;acc=np.zeros_like(f0);ww=np.zeros_like(w)
    for s,g in((2,1.),(6,.05),(18,.002),(60,.00005)): acc+=cv2.GaussianBlur(f0,(0,0),s)*g;ww+=cv2.GaussianBlur(w0,(0,0),s)*g
    e=acc/np.maximum(ww,1e-9)[...,None];k=cv2.GaussianBlur(m,(0,0),1)[...,None];k=np.where(m[...,None]>0,k,0);return rgb*k+e*(1-k)
def paintly(im):
    o=cv2.xphoto.oilPainting(im,3,1);return cv2.addWeighted(o,.5,im,.5,0)
def save_tex(name,rgb,mask):
    if rgb.shape[0]>1023: f=1023/rgb.shape[0];rgb=cv2.resize(rgb,None,fx=f,fy=f,interpolation=cv2.INTER_AREA);mask=cv2.resize(mask,(rgb.shape[1],rgb.shape[0]),interpolation=cv2.INTER_AREA)
    t=np.vstack([rgb,np.repeat(mask[...,None],3,2)]).clip(0,255).astype(np.uint8);cv2.imwrite(OUT+name+'.webp',t,[cv2.IMWRITE_WEBP_QUALITY,82])
def runs(row): 
    d=np.diff(np.r_[0,row.astype(np.int8),0]);return list(zip(np.where(d==1)[0],np.where(d==-1)[0]))
def shell(name,rgba,sp,texname=None):
    "a garment from its fitted front picture"
    kind=sp['kind'];a=rgba[...,3];ys,xs=np.where(a>100);bx=[xs.min()/S-280,xs.max()/S-280];by=[ys.min()/S,ys.max()/S]
    pad=12;x0,x1,y0,y1=bx[0]-pad,bx[1]+pad,by[0]-22,by[1]+22
    zr=(-110,20) if kind=='pack' else (-105,115)
    X,Y,Z,o=grid((x0,x1),(y0,y1),zr,V);nx,ny,nz=X.shape;gx=X[:,0,0];gy=Y[0,:,0]
    px=np.clip(((gx+280)*S).round().astype(int),0,W-1);py=np.clip((gy*S).round().astype(int),0,H-1)
    soft=cv2.GaussianBlur(a.astype(np.float32),(0,0),V*S*.45);M=soft[np.ix_(py,px)]>110          # rows x cols
    first=np.where(M.any(1))[0];
    for j in range(len(gy)):                                                                # rows past the ends copy the nearest
        if not M[j].any(): M[j]=M[first[np.abs(first-j).argmin()]]
    Mo=M.copy()
    ax_=PchipInterpolator([205,226,236,258,290,326,362,386,408,438,472,502,512],[50,63,80.5,88.8,96.6,105.8,114.6,120.9,129.7,137.6,144.8,151.8,156])
    if kind in('top','dress','bottom'):
        wide=[max((e-s for s,e in runs(M[j])),default=0) for j in range(len(gy))];slv=int(np.argmax(wide)) if sp.get('sleeves') else -1
        if sp.get('pts') and kind=='top': slv=next((j for j,y in enumerate(gy) if y>300),0)
        for j,y in enumerate(gy):
            if y<by[0] or y>by[1]: continue
            for s,e in runs(M[j]):
                if not(gx[s]<14 and gx[e-1]>-14): continue
                need=0
                if kind!='bottom' and y>262 or kind=='bottom' and y<500: need=np.interp(y,tz[:,0],tz[:,1])+6
                if j<=slv and y>209: need=max(need,float(ax_(min(y,510)))+5)
                k=np.where(np.abs(gx)<=need)[0]
                if len(k) and need: M[j,min(s,k[0]):max(e,k[-1]+1)]=True
    # near the hem the outline may curve in; the cloth itself does not, so hold its width and let the picture cut the curve
    if kind in('top','dress','bottom'):
        long_=kind=='bottom' and by[1]-by[0]>300;fr=.10 if long_ or kind=='top' else .42;j0=int(first[0]+(1-fr)*(first[-1]-first[0]));lo=hi=None
        for j in range(j0,len(gy)):
            q=np.where(M[j])[0];lo=q[0] if lo is None else min(lo,q[0]);hi=q[-1] if hi is None else max(hi,q[-1])
            if sp.get('pts') and kind=='top': break
            if q[0]-lo<12: M[j,lo:q[0]+1]=True
            if hi-q[-1]<12: M[j,q[-1]:hi+1]=True
    jl=int(np.searchsorted(gy,by[1]-6));                                                   # rows at and past the hem repeat the last full row
    if kind in('top','dress','bottom'):
        for j in range(jl,len(gy)): M[j]=M[jl-1];Mo[j]=Mo[jl-1]
    f=np.full(X.shape,60.,np.float32)
    for j,y in enumerate(gy):
        for s,e in runs(M[j]):
            xa,xb=gx[s]-V*.5,gx[e-1]+V*.5;cx,hw=(xa+xb)/2,(xb-xa)/2
            tzz=np.interp(y,tz[:,0],tz[:,3]);td=np.interp(y,tz[:,0],tz[:,2])
            central=xa<18 and xb>-18
            if kind=='bag': hd,z0=min(hw*.9,sp['depth']),12
            elif kind=='pack': hd,z0=min(hw*.8,26),-54
            elif kind=='top': hd,z0=((np.clip(hw*.56,td+3 if hw>40 else 0,td+13)),tzz) if central else (min(hw,17),-5)
            elif kind=='dress': hd,z0=(np.clip(hw*(.56 if y<390 else .56+.22*min(1,(y-390)/90)),min(hw,td+3),86),tzz)
            elif kind=='bottom' and central and long_: hd,z0=np.clip(hw*.62,td+3,41),tzz
            else: hd,z0=(np.clip(hw*(.6+.2*min(1,max(0,y-430)/80)),min(hw,td+3),86),tzz) if central else (np.clip(hw*.92,0,38),-3)
            hw=max(hw,1.5);hd=max(hd,1.5);q=np.sqrt(((X[:,j]-cx)/hw)**2+((Z[:,j]-z0)/hd)**2);f[:,j]=np.minimum(f[:,j],(q-1)*min(hw,hd))
    if kind=='bottom':                                                                     # ease the hips into two legs
        js=next((j for j,y in enumerate(gy) if y>470 and not any(gx[s]<14 and gx[e-1]>-14 for s,e in runs(M[j]))),None)
        if js is not None and js+3<len(gy):
            legs=f[:,min(js+4,len(gy)-1)].copy();n_=14
            for j in range(max(0,js-n_),js+4): w_=np.clip((j-(js-n_))/(n_+3.),0,1);w_=w_*w_*(3-2*w_);f[:,j]=f[:,j]*(1-w_)+np.minimum(legs,f[:,j]+30*w_)*w_
    f=gaussian_filter(f,(.6,1.6,.6) if kind!='bag' else .5)
    if kind in('top','dress','bottom'): f=smin(f,body(X,Y,Z,arms=bool(sp.get('sleeves')))-3.4,3).astype(np.float32)
    E=cv2.dilate(M.astype(np.uint8),np.ones((9,3),np.uint8))>0;sd=(edt(~E)-edt(E)).T*V
    if kind not in('bag','pack'): f=np.maximum(f,sd[:,:,None])
    f[0]=f[-1]=9;f[:,0]=f[:,-1]=9;f[:,:,0]=f[:,:,-1]=9
    p,t=surf(f,o,V,13000 if kind!='bag' else 7000)
    n=normals(p,t);c=p.mean(0)
    vol=(p[t[:,0]]*np.cross(p[t[:,1]],p[t[:,2]])).sum()/6
    if vol<0: t=t[:,::-1];n=-n
    # picture: cut-out grows sideways a little so the wrapped sides stay covered
    m=(a>127).astype(np.uint8);ext=m.copy();g=int(9*S)
    for r in np.where(m.any(1))[0]:
        rr=runs(m[r]);ends=[(rr[0][0],-1),(rr[-1][1]-1,1)]
        if kind=='bottom' or kind=='bag': ends=[(s,-1) for s,_ in rr]+[(e-1,1) for _,e in rr] if kind=='bottom' else []
        for q,dr in ends: ext[r,max(0,min(q,q+dr*g)):max(q,q+dr*g)+1]=1
    ext=cv2.morphologyEx(ext,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)) if kind!='bag' else cv2.dilate(m,np.ones((3,3),np.uint8))
    X0,X1,Y0,Y1=[int(round(v)) for v in((x0+280)*S,(x1+280)*S,y0*S,y1*S)]
    padp=[max(0,-Y0),max(0,Y1-H),max(0,-X0),max(0,X1-W)];crop=lambda q:cv2.copyMakeBorder(q,*padp,cv2.BORDER_REPLICATE)[Y0+padp[0]:Y1+padp[0],X0+padp[2]:X1+padp[2]]
    rgb=pull(rgba[...,:3].astype(np.float32),a);tex=paintly(crop(rgb).clip(0,255).astype(np.uint8)).astype(np.float32);mk=cv2.GaussianBlur(crop(ext).astype(np.float32)*255,(0,0),1.1)
    ux=p[:,0].copy()                                                                       # spread the picture round the sides, never past the edge of the cloth
    if kind in('top','dress','bottom'):
        for j,y in enumerate(gy):
            row=np.abs(p[:,1]-y)<=V*.5+1e-3
            if not row.any(): continue
            ro=runs(Mo[j])
            for s_,e_ in runs(M[j]):
                xa,xb=gx[s_]-V*.5,gx[e_-1]+V*.5;cx,hw=(xa+xb)/2,(xb-xa)/2;q=row&(p[:,0]>=xa-2*V)&(p[:,0]<=xb+2*V)
                ov=[(gx[a_]-V*.5,gx[b_-1]+V*.5) for a_,b_ in ro if a_<e_ and b_>s_]
                if not ov or not q.any(): continue
                oa,ob=ov[0][0],ov[-1][1];oc,oh=(oa+ob)/2,(ob-oa)/2;mg=min(5,oh*.25)
                wt=np.clip((92-hw)/22,0,1) if kind=='top' else 1.;z=np.clip((p[q,0]-cx)/hw,-1,1);k=.5*z+.5*np.arcsin(z)/(np.pi/2)
                ux[q]=np.clip(p[q,0]*(1-wt)+(oc+oh*k)*wt,oa+mg,ob-mg)
    u=(ux-x0)/(x1-x0);v=(p[:,1]-y0)/(y1-y0)
    if kind=='pack':
        u=1-u;parts=[(p,n,t,np.c_[u,v])];mk[:]=255
        for s in(-1,1):
            c=PchipInterpolator(np.arange(9),np.array([(26,232,-34),(30,214,-22),(33,205,-4),(36,214,18),(38,240,29),(43,285,37),(50,325,33),(57,352,8),(46,372,-30)],float))(np.linspace(0,8,40))*[s,1,1]
            tg=np.gradient(c,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True);sd_=np.tile([1.,0,0],(40,1));sd_-=tg*(sd_*tg).sum(1,keepdims=True);sd_/=np.linalg.norm(sd_,axis=1,keepdims=True);ot=np.cross(tg,sd_)
            Q=8;an=np.arange(Q)/Q*6.2832;vv=(c[:,None]+sd_[:,None]*np.cos(an)[None,:,None]*7+ot[:,None]*np.sin(an)[None,:,None]*2.6).reshape(-1,3);i=np.arange(39)[:,None]*Q+np.arange(Q)[None];j=np.arange(39)[:,None]*Q+(np.arange(Q)[None]+1)%Q
            tt=np.r_[np.c_[i.ravel(),j.ravel(),(i+Q).ravel()],np.c_[j.ravel(),(j+Q).ravel(),(i+Q).ravel()]];nn=normals(vv,tt)
            if ((vv-np.repeat(c,Q,0))*nn).sum()<0: tt=tt[:,::-1];nn=-nn
            parts.append((vv,nn,tt,np.tile([.35,.85],(len(vv),1))))
        k=0;P=[];N=[];TT=[];U=[]
        for a_,b_,c_,d_ in parts: P.append(a_);N.append(b_);TT.append(c_+k);U.append(d_);k+=len(a_)
        p,n,t,uv=map(np.concatenate,(P,N,TT,U));
    else: uv=np.c_[u,v]
    save_tex(name,tex,mk);sz=pack(name+'.bin',p,n,t,uv=uv)
    if sp.get('plain'):                                                                    # logos belong on the front only
        bk=tex.copy();h,w=bk.shape[:2]
        for q in sp['plain']:
            xa,ya,xb,yb=[int(z) for z in(((bx[0]-x0)+q[0]*(bx[1]-bx[0]))/(x1-x0)*w,((by[0]-y0)+q[1]*(by[1]-by[0]))/(y1-y0)*h,((bx[0]-x0)+q[2]*(bx[1]-bx[0]))/(x1-x0)*w,((by[0]-y0)+q[3]*(by[1]-by[0]))/(y1-y0)*h)]
            L_=np.median(bk[ya:yb,max(0,xa-12):xa-2],1);R_=np.median(bk[ya:yb,xb+2:xb+12],1);L_=cv2.GaussianBlur(L_.astype(np.float32),(1,0),9) if False else gaussian_filter(L_,(12,0));R_=gaussian_filter(R_,(12,0))
            g_=np.linspace(0,1,xb-xa)[None,:,None];bk[ya:yb,xa:xb]=L_[:,None]*(1-g_)+R_[:,None]*g_+np.random.default_rng(1).normal(0,2.5,(yb-ya,xb-xa,1))
        save_tex(name+'-back',bk,mk)
    return sz
def shoes(name,sp):
    im=cv2.imread(R+f'photos/{name}.jpg');im,a=cut(name,im)
    if sp.get('rot'): im,a=cv2.rotate(im,cv2.ROTATE_180),cv2.rotate(a,cv2.ROTATE_180)
    ys,xs=np.where(a>128);im,a=im[ys.min():ys.max()+1,xs.min():xs.max()+1],a[ys.min():ys.max()+1,xs.min():xs.max()+1];h,w=a.shape
    if sp.get('v0'): c=int(h*sp['v0']);im,a=im[c:],a[c:];h=a.shape[0]
    rgb=pull(im.astype(np.float32),a).clip(0,255).astype(np.uint8);k=min(1,640/max(h,w));rgb=cv2.resize(rgb,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);rgb=paintly(rgb);a=cv2.resize(a,(rgb.shape[1],rgb.shape[0]));H2,W2=a.shape
    # where the gap between the two shoes is
    cols=(a>128).mean(0);mid=int(W2*.35)+int(np.argmin(gaussian_filter(cols,3)[int(W2*.35):int(W2*.65)]))
    st=sp.get('straps');mask=np.full((H2,W2*(2 if st else 1)),255,np.uint8)
    if st:
        x_,y_,w_,h_=sp['ref'];mm=np.zeros((H2,W2),np.uint8)
        if sp.get('mirror'): st=st+[[(2*570-x,y) for x,y in st[0]]]
        for q in st: cv2.fillPoly(mm,[np.int32([((x-x_)/w_*W2,(y-y_)/h_*H2) for x,y in q])],255)
        mask[:,W2:]=cv2.GaussianBlur(mm,(0,0),1.5);rgb=np.hstack([rgb,rgb])
    P=[];N=[];TT=[];U=[];k=0;boot=sp.get('boot')
    for s in(-1,1):
        X,Y,Z,o=grid((s*32-30,s*32+30),(836 if boot else 868,940),(-40,92),2.5);xs_=X*s;ft=limbs(X,Y,Z,s)[0]
        up=smin(cone(xs_,Y,Z,(31,905,-10),(33,915,50),16,14.5),ell(xs_,Y,Z,(34,917,60),(18.5,14,20)),8);sole=np.maximum(np.maximum(np.sqrt(((xs_-33)/20.5)**2+(np.maximum(np.abs(Z-24)-33,0)/20)**2)*20-20,Y-932),919-Y)
        if st:
            fs=[(np.maximum(sole,921.5-Y),0),(np.maximum(np.maximum(ft-2.4,Y-924),(5-Z)),1)]
        elif boot:
            shaft=tube(X*s,Y,Z,[(31,820,-6,19),(31,850,-6,18),(31,876,-6,16.5),(31,902,-8,17.5)],24);fs=[(np.maximum(np.maximum(smin(smin(shaft,up,12),sole,4),Y-932),848-Y),0)]
        else: fs=[(np.maximum(np.maximum(smin(smin(up,ft-4,4),sole,4),Y-932),(886+(Z+10)*.10)-Y),0)]
        for f,side in fs:
            f=f.astype(np.float32).copy();f[0]=f[-1]=9;f[:,0]=f[:,-1]=9;f[:,:,0]=f[:,:,-1]=9
            p,t=surf(f,o,2.5,4200);n=normals(p,t)
            if (p[t[:,0]]*np.cross(p[t[:,1]],p[t[:,2]])).sum()<0: t=t[:,::-1];n=-n
            lat=np.clip((p[:,0]-(s*33-21))/42,0.15,.85);x=(lat*mid if s<0 else mid+lat*(W2-mid))/W2
            v=(np.clip(p[:,1]-848,0,62)*1.45+np.clip(p[:,2]-6,0,72))/162 if boot else (p[:,2]+30)/108
            u=(x+side)/2 if st else x;P.append(p);N.append(n);TT.append(t+k);U.append(np.c_[u,np.clip(v,.05,.97)]);k+=len(p)
    p,n,t,uv=map(np.concatenate,(P,N,TT,U));save_tex(name,rgb.astype(np.float32),mask.astype(np.float32));return pack(name+'.bin',p,n,t,uv=uv)
def one(k):
    sp=SPEC[k];return k,(shoes(k,sp) if sp['kind']=='shoes' else shell(k,place(k),sp))
if __name__=='__main__':
    from multiprocessing import Pool
    ks=sys.argv[1:] or list(SPEC)
    if not sys.argv[1:]:                                                                   # stock shapes for pieces added in the app
        from playwright.sync_api import sync_playwright
        st={'top':('top',dict(kind='top',sleeves=1,box=(280-98,201,196,190))),'bottom':('bottom',dict(kind='bottom',box=(280-76,419,152,472))),'shorts':('bottom',dict(kind='bottom',box=(280-84,419,168,150))),'dress':('dress',dict(kind='dress',sleeves=0,box=(280-88,203,176,400))),
            'outerwear':('outerwear',dict(kind='top',sleeves=1,pts=[(.42,.04,-26,203),(.58,.04,26,203),(.22,.14,-66,214),(.78,.14,66,214),(.02,.83,-160,506),(.17,.87,-132,514),(.83,.87,132,514),(.98,.83,160,506),(.27,.42,-62,300),(.73,.42,62,300),(.21,.99,-86,560),(.79,.99,86,560),(.12,.5,-114,362),(.88,.5,114,362)])),'accessory':('accessory',dict(kind='bag',box=(280+112,556,104,130),depth=15))}
        js=open(R+'js/logic.js').read()+open(R+'js/art.js').read();pads={}
        with sync_playwright() as pw:
            pg=pw.chromium.launch().new_page(viewport={'width':960,'height':992});pg.add_script_tag(content=js.replace("if (typeof module !== 'undefined') module.exports = Logic;",'')+';window.Art=Art;')
            for name,(ty,sp) in st.items():
                pg.evaluate("t=>{document.body.style.margin=0;document.body.innerHTML=Art.garment(t,'grey').replace('<svg ','<svg width=960 height=992 ')}",ty);im=cv2.imdecode(np.frombuffer(pg.screenshot(),np.uint8),1);im=cv2.copyMakeBorder(im,8,8,8,8,cv2.BORDER_CONSTANT,value=(255,)*3);SPEC['_']=dict(sp,holes=1,erode=0)
                rg=place('_',im=im);a_=rg[...,3];ys_,xs_=np.where(a_>100);shell('stock-'+name,rg,sp);os.remove(OUT+'stock-'+name+'.webp')
                bx=[xs_.min()/S-280,xs_.max()/S-280];by=[ys_.min()/S,ys_.max()/S];w_=bx[1]-bx[0]+24;h_=by[1]-by[0]+44;pads[name]=[round(v,4) for v in(12/w_,22/h_,(bx[1]-bx[0])/w_,(by[1]-by[0])/h_)]
        SPEC.pop('_');json.dump(pads,open('./pads.json','w'))
    with Pool(2) as q:
        for k,s in q.imap_unordered(one,ks): print(k,s//1024,end='  ',flush=True)
    ids={c['photo'].split('/')[1][:-4]:c['id'] for c in closet};ex=lambda f:os.path.exists(OUT+f)
    json.dump(dict(worn={ids[k]:k for k in SPEC if ex(k+'.bin')},backs=[k for k in SPEC if SPEC[k].get('plain')],stock=json.load(open('./pads.json'))),open('./models.json','w'));open(R+'js/models.js','w').write('const MODELS='+open('./models.json').read()+';\n')
