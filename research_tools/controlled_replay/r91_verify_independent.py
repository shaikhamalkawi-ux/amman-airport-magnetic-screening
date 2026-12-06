"""Independent acyclic-priority oracle, numeric-ID replay, and manifest checks."""
import argparse,zipfile,io,json,itertools as it,collections as co,math
from pathlib import Path
from fractions import Fraction as F
import pandas as pd

def target(s):return frozenset(map(int,str(s).split('|')))
def main(a):
 out=Path(a.out);p=Path(a.results);z=zipfile.ZipFile(a.r90);r=zipfile.ZipFile(a.r44)
 for n in ['02_Parent_Evidence/R9_Controlled_Research_Audit.zip','R8_Controlled_Research_Audit.zip','R7_Controlled_Research_Audit.zip','R6_Controlled_Research_Audit.zip']:r=zipfile.ZipFile(io.BytesIO(r.read(n)))
 d=pd.read_csv(r.open('locked_R5/baseline/amman/Source_Reconstructed_Master_44.csv')).query('Sample!=24').set_index('Sample');t=pd.read_csv(z.open('results/source_scenarios_PRIVATE.csv')).set_index('id');assert set(d.index)==set(t.index)
 o=pd.read_csv(z.open('results/paired_orders_PRIVATE.csv'));re=pd.read_csv(z.open('results/paired_recall_PRIVATE.csv'));de=pd.read_csv(z.open('results/paired_depth_PRIVATE.csv'));f=pd.read_csv(p/'target_family_PRIVATE.csv');w=pd.read_csv(p/'global_worlds_PRIVATE.csv');cols=['Fe','Zn','Cu','Cr','Co','Ni','Mn','Pb','Cd'];sources={'workbook':'workbook','thesis_all':'thesis','flagged_only':'flagged_only','publication_all':'publication'};qa=co.Counter();results=[]
 batches={row.batch:target(row.base_order) for row in o.query("scenario=='workbook' and layer=='frozen' and kind=='STATIC' and added=='HF'").itertuples()};
 def check_acyclic(nodes,edges):
  rem=set(nodes);edges=set(edges)
  while rem:
   nxt={n for n in rem if not any(y==n for x,y in edges)}
   if not nxt:return False
   rem-=nxt;edges={(x,y) for x,y in edges if x not in nxt}
  return True
 # enumerate all independent batch target choices and admit iff their cutoff tie arcs have no cycle.
 for s,col in sources.items():
  fam={b:[target(x) for x in f[(f.batch==b)&(f.scenario==s)].target] for b in sorted(batches)};seen=set();n=0;bad=0
  for tup in it.product(*fam.values()):
   edges=set();
   for b,T in zip(fam,tup):
    u=batches[b];assert len(T)==math.ceil(len(u)/4) and T<=u
    for i,j in it.product(T,u-T):
     assert t.loc[i,col]>=t.loc[j,col]
     if t.loc[i,col]==t.loc[j,col]:edges.add((i,j))
   n+=1
   if check_acyclic(t.index,edges):seen.add(tuple(tuple(sorted(x)) for x in tup))
   else:bad+=1
  expected={tuple(tuple(sorted(target(x))) for x in g.sort_values('batch').target) for _,g in w[w.scenario==s].groupby('world')};assert seen==expected;qa['graph_oracle_local_combinations']+=n;qa['graph_oracle_admitted_signatures']+=len(seen);results.append(dict(scenario=s,independent_local_combinations=n,globally_feasible=len(seen),inconsistent=bad))
 pd.DataFrame(results).to_csv(out/'independent_graph_oracle.csv',index=False)
 # independent prefix scanning for numeric ID archival values, unlike rank-order-statistic formula.
 ks=['scenario','layer','kind','added','batch'];R=re.set_index(ks+['budget','metal']);D=de.set_index(ks+['threshold','release']);
 for row in o.itertuples():
  s=row.scenario;u=batches[row.batch];h=math.ceil(len(u)/4);metals=cols if s!='no_Cd' else cols[:-1];T={};
  for m in metals:
   c=t[sources[s]] if m=='Cd' else d[m+'_mgkg'];T[m]=set(sorted(u,key=lambda i:(-c.loc[i],i))[:h])
  A,B=[tuple(map(int,x.split('|'))) for x in [row.base_order,row.added_order]];info=tuple(getattr(row,k) for k in ks)
  for k in [h,math.ceil(len(u)/2)]:
   for m in metals:
    q=R.loc[info+(k,m)];x=F(sum(i in T[m] for i in A[:k]),h);y=F(sum(i in T[m] for i in B[:k]),h);assert [x,y,y-x]==[F(str(q.base_recall)),F(str(q.added_recall)),F(str(q.delta))];qa['nominal_recall_fields']+=3
  for th in ['1/2','3/4','9/10']:
   for rel in [1,2,4,8]:
    def scan(L):
     for k in sorted(set(range(rel,len(u)+1,rel))|{len(u)}):
      if all(F(sum(i in T[m] for i in L[:k]),h)>=F(th) for m in metals):return k
     raise AssertionError()
    x,y=scan(A),scan(B);q=D.loc[info+(th,rel)];assert (x,y,x-y)==(q.base_depth,q.added_depth,q.saving);qa['nominal_depth_fields']+=3
 (out/'QA_independent.json').write_text(json.dumps(dict(qa,status='PASS'),sort_keys=True,indent=2)+'\n');print(dict(qa))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--r90',required=True);p.add_argument('--r44',required=True);p.add_argument('--results',required=True);p.add_argument('--out',required=True);main(p.parse_args())
