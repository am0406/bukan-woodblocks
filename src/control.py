"""Synthetic recut control: page with irregular carving displacement (sd mm, correlation length mm) + stroke-width jitter + blur, then same scoring."""
import os,sys,cv2,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
def recut(n,sd,cl,seed,smooth=True):
    r=np.random.default_rng(seed); h,w=n.shape
    def fld(s,c):
        f=cv2.GaussianBlur(r.standard_normal((h,w)).astype(np.float32),(0,0),c*PXMM); return f/f.std()*s*PXMM
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    dx,dy=(fld(sd,cl),fld(sd,cl)) if sd else (0,0)
    x=xx+dx+4*np.sin(xx/600); y=yy+dy+3*np.sin(xx/500+1)          # plus smooth paper warp
    m=cv2.remap(n.astype(np.float32),x.astype(np.float32),y.astype(np.float32),cv2.INTER_LINEAR,borderValue=1.)
    return np.clip(m+fld(.004,1.)+r.normal(0,.03,(h,w)).astype(np.float32),0,1.1)
def ev(a):
    f,sd,cl,seed=a; n=ink(cv2.imread(f,0)); r=fine(n,recut(n,sd,cl,seed),np.eye(3))
    return None if r is None else (r['score'],r['good'],r['resid'])
