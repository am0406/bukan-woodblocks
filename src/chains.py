"""Link sampled pages into blocks (frozen threshold), then books into chains. chains.py BAND tag id... (ids in catalogue-date order; dates only limit which books are compared)"""
import os,sys,json,glob,csv,itertools,collections; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sample_match as sm; from sample_match import *
if __name__=='__main__':
    K=int(sys.argv[1]); tag=sys.argv[2]; ids=sys.argv[3:]; cv2.setNumThreads(1); T=json.load(open(R+'/THRESHOLD.json')); C=mp.get_context('fork'); B=json.load(open(R+'/data/books.json'))
    fs=[f for i in ids for f in sorted(glob.glob(f'{S}/raw/{i}_*.jpg'))]
    with C.Pool(4) as p: o=sum(p.map(prep,fs,chunksize=2),[])
    sm.SD={k:s for k,s,_ in o}; sm.F={k:f for k,s,f in o}; by=collections.defaultdict(list); [by[k[:9]].append(k) for k in sm.F]
    J=[(x,y) for a in range(len(ids)) for b in range(a+1,min(len(ids),a+K+1)) for x in by[ids[a]] for y in by[ids[b]] if x[15:]==y[15:]]
    with C.Pool(4) as p: r=[x for x in p.map(go,J,chunksize=8) if x]
    ok=lambda x:x[3]>=T['score_min'] and x[4]<=T['resid_max_px'] and x[5]>=T['min_tiles']
    best=collections.defaultdict(list)
    for x in sorted(r,key=lambda v:-v[2]):
        u=best[x[0][:9],x[1][:9]]
        if all(x[0]!=z[0] and x[1]!=z[1] for z in u): u.append(x)
    al=[x for u in best.values() for x in u]; csv.writer(open(f'{S}/chain_{tag}.csv','w')).writerows([*x,ok(x)] for x in al)
    print('resid of matches [0,.5,1,1.5,1.8,2.2,2.75,4,..]',np.histogram([x[4] for x in al],[0,.5,1,1.5,1.8,2.2,2.75,4,99])[0])
    for a,i in enumerate(ids): print(B[i]['title'][:2],B[i]['year'],i,len(by[i]),'| same/recut vs next:',' '.join('%d/%d'%(sum(map(ok,best.get((i,j),[]))),sum(not ok(x) for x in best.get((i,j),[]))) for j in ids[a+1:a+K+1]))
    par={}
    def f(x):
        par.setdefault(x,x)
        while par[x]!=x: x=par[x]
        return x
    for x in al:
        if ok(x): par[f(x[0])]=f(x[1])
    g=collections.defaultdict(set); [g[f(x)].add(x) for x in list(par)]
    print('sampled blocks linked in >=2 books',len(g)); L=sorted(((int(B[max(c)[:9]]['year'])-int(B[min(c)[:9]]['year']) if 0 else max(int(B[x[:9]]['year']) for x in c)-min(int(B[x[:9]]['year']) for x in c)),len({x[:9] for x in c}),min(int(B[x[:9]]['year']) for x in c),max(int(B[x[:9]]['year']) for x in c)) for c in g.values())[::-1]
    print('longest (span,books,first,last):',collections.Counter(L).most_common(1) and sorted(collections.Counter(L).items(),reverse=True)[:25])
    print('groups with two pages from one book:',sum(len({x[:9] for x in c})<len(c) for c in g.values()))
