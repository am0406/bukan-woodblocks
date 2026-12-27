"""All pages x all pages for each book pair; mutual-best by RANSAC inliers; then fine line agreement. IDs only, no dates."""
import os,sys,glob,itertools,csv,time,cv2,numpy as np
import multiprocessing as mp; Pool=mp.get_context("fork").Pool
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
R=os.environ.get('BUKAN_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); 
def load(b,f): return cv2.imread(f'{R}/data/{b}/{f}.png',0)
def fe(a):
    b,f=a; return feats(load(b,f),700)
def rans(A,B):
    p,q=match(A,B)
    if len(p)<12: return 0,None,0
    H,m=cv2.findHomography(p,q,cv2.USAC_MAGSAC,6.,maxIters=2000)
    if H is None: return 0,None,0
    d=np.linalg.det(H[:2,:2]); k=int(m.sum())
    if not .8<d<1.25 or abs(H[0,1])>.15 or abs(H[1,0])>.15: return 0,None,0
    P=p[m.ravel()>0]; ext=(np.ptp(P[:,0])*np.ptp(P[:,1]))/(1780*860)
    return k,H,ext
def row(a):
    ba,i,bb=a; out=[]
    A=F[ba][i]
    for j,B in enumerate(F[bb]):
        k,H,e=rans(A,B)
        if k>=15: out.append((i,j,k,H,e))
    return ba,bb,out
def fin(a):
    ba,fa,bb,fb,H=a
    r=fine(ink(load(ba,fa)),ink(load(bb,fb)).astype(np.float32),H)
    return None if r is None else (r['score'],r['good'],r['resid'],r['ntile'])
if __name__=='__main__':
    cv2.setNumThreads(1); os.environ['OPENBLAS_NUM_THREADS']='1'
    books=sys.argv[1:]; N={b:sorted(os.path.basename(p)[:-4] for p in glob.glob(f'{R}/data/{b}/*.png')) for b in books}
    t=time.time()
    with Pool(8) as p: F={b:p.map(fe,[(b,f) for f in N[b]]) for b in books}
    print('features %.0fs'%(time.time()-t),flush=True)
    J=[(a,i,b) for a,b in itertools.combinations(books,2) for i in range(len(N[a]))]
    with Pool(8) as p: rs=p.map(row,J,chunksize=8)          # fork: F is shared
    cand={}
    for a,b,o in rs: cand.setdefault((a,b),[]).extend(o)
    print('coarse %.0fs'%(time.time()-t),flush=True)
    K=[];amb=[]
    for (a,b),o in cand.items():
        bi,bj={},{}
        for x in o:
            bi.setdefault(x[0],[]).append(x); bj.setdefault(x[1],[]).append(x)
        for x in o:
            r1=sorted((y[2] for y in bi[x[0]]),reverse=True); r2=sorted((y[2] for y in bj[x[1]]),reverse=True)
            if x[2]==r1[0]==r2[0] : K.append((a,N[a][x[0]],b,N[b][x[1]],x[3],x[2],x[4],max(r1[1:2]+r2[1:2]+[0])))
    with Pool(8) as p: fr=p.map(fin,[k[:5] for k in K],chunksize=4)
    print('fine %.0fs'%(time.time()-t),flush=True)
    with open(f'{R}/data/pairs.csv','w') as f:
        w=csv.writer(f); w.writerow('a fa b fb inliers extent second score good resid ntile H'.split())
        for k,r in zip(K,fr): w.writerow([*k[:4],k[5],round(k[6],3),k[7],*(r or ['nan']*4),' '.join(f'{v:.8g}' for v in k[4].ravel())])
