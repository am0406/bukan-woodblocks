import cv2,numpy as np
from skimage.morphology import skeletonize
from scipy.ndimage import distance_transform_edt as edt
PXMM=10.7
def ink(g):
    bg=cv2.medianBlur(cv2.resize(g,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),41)
    bg=cv2.resize(bg,(g.shape[1],g.shape[0])).astype(np.float32)
    n=np.clip(g/np.maximum(bg,40),0,1.1)
    return n
def binar(n):
    b=(cv2.GaussianBlur(n,(0,0),.8)<.76).astype(np.uint8)
    c,l,st,_=cv2.connectedComponentsWithStats(b)
    keep=st[:,4]>=25; keep[0]=False
    return keep[l].astype(np.uint8)
def feats(g,n=1500):
    s=cv2.resize(g,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
    k,d=cv2.SIFT_create(n,contrastThreshold=.02).detectAndCompute(s,None)
    p=np.float32([q.pt for q in k])*2
    d=np.sqrt(d/np.maximum(d.sum(1,keepdims=True),1e-6))
    return p,d.astype(np.float32)
def match(A,B,ratio=.8):
    D=A[1]@B[1].T                      # RootSIFT cosine
    r=np.arange(len(D)); j=D.argmax(1); r2=np.flatnonzero(D.argmax(0)[j]==r)   # mutual nearest first
    if len(r2)<12: return A[0][:0],B[0][:0]
    E=D[r2]; v1=E[np.arange(len(r2)),j[r2]]; E[np.arange(len(r2)),j[r2]]=-1; v2=E.max(1)
    ok=r2[np.sqrt(np.maximum(2-2*v1,0))<ratio*np.sqrt(np.maximum(2-2*v2,1e-9))]
    return A[0][ok],B[0][j[ok]]
def poly(p,sh,deg):
    x=(p[:,0]/sh[1]*2-1); y=(p[:,1]/sh[0]*2-1)
    return np.stack([x**i*y**j for i in range(deg+1) for j in range(deg+1-i)],1)
def robfit(X,Y,it=8,c=2.):
    w=np.ones(len(X))
    for _ in range(it):
        C=np.linalg.lstsq(X*w[:,None],Y*w[:,None],rcond=None)[0]; r=np.linalg.norm(Y-X@C,axis=1); w=1/np.sqrt(1+(r/c)**2)
    return C,r
def warp(imgB,H,sh,flds):
    """sample B on A's grid. flds: list of (deg,C) displacement polys in A coords (px)"""
    yy,xx=np.mgrid[0:sh[0]:8,0:sh[1]:8].astype(np.float32); p=np.stack([xx.ravel(),yy.ravel()],1)
    q=p.copy()
    for deg,C in flds: q=q+poly(p,sh,deg)@C
    q=cv2.perspectiveTransform(q[None].astype(np.float32),H)[0]
    m=[cv2.resize(q[:,i].reshape(xx.shape).astype(np.float32),(xx.shape[1]*8,xx.shape[0]*8),interpolation=cv2.INTER_LINEAR) for i in(0,1)]
    # cv2.resize is centre-aligned; undo the 3.5px offset
    M=np.float32([[1,0,-3.5],[0,1,-3.5]]); 
    m=[cv2.warpAffine(k,M,(sh[1],sh[0]),borderMode=cv2.BORDER_REPLICATE) for k in m]
    return cv2.remap(imgB,m[0],m[1],cv2.INTER_LINEAR,borderValue=1.)
def tiles(a,b,T,S,R):
    out=[]
    for y in range(R,a.shape[0]-T-R,S):
        for x in range(R,a.shape[1]-T-R,S):
            t=a[y:y+T,x:x+T]
            if (t<.6).mean()<.03: continue
            r=cv2.matchTemplate(b[y-R:y+T+R,x-R:x+T+R],t,cv2.TM_CCOEFF_NORMED); _,v,_,(u,w)=cv2.minMaxLoc(r)
            fx=fy=0.
            if 0<u<2*R and 0<w<2*R:
                f=lambda l,c,h:.5*(l-h)/(l-2*c+h-1e-9)
                fx=f(r[w,u-1],v,r[w,u+1]); fy=f(r[w-1,u],v,r[w+1,u])
            out.append((x+T/2,y+T/2,u-R+fx,w-R+fy,v))
    return np.array(out,np.float32).reshape(-1,5)
TOL=2.0; TT=96
def lines(b): return skeletonize(b>0)
def fine(a,b_raw,H0):
    """a,b_raw normalised float images. Smooth low-order warp only (cubic), so recut deviations stay visible."""
    sh=a.shape; fl=[]
    for T,S,R in((160,80,20),(128,64,8)):
        b=warp(b_raw,H0,sh,fl); t=tiles(a,b,T,S,R); g=t[t[:,4]>.45] if len(t) else t
        if len(g)<16: return None
        C,_=robfit(poly(g[:,:2],sh,3),g[:,2:4]); fl.append((3,C))
    b=warp(b_raw,H0,sh,fl); ba,bb=binar(a),binar(b); sa,sb=lines(ba),lines(bb)
    da,db=edt(~sa),edt(~sb); T=TT; sc=[]; 
    for y in range(0,sh[0]-T+1,T):
        for x in range(0,sh[1]-T+1,T):
            u=sa[y:y+T,x:x+T]; v=sb[y:y+T,x:x+T]
            if u.sum()<60 or v.sum()<60: 
                continue
            p=(db[y:y+T,x:x+T][u]<=TOL).mean(); q=(da[y:y+T,x:x+T][v]<=TOL).mean(); sc.append((x,y,2*p*q/(p+q+1e-9)))
    sc=np.array(sc,np.float32).reshape(-1,3)
    t=tiles(a,b,64,64,8); res=np.linalg.norm(t[:,2:4],axis=1) if len(t) else np.array([99.])
    return dict(score=float(np.median(sc[:,2])) if len(sc)>7 else np.nan,ntile=len(sc),good=float((sc[:,2]>.8).mean()) if len(sc) else np.nan,resid=float(np.median(res)),tiles=sc,b=b)
