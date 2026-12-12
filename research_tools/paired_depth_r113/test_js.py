import json,random,subprocess,itertools
from pathlib import Path
from paired_depth import Family,exhaustive,joint,bounds
rng=random.Random(11221);fixtures=[]
for j in range(1000):
 n=rng.randint(1,15);a=list(map(str,range(n)));b=rng.sample(a,n);H=[];T=[]
 for i in a:
  x=rng.randrange(3)
  if x==1:H.append(i)
  if x==2:T.append(i)
 k=rng.randint(0,len(T));
 if not len(H)+k:T=a[:];k=1
 q=rng.randint(1,len(H)+k);P=exhaustive(a,b,H,T,k,q);fixtures.append(dict(A=a,B=b,H=H,T=T,k=k,q=q,expected=sorted([x*(n+1)+y for x,y in P])))
Path('js_fixtures.json').write_text(json.dumps(fixtures))
