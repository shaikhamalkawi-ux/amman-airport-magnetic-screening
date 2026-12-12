"""R106 synthetic-only extract; no private archive access. Original mathematical test body preserved."""
from fractions import Fraction as F
from itertools import product,combinations,permutations
import random,collections,json,sys
from pathlib import Path
# Independent finite oracles, deterministic synthetic fixtures only; no empirical refits.
rng=random.Random(1062026)
counts=collections.Counter()
for _ in range(300):
 n=rng.randint(2,8);x=[F(rng.randint(-5,5),rng.randint(1,4)) for i in range(n)];rho=rng.choice([F(1),F(3,2),F(2),F(5,3)])
 Ppos=sum(v for v in x if v>0);Q=sum(-v for v in x if v<0)
 vmin=min(sum(w*v for w,v in zip(ws,x))/sum(ws) for ws in product([F(1),rho],repeat=n))
 assert (vmin>0)==(Ppos-rho*Q>0) and (vmin==0)==(Ppos-rho*Q==0);counts['weight_ratio_sign']+=1

def families(c,h):
 t=sorted(c,reverse=True)[h-1];H={i for i,x in enumerate(c) if x>t};T=[i for i,x in enumerate(c) if x==t];k=h-len(H)
 return H,T,k,[frozenset(H|set(u)) for u in combinations(T,k)]

def prefix_depth(order,C,q):
 for i in range(1,len(order)+1):
  if len(set(order[:i])&C)>=q:return i
 raise AssertionError

for _ in range(300):
 n=rng.randint(3,7);M=rng.randint(1,3);h=rng.randint(1,min(3,n));k=rng.randint(1,n);tau=rng.choice([F(1,2),F(3,4),F(1)]);q=(tau*h).__ceil__();p=list(range(n));r=p.copy();rng.shuffle(p);rng.shuffle(r)
 A0=set(p[:k]);A1=set(r[:k]);fams=[];states={(0,0)}
 for m in range(M):
  c=[rng.randrange(4) for j in range(n)];H,T,u,fs=families(c,h);fams.append(fs)
  w=[int(i in A1)-int(i in A0) for i in range(n)];base=sum(w[i] for i in H);ws=sorted(w[i] for i in T)
  expected=(F(base+sum(ws[:u]),h),F(base+sum(ws[len(ws)-u:] if u else []),h))
  obs=[F(len(A1&C)-len(A0&C),h) for C in fs];assert expected==(min(obs),max(obs));counts['paired_cutoff_recall']+=1
  Pm={(sorted(p.index(i)+1 for i in C)[q-1],sorted(r.index(i)+1 for i in C)[q-1]) for C in fs}
  states={(max(a,c),max(b,d)) for a,b in states for c,d in Pm}
 exact={(max(prefix_depth(p,C,q) for C in cs),max(prefix_depth(r,C,q) for C in cs)) for cs in product(*fams)}
 assert states==exact;counts['paired_state_sets']+=1
 for ell in (1,2,4,8):
  g=lambda x:min(n,ell*((x+ell-1)//ell))
  dp=[g(x)-g(y) for x,y in states];direct=[min(n,ell*((x+ell-1)//ell))-min(n,ell*((y+ell-1)//ell)) for x,y in exact]
  assert (min(dp),max(dp))==(min(direct),max(direct));counts['release_endpoints']+=1
# Test common total tie refinement criterion vs direct permutation search.
for _ in range(300):
 n=rng.randint(4,6);chem=[rng.randint(0,2) for i in range(n)];edges=set();chosen=[]
 for b in range(rng.randint(2,4)):
  ids=sorted(rng.sample(range(n),rng.randint(2,n)));h=rng.randint(1,len(ids));H,T,k,fs=families([chem[i] for i in ids],h);C=rng.choice(fs);chosen.append((ids,h,{ids[i] for i in C}));edges.update((ids[i],ids[j]) for i in T if i in C for j in T if j not in C)
 remaining=set(range(n));ee=set(edges)
 while remaining:
  roots={v for v in remaining if not any(j==v for i,j in ee)}
  if not roots:break
  remaining-=roots;ee={(i,j) for i,j in ee if i not in roots}
 acyclic=not remaining
 feasible=False
 for perm in permutations(range(n)):
  rank={v:i for i,v in enumerate(perm)}
  if all(set(sorted(ids,key=lambda i:(-chem[i],rank[i]))[:h])==C for ids,h,C in chosen):feasible=True;break
 assert acyclic==feasible;counts['shared_tie_graph']+=1
out={"synthetic_oracles":dict(counts),"sum_checks":sum(counts.values()),"scope":"Synthetic finite implementation checks; no empirical recalculation or physical validation."}
Path(sys.argv[1] if len(sys.argv)>1 else "Shared_Tie_QA.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps(out,indent=2))
