"""Provisional shared-block test on sampled pages, frozen threshold. Usage: sample_match.py id... ; appends new book pairs to sample/pairs.csv"""
import os,sys,csv,json,glob,itertools,collections,cv2,numpy as np,multiprocessing as mp
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import extract; from match import *
S=R+'/sample'; D=370
def spread(g3):
    """two-page frame -> (right face, left face), cut at the binding shadow; None if single-page format"""
    s=cv2.resize(g3,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); lab=cv2.cvtColor(s,cv2.COLOR_BGR2LAB).astype(int)
    m=cv2.morphologyEx(((lab[...,0]>150)&(lab[...,2]>130)).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((15,15)))
    n,_,st,_=cv2.connectedComponentsWithStats(m); x,y,w,h,_=[int(v)*4 for v in st[1+st[1:,4].argmax()]]
    if h<1100: return None
    g=cv2.cvtColor(g3,cv2.COLOR_BGR2GRAY); c=x+w//2; r=w//12
    top=g[y+20:y+120,c-r:c+r].mean(0); bot=g[y+h-120:y+h-20,c-r:c+r].mean(0); v=cv2.GaussianBlur((top+bot).astype(np.float32)[None],(0,0),4)[0]
    k=c-r+int(v.argmin()); M=30; y0,y1=max(0,y-12),y+h+12
    return g[y0:y1,k-M:x+w+M],g[y0:y1,max(0,x-M):k+M]
def prep(f):
    k=os.path.basename(f)[:-4]; im=cv2.imread(f); sp=spread(im); out=[]
    if sp:
        for t,g in zip('ab',sp): cv2.imwrite(f'{S}/crop/{k}{t}.png',g); cv2.imwrite(f'{S}/crop/{k}{t}_w.png',g); out.append((k+t,'S',feats(g,700)))
        return out
    im=cv2.resize(im,(5616,3744),interpolation=cv2.INTER_LINEAR); buf=cv2.imencode('.bmp',im)[1].tobytes()
    extract.W=3560; r=extract.crop(buf); extract.W=4300; q=extract.crop(buf)
    if r is None: return []
    cv2.imwrite(f'{S}/crop/{k}.png',r[0]); cv2.imwrite(f'{S}/crop/{k}_w.png',q[0]); return [(k,r[1],feats(r[0],700))]
def go(a):
    x,y=a; k,H,e=rans(F[x],F[y])
    if k<15: return None
    H=np.array([[1,0,D if SD[y]=='R' else 0],[0,1,0],[0,0,1.]])@H
    r=fine(ink(cv2.imread(f'{S}/crop/{x}.png',0)),ink(cv2.imread(f'{S}/crop/{y}_w.png',0)).astype(np.float32),H)
    return None if r is None else (x,y,k,r['score'],r['resid'],r['ntile'],r['good'])
if __name__=='__main__':
    cv2.setNumThreads(1); os.makedirs(S+'/crop',exist_ok=True); T=json.load(open(R+'/THRESHOLD.json')); ids=sys.argv[1:]
    C=mp.get_context('fork'); fs=[f for i in ids for f in sorted(glob.glob(f'{S}/raw/{i}_*.jpg'))]
    with C.Pool(6) as p: o=sum(p.map(prep,fs,chunksize=2),[])
    SD={k:s for k,s,_ in o}; F={k:f for k,s,f in o if s}; by=collections.defaultdict(list); [by[k[:9]].append(k) for k in F]
    J=[(x,y) for a,b in itertools.combinations(ids,2) for x in by[a] for y in by[b]]
    with C.Pool(6) as p: r=[x for x in p.map(go,J,chunksize=8) if x]
    best={}; 
    for x in sorted(r,key=lambda v:-v[2]):
        k=(x[0][:9],x[1][:9]); u=best.setdefault(k,[]); 
        if all(x[0]!=z[0] and x[1]!=z[1] for z in u): u.append(x)
    ok=lambda x:x[3]>=T['score_min'] and x[4]<=T['resid_max_px'] and x[5]>=T['min_tiles']
    with open(f'{S}/pairs_{ids[0]}_{len(ids)}.csv','w') as h: w=csv.writer(h); [w.writerow([*x,ok(x)]) for u in best.values() for x in u]
    B=json.load(open(R+'/data/books.json')); n=lambda i:B[i]['title'][:2]+B[i]['year']
    print('same-block/recut-or-unclear pages, rows vs columns'); print(' '*9,*[B[i]['year'].rjust(5) for i in ids])
    for a,i in enumerate(ids): print(n(i).ljust(7),*['    .' if j<=i_ else ('%d/%d'%(sum(map(ok,best.get((i,ids[j]),[]))),sum(not ok(x) for x in best.get((i,ids[j]),[])))).rjust(5) for i_,j in [(a,j) for j in range(len(ids))]])
    v=[x for u in best.values() for x in u]; print('resid of all matches',np.histogram([x[4] for x in v],[0,.5,1,1.5,1.8,2.2,2.75,4,99])[0])
