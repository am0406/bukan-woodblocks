"""Re-render the same 40 overlays with a wider crop of the second page, and rescore them with the fixed threshold."""
import os,sys,csv,json,zipfile,cv2,numpy as np,multiprocessing as mp
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *; import extract; from match import load,R
extract_W=4300; D=(extract_W-extract.W)//2
def go(a):
    k,p=a; b,f=k['b'],k['fb']; extract.W=extract_W
    with zipfile.ZipFile(f'{R}/zips/{b}.zip') as z: n=[x for x in z.namelist() if x.endswith(f'_{f}.jpg')][0]; g,side=extract.crop(z.read(n))
    S=np.array([[1,0,D if side=='R' else 0],[0,1,0],[0,0,1.]]); H=S@np.array(p['H'].split(),float).reshape(3,3)
    A=ink(load(k['a'],k['fa'])); r=fine(A,ink(g).astype(np.float32),H); u=lambda v:(np.clip(v,0,1)*255).astype(np.uint8)
    cv2.imwrite(f"{R}/overlays/{int(k['overlay']):02d}.png",cv2.merge([u(A),u(A),u(r['b'])]))
    x=np.arange(0,1780,10.); q=cv2.perspectiveTransform(np.stack([x,0*x+430],1)[None].astype(np.float32),H)[0,:,0]
    return k['overlay'],r['score'],r['resid'],r['ntile'],float(((q<0)|(q>=g.shape[1])).mean())
if __name__=='__main__':
    cv2.setNumThreads(1); T=json.load(open(R+'/THRESHOLD.json')); P={(p['a'],p['fa'],p['b'],p['fb']):p for p in csv.DictReader(open(R+'/data/pairs.csv'))}
    K=list(csv.DictReader(open(R+'/data/overlay_key.csv')))
    with mp.get_context('fork').Pool(6) as pool: o=pool.map(go,[(k,P[k['a'],k['fa'],k['b'],k['fb']]) for k in K])
    ok=[x for x in o if x[1]>=T['score_min'] and x[2]<=T['resid_max_px']]
    print('still same-block',len(ok),'of',len(o),'min score %.2f max resid %.2f'%(min(x[1] for x in o),max(x[2] for x in o)),'max uncovered %.3f'%max(x[4] for x in o)); print('fails',[x for x in o if x not in ok])
