import csv,os,numpy as np
P=list(csv.DictReader(open(os.path.join(os.environ.get('BUKAN_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'data/pairs.csv')))); g=lambda k:np.array([float(p[k]) for p in P])
s,r,i,e,n,x=map(g,('score','resid','inliers','extent','ntile','second')); print(len(P),'nan',np.isnan(s).sum())
print('score hist',list(zip(np.arange(0,1,.05).round(2),np.histogram(s[~np.isnan(s)],np.arange(0,1.01,.05))[0])))
print('resid hist',list(zip(np.arange(0,8,.25),np.histogram(r[~np.isnan(r)],np.arange(0,8.01,.25))[0])))
print('inliers pct',np.percentile(i,[0,5,25,50,75,95]),'runner-up pct',np.percentile(x,[50,90,99,100]))
o=np.argsort(np.nan_to_num(s))[:60]
for k in o: p=P[k]; print(*[p[c] for c in 'a fa b fb inliers extent second ntile'.split()],*['%.2f'%float(p[c]) for c in('score','good','resid')])
