import csv,os,sys,collections
P=[r for r in csv.reader(open(os.path.join(os.environ.get('BUKAN_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))),f'sample/chain_{sys.argv[1]}.csv'))) if r[-1]=='True']; p={}
def f(x):
    p.setdefault(x,x)
    while p[x]!=x: x=p[x]
    return x
for r in P: p[f(r[0])]=f(r[1])
g=collections.defaultdict(set); [g[f(x)].add(x) for x in list(p)]
c=[{x[:9] for x in b} for b in g.values()]; bad=sum(len(a)<len(b) for a,b in zip(c,g.values()))
ids=sorted({i for a in c for i in a}); E={(r[0],r[1]) for r in P}|{(r[1],r[0]) for r in P}
q=[b for b in g.values() if len({x[:9] for x in b})>=4]; full=sum(all((x,y) in E for x in b for y in b if x!=y) for b in q)
print('pages in 4+ books',len(q),'| all pairs directly matched',full,'| in all',len(ids),'books',sum(len(a)==len(ids) for a in c),'| conflicts',bad,'| pages in 2,3,4,5 books',[sum(len(a)==k for a in c) for k in(2,3,4,5)])
print('of the 4+ groups, containing first and last book:',sum({sys.argv[2],sys.argv[3]}<={x[:9] for x in b} for b in q))
# physical sheets: left face (b) of frame n and right face (a) of frame n+1 are the two sides of one folded leaf = one block
r0=sys.argv[2]; s=set()
for b in q:
    for x in b:
        if x[:9]==r0: n=int(x[10:15]); s.add(n if x[15]=='b' else n-1)
print('distinct sheets (physical blocks) in 4+ books, counted in book',r0,':',len(s))
