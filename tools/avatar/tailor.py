# Clean tailored garments: the shape comes from a pattern, the photo only supplies the cloth.
from garments3d import *
from garments3d import shell as _shell
AY=[205,226,236,258,290,326,362,386,408,438,472,502,520];AO=PchipInterpolator(AY,[50,63,80.5,88.8,96.6,105.8,114.6,120.9,129.7,137.6,144.8,151.8,156]);AI=PchipInterpolator(AY,[20,35,44,51,61.4,74.2,87.4,95,102,112,125,136,140])
def top(neck,hem,w,sleeve=0,arm=None,puff=0,curve=0,strap=0,wave=0): return dict(kind='top',neck=neck,hem=hem,w=w,sleeve=sleeve,puff=puff,curve=curve,strap=strap,wave=wave)
def dress(**k): return dict(top(**k),kind='dress')
def bot(hem,w,crotch=0,inner=None,wave=0,curve=0,waist=419): return dict(kind='bottom',hem=hem,w=w,crotch=crotch,inner=inner,wave=wave,curve=curve,waist=waist)
TEE=[(200,50),(270,58),(300,58)]
PAT={
'img_0050':bot(540,[(415,55),(440,66),(480,86),(560,104)],wave=3.5),'img_0053':bot(536,[(415,55),(445,72),(490,94),(560,110)],wave=2),'subject-11':bot(530,[(415,55),(445,67),(490,85),(560,108)]),
'img_0057':bot(540,[(415,55),(450,69),(500,79),(560,86)],500,[(500,0),(560,3)]),'img_0058':bot(542,[(415,55),(450,68),(500,74),(560,78)],500,[(500,0),(560,3)]),'img_0072':bot(540,[(415,55),(450,69),(500,77),(560,83)],500,[(500,0),(560,3)]),
'img_0073':bot(528,[(415,55),(450,68),(500,74),(560,78)],500,[(500,0),(560,2)]),'subject-15':bot(534,[(415,55),(450,69),(500,78),(560,86)],500,[(500,0),(560,3)]),
'img_0055':bot(888,[(415,55),(455,67),(520,74),(700,77),(910,84)],512,[(512,0),(700,3),(910,5)]),'subject-5':bot(890,[(415,55),(455,68),(520,77),(700,90),(910,102)],520,[(520,0),(700,5),(910,12)]),
'subject-13':bot(796,[(415,55),(455,69),(520,78),(700,78),(820,82)],520,[(520,0),(700,4),(820,6)]),'subject-17':bot(884,[(415,55),(455,68),(520,77),(700,86),(840,88),(884,70),(910,66)],520,[(520,0),(700,4),(850,8),(910,10)]),
'subject-23':bot(852,[(415,55),(455,68),(520,77),(700,78),(870,80)],516,[(516,0),(700,3),(870,5)]),
'subject-9':top((25,15),386,TEE+[(360,51),(420,54)],274),'subject-18':top((25,15),386,TEE+[(360,51),(420,54)],274),'subject-16':top((26,14),428,TEE+[(360,59),(450,63)],290),'img_0069':top((24,13),432,TEE+[(360,60),(450,65)],300),
'subject':top((17,38),446,TEE+[(345,49),(375,50),(450,74)],268,puff=5,wave=0),'subject-3':top((36,20),352,TEE+[(340,56),(380,60)],278,puff=8,wave=1.5),'subject-24':top((39,22),368,TEE+[(340,58),(390,70)],294,puff=10,wave=1.5),
'subject-19':top((24,24),424,TEE+[(360,52),(450,63)],500),'img_0060':top((31,13),402,TEE+[(350,48),(430,58)],500,wave=2.2),
'subject-4':top((25,28),430,TEE+[(360,58),(450,66)],250,puff=9),'img_0056':top((23,30),448,TEE+[(360,61),(460,67)]),'subject-10':top((17,30),420,TEE+[(360,54),(440,62)],curve=-8),
'subject-8':top((27,42),402,TEE+[(360,53),(430,60)],strap=1),'img_0059':top((29,38),418,TEE+[(360,52),(440,62)],strap=1),'subject-20':top((29,34),444,TEE+[(350,48),(372,50),(460,86)],strap=1,wave=2),'subject-21':top((31,46),478,TEE+[(350,50),(500,80)]),
'subject-2':dress(neck=(29,36),hem=562,w=TEE+[(355,46),(420,68),(480,90),(590,116)],strap=1),'subject-14':dress(neck=(24,44),hem=594,w=TEE+[(355,52),(420,68),(620,108)],strap=1),'subject-12':dress(neck=(20,40),hem=606,w=TEE+[(355,47),(420,65),(630,90)],sleeve=262,puff=8,wave=2),
}
STOCK={'top':top((25,15),410,TEE+[(360,54),(440,60)],282),'bottom':bot(888,[(415,55),(455,68),(520,75),(700,76),(910,82)],514,[(514,0),(700,3),(910,5)]),'shorts':bot(540,[(415,55),(450,69),(500,77),(560,83)],500,[(500,0),(560,3)]),'dress':dress(neck=(27,30),hem=580,w=TEE+[(355,48),(420,68),(600,106)]),'outerwear':top((20,60),560,[(200,54),(270,66),(360,64),(450,76),(580,88)],504,puff=4)}
def halves(p,y): r=np.array(p['w'],float);return PchipInterpolator(r[:,0],r[:,1])(np.clip(y,r[0,0],r[-1,0]))
def warp(z): return .5*z+.5*np.arcsin(np.clip(z,-1,1))/(np.pi/2)
_z=np.linspace(-1,1,801);unwarp=lambda k:np.interp(k,warp(_z),_z)
def keep(p,x,y,back=False):
    "1 where the pattern has cloth, seen from the front (x can be any distance out)"
    ax=np.abs(x);hem=p['hem']+p['curve']*np.clip(ax/60,0,1.3)**2+p['wave']*.7*np.cos(x*.21);k=np.clip((hem-y)*1.2+.5,0,1)
    if p.get('sleeve') and p['sleeve']>p['hem']: k=np.where(ax>halves(p,y)+3,1.,k)
    if p['kind']=='bottom' and p['crotch'] and p['hem']<600: k=k*np.clip((ax-(y-(hem-26))*.26)*1.2+.5,0,1)
    if p['kind']=='bottom': return k*np.clip((y-p['waist']-(2.5*(1-(x/55)**2) if not back else 0))*1.2+.5,0,1)
    w,d=p['neck'];base=204;depth=(d if not back else min(d,20 if p['strap'] else 7))
    ny=base+depth*np.sqrt(np.clip(1-(ax/w)**2,0,1)) if d<24 or p['strap'] or back else base+depth*np.clip(1-ax/w,0,1)**.9
    k=k*np.where(ax<w,np.clip((y-ny)*1.2+.5,0,1),1)
    s=p['sleeve']
    if p['strap']: # thin straps, then a scooped armhole
        hole=np.where(y<243,w+9.+0*y,w+9+(np.clip((y-243)/34,0,1)**.7)*40);hole=np.where(y>274,999,hole);k=k*np.clip((hole-ax)*1.2+.5,0,1)
    elif not s:
        hole=np.where(y<240,49-2.*np.sin(np.clip((y-205)/35,0,1)*3.14),49+(np.clip((y-240)/36,0,1)**2)*30);hole=np.where(y>274,999,hole);k=k*np.clip((hole-ax)*1.2+.5,0,1)
    else: # sleeve ends square to the arm
        c=(float(AO(s))+float(AI(s)))/2;t=((ax-c)*.30+(y-s)*.954);k=k*np.where((ax>60)&((y<282)|(ax>halves(p,y)+3)),np.clip((-t)*1.2+.5,0,1),1)
    return k
def tailor(name,p,rgba=None,out=None):
    kind=p['kind'];hem=p['hem'];s=p.get('sleeve',0);wd=max(q[1] for q in p['w'] if q[0]<=hem+40)
    xm=max(wd,(float(AO(min(s+16,520)))+p.get('puff',0)) if s else 0)+16;y0=(p['waist']-20) if kind=='bottom' else 184;y1=max(hem,s)+30
    X,Y,Z,o=grid((-xm,xm),(y0,y1),(-108,112),V);gx=X[:,0,0];gy=Y[0,:,0];M=np.zeros((len(gy),len(gx)),bool);ex=14
    for j,y in enumerate(gy):
        if y<=hem+ex+4:
            h=halves(p,y)
            if kind!='bottom' and y<222: h=min(h,54)
            M[j]=np.abs(gx)<=h
            if kind=='bottom' and p['crotch'] and y>p['crotch']: M[j]&=np.abs(gx)>=np.interp(y,*np.array(p['inner'],float).T)+V*.6
        if s and y<=s+ex:
            b=np.exp(-((y-(s-16))/22)**2)*p['puff'];ao=float(AO(min(y,520)) if y>205 else 50)+4.5+b;ai=float(AI(min(y,520)) if y>205 else 0)-4.5
            M[j]|=(np.abs(gx)<=ao)&((np.abs(gx)>=ai))
            if y<274: M[j]|=np.abs(gx)<=ao
    f=np.full(X.shape,60.,np.float32)
    for j,y in enumerate(gy):
        tzz=np.interp(y,tz[:,0],tz[:,3]);td=np.interp(y,tz[:,0],tz[:,2])
        if kind!='bottom' and y<216: continue                                              # shoulders simply follow the body
        for a,b in runs(M[j]):
            xa,xb=gx[a]-V*.5,gx[b-1]+V*.5;cx,hw=(xa+xb)/2,(xb-xa)/2;central=xa<8 and xb>-8
            if kind!='bottom' and not central: hd,z0=min(hw,30),np.interp(y,[226,290,362,408,502],[-4,-6,-8,-4,6])
            elif kind=='top': hd,z0=np.clip(halves(p,y)*.60,td+3,td+22),tzz
            elif kind=='dress': hd,z0=np.clip(hw*(.56+.22*np.clip((y-380)/90,0,1)),td+3,90),tzz
            elif p['crotch']: 
                t=np.clip((y-(p['crotch']-46))/60,0,1);t=t*t*(3-2*t);hc=max(td+4,halves(p,min(y,p['crotch']))*.60);hl=min(halves(p,y)*.5,40);hd,z0=hc*(1-t)+max(hl,34 if y<640 else 26)*t,tzz*(1-t)-3*t
            else: hd,z0=np.clip(hw*(.60+.22*np.clip((y-425)/70,0,1)),td+3,92),tzz
            q=np.sqrt(((X[:,j]-cx)/max(hw,2))**2+((Z[:,j]-z0)/max(hd,2))**2);f[:,j]=np.minimum(f[:,j],(q-1)*min(hw,hd))
    if p['wave']:                                                                          # soft folds that deepen toward the hem
        yk=np.clip((Y-(hem-90 if kind!='top' else hem-55))/90,0,1);f=f+2.6*yk*np.sin(np.arctan2(Z,X)*(18 if kind!='top' else 14))
    if name=='subject-11': f=f+1.6*np.clip((Y-430)/60,0,1)*np.sign(np.sin(np.arctan2(Z,X)*22))*np.abs(np.sin(np.arctan2(Z,X)*22))**.4
    f=gaussian_filter(f,(.6,1.7,.6));f=smin(f,body(X,Y,Z,arms=bool(s))-3.4,3).astype(np.float32)
    E=cv2.dilate(M.astype(np.uint8),np.ones((3,3),np.uint8))>0;sd=(edt(~E)-edt(E)).T*V;f=np.maximum(f,sd[:,:,None])
    f[0]=f[-1]=9;f[:,0]=f[:,-1]=9;f[:,:,0]=f[:,:,-1]=9;P_,t=surf(f,o,V,14000);n=normals(P_,t)
    if (P_[t[:,0]]*np.cross(P_[t[:,1]],P_[t[:,2]])).sum()<0: t=t[:,::-1];n=-n
    hv=halves(p,P_[:,1])
    legs=kind=='bottom' and p['crotch']
    def tow(x,y,h):  # model x -> picture-space x
        z=x/h;return np.where(np.abs(z)<1,warp(z)*h,x)
    ux=tow(P_[:,0],P_[:,1],hv);sz=pack(name+'.bin',P_,n,t,uv=np.c_[(ux+xm)/(2*xm),(P_[:,1]-y0)/(y1-y0)])
    Q=2.4;Wt,Ht=int(2*xm*Q),int((y1-y0)*Q);yy,xx=np.mgrid[0:Ht,0:Wt].astype(np.float32);yy=yy/Q+y0;xx=xx/Q-xm;h=halves(p,yy);z=xx/h;xr=np.where(np.abs(z)<1,unwarp(z)*h,xx)
    info=dict(xm=xm,y0=y0,y1=y1)
    masks=[keep(p,xr,yy),keep(p,xr,yy,True)]
    if rgba is None:                                                                       # stock: the app adds the picture, the pattern does the cutting
        t_=np.zeros((Ht,Wt,3),np.float32);hw_=h.max();yt=p['waist'] if kind=='bottom' else 203;save_tex(name,t_,masks[0]*255);save_tex(name+'-back',t_,masks[1]*255);full=max(hw_,xm-16 if s else 0)
        return [round(v,4) for v in((xm-full)/(2*xm),(yt-y0)/(y1-y0),full/xm,(max(hem,s)-yt)/(y1-y0))]
    a=rgba[...,3];ys,xs=np.where(a>100);by0,by1=ys.min(),ys.max();by1=int(by0+(by1-by0)*{'img_0050':.80,'subject-10':.76,'subject-20':.96}.get(name,1));col=pull(rgba[...,:3].astype(np.float32),cv2.erode(a,np.ones((5,5),np.uint8))).astype(np.float32)
    yt=p['waist'] if kind=='bottom' else 203;yp=by0+6+(np.clip(yy,yt,hem)-yt)/(hem-yt)*(by1-by0-12)
    rw=np.array([(np.where(a[q]>100)[0][[0,-1]] if (a[q]>100).any() else (280*S-1,280*S+1)) for q in range(by0,by1+1)],float);qi=np.clip(yp-by0,0,len(rw)-1);at=lambda e,g:np.interp(qi,np.arange(len(rw)),gaussian_filter(rw[:,e],g))
    if kind=='bottom' or not s or s==0:
        l,rr=at(0,14),at(1,14)
        if kind!='bottom': # straps and armholes: use the width of the bodice, not of the straps
            qb=int(np.clip((262-yt)/(hem-yt)*(len(rw)-1),0,len(rw)-1));u=np.clip((yy-240)/40,0,1);l=l*u+rw[qb:qb+20,0].mean()*(1-u);rr=rr*u+rw[qb:qb+20,1].mean()*(1-u)
        xp=(l+rr)/2+np.clip(xx/h,-1.05,1.05)*(rr-l)/2*.92
    else:
        if s>400: yp=np.clip(yy*S,by0+4,ys.max()-4)
        q0,q1=(int(by0+(by1-by0)*f_) for f_ in(.55,.85))
        if s>400: q0,q1=int(310*S),int(380*S)
        ww=np.median([(lambda i:(i[-1]-i[0])/2 if len(i) else 58*S)(np.where(a[r_,int((280-72)*S):int((280+72)*S)]>100)[0]) for r_ in range(q0,q1)])/S
        rt=np.clip(ww/float(np.mean(halves(p,np.array([320.,360.])))),.8,1.3);k=np.where(np.abs(xx)<h,rt,rt+(1-rt)*np.clip((np.abs(xx)-h)/30,0,1));xp=(280+xx*k*.95)*S
        if s<400: q_=np.clip((yy-250)/30,0,1);cl=np.clip(xp,at(0,16)+12,at(1,16)-12);xp=np.where(np.abs(xx)<h+2,cl*q_+xp*(1-q_),xp)
        if s>400: tl=int(min(rw.shape[0]-1,(p['hem']*S-by0)));yp=np.where(np.abs(xx)<h+3,np.minimum(yp,(400 if name=='img_0060' else 418)*S),yp)
    c=cv2.remap(col,xp.astype(np.float32),yp.astype(np.float32),cv2.INTER_AREA if False else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);c=paintly(c.clip(0,255).astype(np.uint8)).astype(np.float32)
    # a stitched edge along every opening
    def edge(im,m): e=np.clip(cv2.GaussianBlur(1-m.astype(np.float32),(0,0),4.2)*2.0,0,1)[...,None];return im*(1-e*.32)
    front=edge(c,masks[0]);bk=c.copy()
    pl=SPEC.get(name,{}).get('plain',[])
    if name in('subject-8','subject-10','subject','subject-3','subject-24','subject-19'):  # buttons and laces stay on the front
        w_=int(13*Q);sh_=int(27*Q);c0=int(xm*Q);g=np.clip((w_-np.abs(np.arange(-w_,w_)))/(4*Q),0,1)[None,:,None];bk[:,c0-w_:c0+w_]=bk[:,c0-w_:c0+w_]*(1-g)+bk[:,c0-w_+sh_:c0+w_+sh_]*g
    if name in('subject-3','subject-8','subject-10','subject','subject-24','subject-20','subject-21','subject-2','subject-12','subject-14') : pass
    if kind!='bottom':                                                                     # no collar label or neck opening on the back
        yb=int((yt-y0+34)*Q);lo=int((xm-34)*Q);hi=int((xm+34)*Q);src=bk[yb:yb+int(40*Q),lo:hi];tile=np.vstack([src[::-1],src,src[::-1]])[-yb:] if False else src;need=yb;reps=int(np.ceil(need/len(src)));src=np.broadcast_to(np.median(src,(0,1)),src.shape) if pl else src;st=np.vstack([src[::-1] if i%2==0 else src for i in range(reps)][::-1])[-need:];bk[:yb,lo:hi]=st
    for q in pl:
        xa,xb=[int((xm+((bx-.5)*(xs.max()-xs.min())/S))*Q) for bx in(q[0],q[2])];ya,yb=[int((yt-y0+v*(hem-yt))*Q) for v in(q[1],q[3])];ya=max(ya,0)
        Lc=gaussian_filter(np.median(bk[ya:yb,xa-12:xa-2],1),(12,0));Rc=gaussian_filter(np.median(bk[ya:yb,xb+2:xb+12],1),(12,0));g_=np.linspace(0,1,xb-xa)[None,:,None];bk[ya:yb,xa:xb]=Lc[:,None]*(1-g_)+Rc[:,None]*g_
    save_tex(name,front,masks[0]*255);save_tex(name+'-back',edge(bk,masks[1]),masks[1]*255);return sz
def job(k): return k,tailor(k,PAT[k],place(k))
if __name__=='__main__':
    from multiprocessing import Pool
    ks=sys.argv[1:] or list(PAT)
    with Pool(2) as q:
        for k,v in q.imap_unordered(job,ks): print(k,v//1024,end=' ',flush=True)
    m=json.load(open('./models.json'));m['backs']=sorted(set(PAT)|{'stock-'+k for k in STOCK})
    if not sys.argv[1:]:
        for k,p in STOCK.items(): m['stock'][k]=tailor('stock-'+k,p)
    json.dump(m,open('./models.json','w'));open(R+'js/models.js','w').write('const MODELS='+json.dumps(m)+';\n')
