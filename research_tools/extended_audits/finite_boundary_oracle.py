"""Independent finite boundary tests of R109 S3/S5/S6. Synthetic, except declared batch-size check. Standard library only."""
from itertools import product, permutations, combinations
from fractions import Fraction as F
from collections import Counter
from pathlib import Path
import json, sys
C=Counter()
def fam(c,h):
 cut=sorted(c,reverse=True)[h-1]; A={i for i,v in enumerate(c) if v>cut};T=[i for i,v in enumerate(c) if v==cut];r=h-len(A)
 return A,T,r,tuple(frozenset(A|set(u)) for u in combinations(T,r))
def depth_by_scan(order,target,q):
 hit=0
 for i,x in enumerate(order,1):
  hit+=x in target
  if hit>=q:return i
 raise ValueError('infeasible')
def release(n,l,d):return min(n,l*((d+l-1)//l))
def sign(x):return (x>0)-(x<0)
# Exhaust all ternary concentration assignments, all exact target sizes and all relative permutations up to n=4.
for n in range(1,5):
 p=tuple(range(n))
 for h in range(1,n+1):
  # Deduplicate feasible target families; H,T,r determine unique possible sets.
  ff={}
  for chem in product(range(3),repeat=n):
   a,t,r,fs=fam(chem,h);ff[fs]=(a,t,r)
  for fs,(a,t,r) in ff.items():
   for z in permutations(p):
    for k in range(1,n+1):
     b=set(p[:k]);a1=set(z[:k]);w=[int(i in a1)-int(i in b) for i in p];sw=sorted(w[i] for i in t);base=sum(w[i] for i in a)
     vals=[len(a1&f)-len(b&f) for f in fs]
     assert (base+sum(sw[:r]),base+sum(sw[len(sw)-r:]))==(min(vals),max(vals));C['single_metal_cutoff_endpoints']+=1
    for q in range(1,h+1):
     P={(sorted(p.index(i)+1 for i in f)[q-1],sorted(z.index(i)+1 for i in f)[q-1]) for f in fs}
     E={(depth_by_scan(p,f,q),depth_by_scan(z,f,q)) for f in fs}
     assert P==E and len(P)<=n*n;C['single_metal_depth_pairs']+=1
     for l in sorted({1,2,n,n+1,8}):
      ss=[release(n,l,x)-release(n,l,y) for x,y in P]
      tt=[len(p[:min(n,l*((depth_by_scan(p,f,q)+l-1)//l))])-len(z[:min(n,l*((depth_by_scan(z,f,q)+l-1)//l))]) for f in fs]
      assert (min(ss),max(ss))==(min(tt),max(tt))
      separate=max(release(n,l,x) for x,y in P)-max(release(n,l,y) for x,y in P)
      assert min(ss)<=separate<=max(ss);C['release_and_separate_worst_bounds']+=1
# Exhaust two-metal attainable states over n=3, all possible families and relative permutations.
n=3;p=tuple(range(n))
for h in range(1,n+1):
 fams=sorted({fam(c,h)[3] for c in product(range(3),repeat=n)},key=lambda f:str(sorted(tuple(sorted(t)) for t in f)))
 for a,b in product(fams,repeat=2):
  for z in permutations(p):
   for q in range(1,h+1):
    V={(0,0)}
    for fs in [a,b]:
     P={(sorted(p.index(i)+1 for i in f)[q-1],sorted(z.index(i)+1 for i in f)[q-1]) for f in fs}
     V={(max(x,u),max(y,v)) for x,y in V for u,v in P}
    direct=set()
    for f,g in product(a,b):
     # joint prefix completion independent of the coordinate-max implementation
     ds=[]
     for o in [p,z]:
      ds.append(next(k for k in range(1,n+1) if all(len(set(o[:k])&t)>=q for t in (f,g))))
     direct.add(tuple(ds))
    assert V==direct and len(V)<=n*n;C['two_metal_state_sets']+=1
# Exact weight sign over small integer margins, with degenerate and equality cases.
for n in range(1,6):
 for x in product(range(-2,3),repeat=n):
  pos=sum(v for v in x if v>0);neg=-sum(v for v in x if v<0)
  for a,b in [(1,1),(3,2),(5,3),(2,1)]:
   numerator=b*pos-a*neg
   brute=min(sum(w*v for w,v in zip(ws,x)) for ws in product([b,a],repeat=n))
   witness=sum((a if v<0 else b)*v for v in x)
   assert numerator==brute==witness;C['weight_sign_exact']+=1
# Budget vector count using the recorded S1 block-size vector, exact rational breakpoints and open cells.
ns=[a+b for a,b in combinations([4,2,9,2,2,10,2,9,2,1],2)]
points=sorted({F(1,5),F(1,2)}|{F(j,n) for n in ns for j in range(n+1) if F(1,5)<=F(j,n)<=F(1,2)})
vec=lambda x:tuple((x*n).__ceil__() for n in ns)
V={vec(x) for x in points+[(a+b)/2 for a,b in zip(points,points[1:])]}
assert len(ns)==45 and len(V)==28
# Exact counterexamples for assumptions, not field data.
# Separate maxima difference zero hides possible loss and gain; same top target, reversed orders.
fs=[{0},{1}];s=[depth_by_scan((0,1),f,1)-depth_by_scan((1,0),f,1) for f in fs];assert sorted(s)==[-1,1]
# Distinct overlapping batches share tied top records 0,1, opposite orders. Local endpoint witnesses cannot combine.
orders=[((0,1,2),(1,0,2)),((1,0,3),(0,1,3))]
local=[[depth_by_scan(a,f,1)-depth_by_scan(b,f,1) for f in fs] for a,b in orders]
outer=[sum(min(x) for x in local),sum(max(x) for x in local)];coherent=sorted({sum(x[i] for x in local) for i in range(len(fs))});assert outer==[-2,2] and coherent==[0]
# Non-Cartesian cross-metal constraint: both metals must choose identical tied target.
p=(0,1);z=(1,0);pairs=[(depth_by_scan(p,f,1),depth_by_scan(z,f,1)) for f in fs]
product_states={(max(a,c),max(b,d)) for a,b in pairs for c,d in pairs};assert product_states=={(1,2),(2,1),(2,2)} and set(pairs)<product_states
# Hull can include unattainable intermediate integers.
s3={depth_by_scan((0,1,2),f,1)-depth_by_scan((2,1,0),f,1) for f in [{0},{2}]};assert s3=={-2,2}
# Cost sign, equality, E>0 and positive chemical cost; this checks the stated depth-only bound.
for L,E in product(range(-3,6),range(1,6)):
 for c in [F(0),F(1,10),F(1,2),F(1),F(2),F(max(L,0),E)]:
  assert (L-E*c>0)==(L>0 and c<F(L,E));C['cost_cap_boundary']+=1
out={'scope':'Synthetic exhaustive finite boundary verification; recorded S1 block sizes only for budget enumeration. No empirical refit, no field validation, no proof by testing.', 'checks':dict(C),'sum_checks':sum(C.values()),'budget':{'batches':len(ns),'breakpoints':len(points),'open_intervals':len(points)-1,'distinct_vectors':len(V)},'counterexamples':{'separate_worst_difference':0,'paired_range':[-1,1],'overlap_outer':outer,'overlap_coherent_values':coherent,'cross_metal_product_states':sorted(product_states),'cross_metal_constrained_states':sorted(pairs),'attainable_values_with_gap':sorted(s3)}}
Path(sys.argv[1] if len(sys.argv)>1 else 'Finite_Boundary_QA.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
