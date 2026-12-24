# Body as a signed distance field. Units: x right, y DOWN (20..960), z toward the viewer. Feet at y=930.
import numpy as np
from scipy.interpolate import PchipInterpolator
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def cone(X,Y,Z,a,b,ra,rb,fz=1.):
    a=np.array(a,float);b=np.array(b,float);d=b-a;t=np.clip(((X-a[0])*d[0]+(Y-a[1])*d[1]+(Z-a[2])*d[2])/(d@d),0,1)
    return np.sqrt((X-a[0]-t*d[0])**2+(Y-a[1]-t*d[1])**2+((Z-a[2]-t*d[2])/fz)**2)-(ra+(rb-ra)*t)
def tube(X,Y,Z,rows,n=70):
    "smooth limb: a sphere of changing radius swept along a curve"
    r=np.array(rows,float);k=np.r_[0,np.cumsum(np.linalg.norm(np.diff(r[:,:3],axis=0),axis=1))];q=PchipInterpolator(k,r)(np.linspace(0,k[-1],n));d=np.full(np.broadcast(X,Y,Z).shape,1e3,np.float32)
    for (a,b,c,e),(a2,b2,c2,e2) in zip(q[:-1],q[1:]): d=np.minimum(d,cone(X,Y,Z,(a,b,c),(a2,b2,c2),e,e2))
    return d
def ell(X,Y,Z,c,r): 
    q=np.sqrt(((X-c[0])/r[0])**2+((Y-c[1])/r[1])**2+((Z-c[2])/r[2])**2);return (q-1)*min(r)
def stack(X,Y,Z,rows):
    r=np.array(rows,float);f=[PchipInterpolator(r[:,0],r[:,i],extrapolate=False) for i in range(1,r.shape[1])];y=np.clip(Y,r[0,0],r[-1,0])
    a,b,z0=[g(y) for g in f];q=np.sqrt((X/a)**2+((Z-z0)/b)**2);d=(q-1)*np.minimum(a,b);return np.maximum(d,np.maximum(r[0,0]-Y,Y-r[-1,0]))
TORSO=[(196,17,16,-4),(206,34,18,-5),(216,54,22,-5),(232,58,27,-4),(260,54,31,-2),(290,52,33,0),(320,46,30,0),(350,41,26,0),(372,40,25,-1),(400,45,27,-3),(430,54,31,-6),(460,60,34,-7),(485,61,33,-6),(505,56,28,-4)]
def limbs(X,Y,Z,s):
    x=X*s
    leg=tube(x,Y,Z,[(33,470,-4,34),(33,510,-3,33.5),(32,560,-1,31.5),(31,610,0,27),(30,655,2,22.5),(30,692,4,20.5),(30,722,0,19.5),(31,762,-6,21),(31.5,800,-7,18.5),(31,845,-6,13.5),(31,884,-6,10.8),(31,900,-6,11.5)])
    foot=smin(cone(x,Y,Z,(31,889,-6),(31,912,-10),10.5,12.5),cone(x,Y,Z,(31,908,0),(34,920,50),12.5,9.5),10)
    foot=smin(foot,ell(x,Y,Z,(34,921,55),(17,8,16)),8);foot=np.maximum(foot,Y-929)
    leg=smin(leg,foot,9)
    arm=tube(x,Y,Z,[(50,226,-4,13),(62,236,-4,18.5),(70,258,-5,18.8),(79,290,-6,17.6),(90,326,-7,15.8),(101,362,-8,13.6),(108,386,-7,12.9),(116,408,-4,13.7),(125,438,0,12.6),(135,472,4,9.8),(144,502,6,7.8),(147,512,7,8)])
    h=smin(cone(x,Y,Z,(144,502,6),(150,528,9),8.4,10.5,.66),cone(x,Y,Z,(150,526,9),(154,546,11),11,9,.55),6)
    for i,(dx,l) in enumerate([(-7,29),(-2.2,33),(2.6,31),(7,25)]): h=smin(h,smin(cone(x,Y,Z,(154+dx,545,11),(156+dx*1.1,545+l*.55,14),3.7,3.4),cone(x,Y,Z,(156+dx*1.1,545+l*.55,14),(155+dx*1.05,545+l,10),3.4,2.7),1.5),1.6)
    h=smin(h,smin(cone(x,Y,Z,(144,518,10),(138,536,17),4.6,4),cone(x,Y,Z,(138,536,17),(140,552,18),4,3),2),4)
    return smin(leg,1e3,1),smin(arm,h,6)
def body(X,Y,Z,arms=True):
    t=stack(X,Y,Z,TORSO)
    for s in(-1,1):
        t=smin(t,ell(X*s,Y,Z,(23,286,19),(22,23,17)),12)                # chest
        t=smin(t,ell(X*s,Y,Z,(25,462,-24),(27,34,21)),14)               # seat
        t=smin(t,cone(X*s,Y,Z,(12,196,-8),(52,219,-6),9,11),10)         # shoulders
    t=smin(t,cone(X,Y,Z,(0,160,-6),(0,204,-7),15.5,17),9)
    for s in(-1,1):
        l,a=limbs(X,Y,Z,s);t=smin(t,l,9)
        if arms: t=smin(t,a,12)
    return t
HEAD=[(42,10,12,-6),(48,24,30,-8),(60,36,43,-7),(80,42,50,-6),(100,43,51,-5),(118,41,48,-3),(135,39,41,3),(150,33,34,9),(160,24,25,13),(168,10,12,17),(171,4,5,18)]
def head(X,Y,Z):
    d=stack(X,Y,Z,HEAD)
    d=smin(d,cone(X,Y,Z,(0,104,41.5),(0,126,48.5),3.2,4.4),7)       # nose
    d=smin(d,ell(X,Y,Z,(0,127.5,46.5),(7.5,4.2,5.5)),5)
    d=smin(d,ell(X,Y,Z,(0,148,37),(14,6.5,7)),7)                    # mouth
    d=smin(d,ell(X,Y,Z,(0,163,34),(10,7,8)),6)
    for s in(-1,1):
        d=-smin(-d,ell(X*s,Y,Z,(19,109,53),(14,8,8)),6)           # sockets
        d=smin(d,ell(X*s,Y,Z,(18.5,111,33.5),(13.5,9,10)),3.5)
        d=smin(d,ell(X*s,Y,Z,(24,127,31),(11,9,11)),9)           # cheeks
    d=smin(d,cone(X,Y,Z,(0,150,-6),(0,186,-7),15,12.5),6)
    return d
