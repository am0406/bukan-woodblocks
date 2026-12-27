"""Summarise chains from sample/chain_large.csv: runs of books connected by same-block pages; distinct sampled blocks in 4+ books."""
import csv,json,os,collections
R=os.environ.get('BUKAN_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B=json.load(open(R+'/data/books.json')); P=[r for r in csv.reader(open(R+'/sample/chain_large.csv')) if r[-1]=='True']
def uf(E):
    p={}
    def f(x):
        p.setdefault(x,x)
        while p[x]!=x: x=p[x]
        return x
    for a,b in E: p[f(a)]=f(b)
    g=collections.defaultdict(set); [g[f(x)].add(x) for x in list(p)]; return list(g.values())
n=collections.Counter((r[0][:9],r[1][:9]) for r in P); bk=uf(n); bl=uf((r[0],r[1]) for r in P)
for c in sorted(bk,key=lambda c:min(B[i]['year'] for i in c)):
    y=sorted((int(B[i]['year']),i) for i in c); m=[b for b in bl if {x[:9] for x in b}<=c]
    q=[b for b in m if len({x[:9] for x in b})>=4]
    print(f"{y[0][0]}-{y[-1][0]} span {y[-1][0]-y[0][0]} books {len(c)} | sampled blocks linked {len(m)}, in 4+ books {len(q)} | weakest link {min(v for k,v in n.items() if k[0] in c)}",' '.join(f"{B[i]['title'][:2]}{a}:{i[-4:]}" for a,i in y))
