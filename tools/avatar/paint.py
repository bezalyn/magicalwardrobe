# Painterly render of the avatar: sculpted light on each form, oriented brush strokes, painted line accents.
import numpy as np,cv2,re,math
from playwright.sync_api import sync_playwright
src=open('./draw.py').read().split('# ---- head')[0].replace("body=''.join(out);out.clear()",'')
ns={};PARTS=[];INKS=[]
src=re.sub(r"def part\(.*?(?=def ink)",'def part(d,fill,shades=(),w=3.4,extra=""): PARTS.append((d,fill,list(shades)))\n',src,flags=re.S)
src=src.replace("def ink(d,w=2.2,c=INK): out.append(","def ink(d,w=2.2,c=INK): INKS.append((d,w,len(PARTS))); (lambda *_:0)(")
src=src.replace("def fill(d,c): out.append(","def fill(d,c): PARTS[-1][2].append((d,c)); (lambda *_:0)(")
ns.update(PARTS=PARTS,INKS=INKS);exec(src,ns);cr,L,R,both=ns['cr'],ns['L'],ns['R'],ns['both']
K=3;W,H=560*K,1000*K;rng=np.random.default_rng(7);C=280
pw=sync_playwright().start();br=pw.chromium.launch();pg=br.new_page(viewport={'width':W,'height':H})
def ras(inner):
    pg.set_content(f'<style>body{{margin:0;background:transparent}}</style><svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 560 1000">{inner}</svg>')
    a=cv2.imdecode(np.frombuffer(pg.screenshot(omit_background=True),np.uint8),-1).astype(np.float32)/255
    return a
G=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
hx=lambda h:np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32)/255
PAL={'skin':('#3d1f3a','#8f4a4c','#d98f6c','#f6c79c','#ffe9cb'),'cloth':('#12141f','#232a3a','#3c4a5c','#617487','#9fb4bd'),'stone':('#2a2c3e','#4d5266','#828899','#b8bcc4','#ecebe4'),'hair':('#120a17','#2a1722','#49292f','#7d4a43','#c98a66')}
def ramp(v,p):
    c=np.stack([hx(h) for h in PAL[p]]);t=np.clip(v,0,1)*4;i=np.clip(t.astype(int),0,3);f=(t-i)[...,None];f=f*f*(3-2*f)*.75+f*.25
    return c[i]*(1-f)+c[i+1]*f
def sculpt(m,pal,shade,rmax,rim=1.0,flat=0.):
    d=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5);r=min(rmax,d.max());t=np.clip(d/r,0,1);h=np.sqrt(1-(1-t)**2)*r;h=G(h,7)
    gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=5)/128;gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=5)/128;n=np.sqrt(gx*gx+gy*gy+1);nx,ny,nz=-gx/n,-gy/n,1/n
    v=.16+.72*np.clip(nx*.52-ny*.42+nz*.70,0,1);v=v*(1-.0)+shade;c=ramp(v,pal)
    tl=np.clip(-nx,0,1)**1.6*np.clip(1-nz,0,1)**.7*rim;pk=np.clip(nx*.8-ny*.5,0,1)**3*np.clip(1-nz,0,1)*rim
    c=c+tl[...,None]*(hx('#2fc4c9')-c*.55)*1.0;c=c+pk[...,None]*(hx('#ff8fa8')-c*.6)*.75
    return np.clip(c,0,1)
def lum(rgb): return (rgb*[.114,.587,.299]).sum(-1)
def over(dst,da,c,a):
    a=a[...,None];return dst*(1-a)+c*a,da*(1-a[...,0])+a[...,0]
def strokes(ref,alpha,ang,passes,jit=.03):
    out=ref.copy();m=alpha>.4;ys,xs=np.where(m)
    for rad,cnt,ln,op in passes:
        lay=out.copy();sm=G(ref,max(.6,rad*.45));idx=rng.integers(0,len(ys),cnt)
        for i in idx:
            y,x=ys[i],xs[i];a=ang[y,x]+rng.normal(0,.22);col=sm[y,x]*(1+rng.normal(0,jit))+rng.normal(0,jit*.35,3);l=ln*rng.uniform(.6,1.3);dx,dy=math.cos(a),math.sin(a);bend=rng.normal(0,.18)*l
            n=max(2,int(rad/1.6))
            for b in range(n):
                o=(b-(n-1)/2)*1.7+rng.normal(0,.5);cc=np.clip(col*(1+rng.normal(0,jit*1.3)),0,1);s=rng.uniform(.75,1.1)*l
                p=np.array([[x-dx*s/2-dy*o,y-dy*s/2+dx*o],[x-dy*(o+bend*.5),y+dx*(o+bend*.5)],[x+dx*s/2-dy*o,y+dy*s/2+dx*o]])
                cv2.polylines(lay,[np.int32(p*8)],False,[float(q) for q in cc],max(1,int(round(rng.uniform(1,2.6)))),cv2.LINE_AA,3)
        # keep strokes from dragging colour across the silhouette
        out=out*(1-op)+lay*op
    return np.clip(out,0,1)
def angle(m,rs=9):
    d=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5);d=G(d,rs);gx=cv2.Sobel(d,cv2.CV_32F,1,0,ksize=5);gy=cv2.Sobel(d,cv2.CV_32F,0,1,ksize=5);return np.arctan2(gx,-gy)
def linework(items,wob=1.0):
    s=''.join(f'<path d="{d}" fill="none" stroke="#24101f" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>' for d,w in items);a=ras(s)[...,3]
    n=G(rng.random((H//6,W//6)).astype(np.float32),2.2);n=cv2.resize((n-n.min())/np.ptp(n),(W,H));return a*np.clip(.35+n*1.1,0,1)
KIND={'#cfcfcf':'stone','#efefef':'stone','#e9b08a':'skin','#4a4d55':'cloth'}
def blank(): return np.zeros((H,W,3),np.float32),np.zeros((H,W),np.float32)
SH={'#c47f5f':-.10,'#93503f':-.17,'#fbd9b6':.13,'#2c2e35':-.10,'#777b85':.14,'#8f8f8f':-.14,'#f4f4f4':.12,'#bdbdbd':-.12,'#e9b08a':0}
def render(parts,inks,passes,start=None):
    c,a=blank() if start is None else start;ang=np.zeros((H,W),np.float32)
    for i,(d,f,sh) in enumerate(parts):
        if f not in KIND: continue
        m=ras(f'<path d="{d}" fill="#fff"/>')[...,3];k=KIND[f];s=np.zeros((H,W),np.float32)
        for q,col in sh: 
            if col in SH and SH[col]: s+=SH[col]*G(ras(f'<path d="{q}" fill="#fff"/>')[...,3],5)
        # soft contact shadow this part throws on what is beneath
        if k!='stone': sd=np.roll(np.roll(G(m,10),9,0),-7,1)*.45;c=c*(1-sd[...,None]*np.array([.45,.7,.6]));
        cc=sculpt(m,k,s,{'skin':62,'cloth':95,'stone':40}[k],rim=.9 if k!='stone' else .6);c,a=over(c,a,cc,m)
        an=angle(m);ang=np.where(m>.5,an,ang)
        # painted contour
        e=ras(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="2.1"/>')[...,3];n=cv2.resize(G(rng.random((H//10,W//10)).astype(np.float32),2),(W,H));n=(n-n.min())/np.ptp(n)
        c=c*(1-(e*np.clip(.25+n*.9,0,1)*.8)[...,None]*(1-hx('#2b1020')))
    c=strokes(c,a,ang,passes)
    l=linework([(d,w*.75) for d,w,_ in inks])[...,None]*.7;c=c*(1-l)+hx('#4a2030')*l
    return c,a
