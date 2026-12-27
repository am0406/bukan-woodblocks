"""Apply the committed THRESHOLD.json, link same-block pairs into blocks, write 40 unlabeled overlays."""
import os,sys,csv,json,itertools,collections,random,cv2,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *; import multiprocessing as mp; from match import load,R
def ov(a):
    i,p=a; H=np.array(p['H'].split(),float).reshape(3,3)
    A=ink(load(p['a'],p['fa'])); B=ink(load(p['b'],p['fb'])).astype(np.float32); r=fine(A,B,H); c=np.clip
    A8,B8=(c(A,0,1)*255).astype(np.uint8),(c(r['b'],0,1)*255).astype(np.uint8)
    cv2.imwrite(f'{R}/overlays/{i:02d}.png',cv2.merge([A8,A8,B8]))   # BGR: A only=red, B only=cyan, both=black
if __name__=='__main__':
    cv2.setNumThreads(1); T=json.load(open(f'{R}/THRESHOLD.json')); P=list(csv.DictReader(open(f'{R}/data/pairs.csv')))
    for p in P: 
        s=float(p['score']); g=float(p['resid']); p['same']=bool(s>=T['score_min'] and g<=T['resid_max_px'] and float(p['ntile'])>=T['min_tiles'])
    S=[p for p in P if p['same']]
    for k in sorted({(p['a'],p['b']) for p in P}):
        q=[p for p in P if (p['a'],p['b'])==k]; print(*k,'matched',len(q),'same-block',sum(p['same'] for p in q))
    par={}
    def f(x):
        par.setdefault(x,x)
        while par[x]!=x: x=par[x]
        return x
    for p in S: par[f((p['a'],p['fa']))]=f((p['b'],p['fb']))
    C=collections.defaultdict(list)
    for x in list(par): C[f(x)].append(x)
    bad=[c for c in C.values() if len({b for b,_ in c})<len(c)]; ok=[c for c in C.values() if len({b for b,_ in c})==len(c)]
    print('linked groups',len(C),'conflicting (two pages of one book)',len(bad)); print('page-faces by number of books',sorted(collections.Counter(len(c) for c in ok).items()))
    E={((p['a'],p['fa']),(p['b'],p['fb'])) for p in S}; 
    full=[c for c in ok if len(c)>=4]; lk=[sum(((x,y) in E or (y,x) in E) for x,y in itertools.combinations(c,2))/(len(c)*(len(c)-1)/2) for c in full]
    print('faces in 4+ books',len(full),'of which every pair directly matched',sum(v==1 for v in lk))
    json.dump([sorted(c) for c in ok],open(f'{R}/data/blocks.json','w'))
    rng=random.Random(20261226); pick=rng.sample(S,min(40,len(S))); os.makedirs(f'{R}/overlays',exist_ok=True)
    with mp.get_context('fork').Pool(6) as pool: pool.map(ov,list(enumerate(pick,1)))
    with open(f'{R}/data/overlay_key.csv','w') as h:
        w=csv.writer(h); w.writerow('overlay a fa b fb score resid'.split()); [w.writerow([i,p['a'],p['fa'],p['b'],p['fb'],p['score'],p['resid']]) for i,p in enumerate(pick,1)]
