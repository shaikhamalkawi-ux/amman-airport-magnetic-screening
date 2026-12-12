"""Independent explicit-state lower-bound and cumulative join-count checks.
The count oracle computes an exact product CDF and two-dimensional finite differences;
it does not use the four ownership cases of max_join. Synthetic inputs only.
"""
from itertools import combinations,product
import random,json,time,platform,sys
from paired_depth import Family,max_join
from collections import Counter

def counts_prefix(S,n):
    p=[[0]*(n+2) for _ in range(n+2)]
    for a,b in S:p[a+1][b+1]=1
    for a in range(1,n+2):
        for b in range(1,n+2):p[a][b]+=p[a-1][b]+p[a][b-1]-p[a-1][b-1]
    return p

def join_count(A,B,n):
    a,b=counts_prefix(A,n),counts_prefix(B,n)
    c=[[a[i][j]*b[i][j] for j in range(n+2)] for i in range(n+2)]
    return {(i-1,j-1):c[i][j]-c[i-1][j]-c[i][j-1]+c[i-1][j-1] for i in range(1,n+2) for j in range(1,n+2) if c[i][j]-c[i-1][j]-c[i][j-1]+c[i-1][j-1]>0}

rng=random.Random(1132026); qa=Counter();t0=time.perf_counter()
for n in range(1,15):
    o=list(range(1,n+1));rev=o[::-1]
    for h in range(1,n+1):
        expected={(i,n-j+1) for i in o for j in o if j<=i and (i-j+1>=h if h>=2 else i==j)}
        f=Family(o,rev,[],o,h,h);p=f.states()
        enumerated={(max(s),n-min(s)+1) for s in combinations(o,h)}
        assert set(p)==expected==enumerated
        assert len(p)==(n if h==1 else (n-h+1)*(n-h+2)//2)
        for z,x in p.items():
            c=f.witness(z,x);assert len(c)==h and set(c)<=set(o) and (max(c),n-min(c)+1)==z;qa['lower_bound_witnesses']+=1
        qa['lower_bound_exhaustive_families']+=1
for n in (32,64,128,256):
    o=list(range(1,n+1));h=(n+3)//4;f=Family(o,o[::-1],[],o,h,h);p=f.states();assert len(p)==(n-h+1)*(n-h+2)//2;qa['large_formula_checks']+=1
for case in range(600):
    n=rng.randint(2,24);grid=list(product(range(n+1),repeat=2));A=set(rng.sample(grid,rng.randint(1,len(grid))));B=set(rng.sample(grid,rng.randint(1,len(grid))));P=max_join(A,B,n);r=join_count(A,B,n);assert set(P)==set(r) and sum(r.values())==len(A)*len(B)
    for p,(a,b) in P.items():assert a in A and b in B and p==(max(a[0],b[0]),max(a[1],b[1]));qa['join_witness_checks']+=1
    qa['join_count_oracle_checks']+=1;qa['dense_branch_checks']+=len(A)*len(B)>(n+1)**2
# Same-state example used for the teaching figure: independent direct scan.
a=list('ABCDE');b=list('CAEBD');f=Family(a,b,{'A'},set('BCD'),1,2);p=f.states();r={z:sorted(f.witness(z,x)) for z,x in p.items()};assert r=={(2,4):['A','B'],(3,2):['A','C'],(4,5):['A','D']};assert (2,2) not in r
print(json.dumps(dict(status='PASS',counts=dict(qa),seed=1132026,seconds=time.perf_counter()-t0,python=sys.version,platform=platform.platform(),example={str(k):v for k,v in r.items()}),indent=2))
