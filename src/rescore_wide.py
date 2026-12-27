"""Wide crop of second page for ALL pairs: re-render + rescore with the frozen threshold. Same homographies as pairs.csv."""
import os,sys,csv,json,zipfile,hashlib,cv2,numpy as np,multiprocessing as mp
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *; import extract; from match import load,R
W=4300; D=(W-extract.W)//2; O=R+'/data/wide'
def ex(a):
    b,f=a; extract.W=W
    with zipfile.ZipFile(f'{R}/zips/{b}.zip') as z: g,s=extract.crop(z.read(f'{b}/image/{b}_{f}.jpg'))
    cv2.imwrite(f'{O}/{b}_{f}.png',g); return (b,f),s
def go(p):
    b,f=p['b'],p['fb']; g=cv2.imread(f'{O}/{b}_{f}.png',0); S=np.array([[1,0,D if SD[b,f]=='R' else 0],[0,1,0],[0,0,1.]])
    H=S@np.array(p['H'].split(),float).reshape(3,3); A=ink(load(p['a'],p['fa'])); r=fine(A,ink(g).astype(np.float32),H)
    if r is None: return None
    u=lambda v:(np.clip(v,0,1)*255).astype(np.uint8)
    cv2.imwrite(f"{R}/renders/{p['a']}_{p['fa']}__{b}_{f}.jpg",cv2.merge([u(A),u(A),u(r['b'])]),[1,85])
    x=np.arange(0,1780,10.); q=cv2.perspectiveTransform(np.stack([x,0*x+430],1)[None].astype(np.float32),H)[0,:,0]
    return r['score'],r['good'],r['resid'],r['ntile'],float(((q<0)|(q>=g.shape[1])).mean())
if __name__=='__main__':
    cv2.setNumThreads(1); T=json.load(open(R+'/THRESHOLD.json')); P=list(csv.DictReader(open(R+'/data/pairs.csv'))); os.makedirs(O,exist_ok=True); os.makedirs(R+'/renders',exist_ok=True)
    C=mp.get_context('fork')
    with C.Pool(6) as p: SD=dict(p.map(ex,sorted({(q['b'],q['fb']) for q in P}),chunksize=4))
    print('extracted',len(SD),flush=True)
    with C.Pool(6) as p: o=p.map(go,P,chunksize=4)
    w=csv.writer(open(R+'/data/pairs_wide.csv','w')); w.writerow('a fa b fb score_old resid_old score good resid ntile uncovered same_old same'.split()); n=[0,0]; ch=[]
    sm=lambda s,r,t:bool(float(s)>=T['score_min'] and float(r)<=T['resid_max_px'] and float(t)>=T['min_tiles'])
    for p,r in zip(P,o):
        old=sm(p['score'],p['resid'],p['ntile']); new=bool(r) and sm(r[0],r[2],r[3]); n[0]+=old; n[1]+=new
        w.writerow([p['a'],p['fa'],p['b'],p['fb'],p['score'],p['resid'],*((r[:5]) if r else ['']*5),old,new])
        if old!=new: ch.append((p['a'],p['fa'],p['b'],p['fb'],p['score'],p['resid'],r))
    v=[r for p,r in zip(P,o) if r and p['a']!='200019565']; print('same before/after',n,'changed',ch)
    print('non-565 pairs: min score %.3f max resid %.2f uncovered max %.3f'%(min(r[0] for r in v if r[2]<3),max(r[2] for r in v if r[2]<3),max(r[4] for r in v)))
    v=[r for p,r in zip(P,o) if r and p['a']=='200019565']; print('565 pairs: max score %.3f min resid %.2f'%(max(r[0] for r in v),min(r[2] for r in v))); print('DONE')
