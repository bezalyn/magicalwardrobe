exec(open('./paint.py').read())
import json,os
# ---------- hair helpers: strands painted between two guide curves ----------
def samp(g,n=40):
    g=np.array(g,float);t=np.linspace(0,len(g)-1,n);from scipy.interpolate import CubicSpline
    return CubicSpline(np.arange(len(g)),g)(t)
def strands(c,a,A,B,n,tone=(.0,1.),lite=.5,wmax=3.4,seed=1,endvar=.12,dark=0.):
    r=np.random.default_rng(seed);A,B=samp(A),samp(B);order=np.argsort(r.random(n))
    for q in order:
        u=(q+r.random())/n;end=int(40*(1-r.random()*endvar));P=(A*(1-u)+B*u)[:end]+np.cumsum(r.normal(0,.05,(end,2)),0)
        t=np.linspace(0,1,end);sheen=np.exp(-((t-.30)/.13)**2)*.45+np.exp(-((t-.66)/.10)**2)*.22
        base=r.uniform(.10,.42)-dark;lightside=.16*math.sin(u*3.14);wd=wmax*r.uniform(.45,1.1)
        for i in range(end-1):
            v=base+lightside+sheen[i]*lite*r.uniform(.8,1.15);col=ramp(np.array(v),'hair')
            if u<.12: col=col*.75+hx('#2a9aa6')*.30*(1-u/.12)
            w=max(1,int(round(K*wd*(.45+.75*math.sin(min(1,t[i]*1.05+.12)*3.0))*(1-t[i]**6*.8))));p1,p2=(P[i]*K*8).astype(int),(P[i+1]*K*8).astype(int)
            cv2.line(c,tuple(int(z) for z in p1),tuple(int(z) for z in p2),[float(z) for z in col],w,cv2.LINE_AA,3);cv2.line(a,tuple(int(z) for z in p1),tuple(int(z) for z in p2),1.0,w,cv2.LINE_AA,3)
    return c,a
def soft(shapes,c,m):
    "painted planes: (path, colour, blur, opacity)"
    for d,col,b,o in shapes:
        q=ras(f'<path d="{d}" fill="#fff"/>')[...,3];q=(G(q,b*K) if b else q)*m*o;c=c*(1-q[...,None])+hx(col)*q[...,None]
    return c
# ---------- body ----------
passes=[(9,5200,60,.75),(5,12000,38,.7),(2.6,15000,20,.55)]
cb,ab=blank()
hb=cr([(280,36),(238,52),(222,100),(219,160),(222,204),(238,222),(280,226),(322,222),(338,204),(341,160),(338,100),(322,52)])
m=ras(f'<path d="{hb}" fill="#fff"/>')[...,3]
plinth=[p for p in PARTS if KIND.get(p[1])=='stone'];rest=[p for p in PARTS if KIND.get(p[1]) in('skin','cloth')]
cb,ab=render(plinth,[],passes)
# floor shadow
q=G(ras('<ellipse cx="268" cy="938" rx="74" ry="10" fill="#fff"/>')[...,3],10);cb*=1-.55*q[...,None]
ch=np.ones((H,W,3),np.float32)*hx('#170c18');cb,ab=over(cb,ab,ch,m)
cb,ab=strands(cb,ab,[(262,44),(228,80),(222,150),(232,222)],[(298,44),(332,80),(338,150),(328,222)],70,lite=.12,seed=3,dark=.10)
base=(cb,ab)
c2,a2=render(rest,[(d,w,i) for d,w,i in INKS],passes)
# shadow the head and hair cast over neck and shoulders
q=G(ras('<path d="M228 150H332V196Q318 226 280 214Q244 230 222 214Z" fill="#fff"/>')[...,3],16)*a2
c2=c2*(1-q[...,None]*np.array([.34,.55,.48]))
cb,ab=over(cb,ab,c2,a2)
# ---------- head ----------
S=C
face=cr(both([(0,54),(33,66),(43,94),(42.5,118),(38,136),(27,153),(11,166.5),(0,169)]))
fm=ras(f'<path d="{face}" fill="#fff"/>')[...,3]
c=sculpt(fm,'skin',np.zeros((H,W),np.float32)+.05,120,rim=.55)
P=lambda pts:cr(pts)
c=soft([
 (P([(228,60),(256,66),(250,92),(243,110),(246,124),(255,138),(262,152),(272,164),(262,176),(226,150)]),'#a55a55',2.2,.72),
 (P([(228,84),(241,96),(239,118),(244,134),(256,152),(262,168),(236,160)]),'#6b3350',2.5,.62),
 (P([(236,58),(280,66),(326,58),(322,84),(300,82),(280,90),(258,86),(240,98)]),'#8d4950',4,.70),
 (P([(268,88),(290,86),(294,96),(281,99),(268,97)]),'#f9d3a8',3,.5),
 (P([(297,121),(312,115),(316,121),(306,131),(298,130)]),'#ffd9b0',2.6,.85),
 (P([(250,122),(262,124),(262,133),(253,134)]),'#c9705f',4,.6),
 (P([(262,121),(280,117),(299,121),(296,131),(280,135),(264,131)]),'#d9705f',4.5,.50),
 (P([(297,124),(313,126),(308,138),(298,135)]),'#e07f69',4.5,.5),
 (P([(273,98),(279,99),(279,118),(277,127),(271,131),(269,126),(273,114)]),'#9c5250',1.3,.75),
 (P([(281,99),(285,100),(285.5,119),(286,126),(282,127),(281,116)]),'#ffe6c4',1.1,.9),
 (P([(280,123.5),(285,125),(284,128),(280.5,128)]),'#fff3dc',.7,.9),
 (P([(269,130),(275,133),(281,135),(288,132),(290,130.5),(287,136),(280,138),(272,136)]),'#7c3440',1.1,.85),
 (P([(271,154.5),(289,154.5),(286,158.5),(274,158.5)]),'#9a4f4c',1.6,.7),
 (P([(274,159),(288,158),(287,164),(277,165)]),'#f3bb90',2,.7),
 (P([(312,132),(323,112),(324,130),(312,152),(300,160)]),'#f7a08f',2.5,.45),
],c,fm)
an=angle(fm,14);c=strokes(c,fm,an,[(4,1500,22,.45),(2.2,2600,13,.4)],.02)
# eyes, brows, mouth: crisp vector paint
f='';E=''
for s in(-1,1):
    X=lambda v:C+s*v;I=X(18.2)+.6
    E+=f'<path d="M{X(7)} 105Q{X(14)} 99 {X(26)} 102Q{X(33)} 105 {X(33)} 110Q{X(26)} 120 {X(15)} 119Q{X(8)} 116 {X(7)} 105Z" fill="#7a3a49" opacity=".55" filter="url(#b2)"/>'
    eye=f'M{X(8)} 113.4Q{X(12.5)} 105.4 {X(20)} 104.6Q{X(26.5)} 105 {X(30)} 109Q{X(26.5)} 116 {X(19)} 117Q{X(12)} 117 {X(8)} 113.4Z'
    E+=f'<clipPath id="e{s+1}"><path d="{eye}"/></clipPath><g clip-path="url(#e{s+1})"><path d="{eye}" fill="#e9dcd4"/><circle cx="{I}" cy="110.6" r="6.5" fill="#2a1016"/><circle cx="{I}" cy="111" r="5.5" fill="#7b3f22"/><path d="M{I-4.6} 113Q{I} 118.5 {I+4.6} 113Q{I} 115 {I-4.6} 113Z" fill="#e09a4a"/><circle cx="{I}" cy="110.6" r="2.7" fill="#14070c"/><path d="M{X(6)} 103H{X(32)}V108Q{X(20)} 105.6 {X(6)} 112Z" fill="#4a2038" opacity=".6"/></g>'
    E+=f'<path d="M{X(6.6)} 114.6Q{X(12)} 104.2 {X(20)} 103.2Q{X(27)} 103.4 {X(34.5)} 104.4Q{X(31)} 107.2 {X(30)} 109.4Q{X(25.5)} 106 {X(19.5)} 106.2Q{X(13)} 107 {X(6.6)} 114.6Z" fill="#1a0a14"/>'
    E+=f'<path d="M{X(11)} 116.4Q{X(19)} 119.6 {X(29.5)} 111.5Q{X(24)} 118 {X(18)} 118.4Q{X(13)} 118 {X(11)} 116.4Z" fill="#53222f" opacity=".85"/><path d="M{X(9)} 103.4Q{X(18)} 98.6 {X(30)} 101" fill="none" stroke="#6d3038" stroke-width="1.1" opacity=".8"/>'
    E+=f'<circle cx="{I+2.2}" cy="108.6" r="1.35" fill="#fff"/><circle cx="{I-2.2}" cy="113.4" r=".7" fill="#ffd9a0"/>'
    E+=f'<path d="M{X(7)} 98.4L{X(9)} 92.6Q{X(20)} 87.8 {X(35)} 94.6Q{X(21)} 92.6 {X(7)} 98.4Z" fill="#24121a"/><path d="M{X(10)} 94.5L{X(14)} 91.4M{X(16)} 93.6L{X(20)} 90.4M{X(23)} 92.4L{X(27)} 91.2" stroke="#5a3230" stroke-width=".8"/>'
E+='<path d="M265.5 147.4Q273 142.8 278 143.4L280 144.2L282 143.4Q288 142.8 295 147.2Q287 148.6 280 148.2Q273 148.8 265.5 147.4Z" fill="#8e3440"/><path d="M267 148Q280 149.2 293.5 147.8Q289 154.6 280.5 155Q272 154.6 267 148Z" fill="#c55a56"/><path d="M279 150.4Q285 149.8 289 149.8Q286 152.8 281 152.8Z" fill="#f0a08c" opacity=".9"/><path d="M264 147.2Q272 148.8 280 148.2Q288 148.8 296.4 146.6" fill="none" stroke="#3a1020" stroke-width="1.35" stroke-linecap="round"/>'
E+='<path d="M271.6 131.4Q270.4 133.8 273 134.4M288.4 131.4Q289.8 133.6 287.2 134.4" fill="none" stroke="#551f2c" stroke-width="1.3" stroke-linecap="round"/><path d="M276 135Q280 136.8 284 135" fill="none" stroke="#6b2a34" stroke-width="1"/>'
e=ras('<defs><filter id="b2"><feGaussianBlur stdDeviation="1.6"/></filter></defs>'+E);ea=e[...,3:]*fm[...,None];ec=np.where(e[...,3:]>1e-3,e[...,:3],0);c=c*(1-ea)+ec*ea
j=ras(f'<path d="{face}" fill="none" stroke="#fff" stroke-width="1.7"/>')[...,3][...,None]*.75;c=c*(1-j)+hx('#3a1428')*j;fa=np.maximum(fm,j[...,0]*.0)
np.savez_compressed('./face.npz',c=c.astype(np.float16),m=fm.astype(np.float16));br.close();pw.stop();raise SystemExit
# front hair, parted off-centre, uneven ends at the collarbone
hc,ha=strands(hc,ha,[(270,43),(238,56),(221,96),(220,150),(212,196),(222,236)],[(270,46),(256,74),(243,108),(240,150),(249,200),(240,238)],95,seed=5,endvar=.16)
hc,ha=strands(hc,ha,[(268,42),(304,42),(337,82),(340,144),(350,196),(338,238)],[(268,45),(296,70),(318,106),(320,152),(311,200),(322,240)],105,lite=.72,seed=6,endvar=.16)
hc,ha=strands(hc,ha,[(264,42),(284,36),(318,48),(334,80)],[(268,48),(290,48),(312,68),(326,96)],40,lite=.6,seed=8)
for sd,g in enumerate([[(262,58),(247,84),(244,112),(250,134)],[(280,54),(304,78),(317,104),(316,134)],[(238,150),(243,185),(256,206),(254,226)],[(322,150),(318,186),(306,206),(309,228)],[(226,60),(213,100),(214,150),(206,186)],[(334,64),(347,104),(345,150),(355,190)]]):
    g=np.array(g,float);hc,ha=strands(hc,ha,g,g+[1.6,0],3,wmax=.9,seed=20+sd,lite=.4)
def save(c,a,p,box=None):
    o=np.dstack([np.clip(c,0,1),np.clip(a,0,1)]);o[...,:3]*=o[...,3:];o=cv2.resize(o,(1120,2000),interpolation=cv2.INTER_AREA);al=o[...,3:];o[...,:3]=np.where(al>1e-3,o[...,:3]/np.maximum(al,1e-3),0);cv2.imwrite(p,(np.clip(o,0,1)*255).astype(np.uint8))
save(cb,ab,'./body.png');save(hc,ha,'./head.png');br.close();pw.stop()
