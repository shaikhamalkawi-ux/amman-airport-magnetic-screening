import argparse,collections as C,itertools as I,math,hashlib,zipfile,io,json
from pathlib import Path
from fractions import Fraction as F
import pandas as pd
SC=['workbook','thesis_all','flagged_only','publication_all']; MET=['Fe','Zn','Cu','Cr','Co','Ni','Mn','Pb','Cd']; TH=['1/2','3/4','9/10']; REL=[1,2,4,8];K=['layer','kind','added'];Q=C.Counter()
def H(b):return hashlib.sha256(b).hexdigest()
def zz(p,s):
 b=Path(p).read_bytes();assert H(b)==s;z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None;return z
def tab(z,n):return pd.read_csv(io.BytesIO(z.read('results/'+n+'.csv')))
def ids(s):return tuple(map(int,s.split('|')))
def fmt(x):return '|'.join(map(str,sorted(x)))
def cut(v,u,h):
 q=sorted([v[i] for i in u],reverse=True)[h-1];a=frozenset(i for i in u if v[i]>q);t=frozenset(i for i in u if v[i]==q);return a,t,h-len(a),q
def fam(c):
 a,t,k,q=c;return {a|frozenset(p) for p in I.combinations(sorted(t),k)}
def mean(v):return sum(v,F(0))/len(v)
def status(l,u):return 'positive' if l>0 else 'negative' if u<0 else 'zero' if l==u==0 else 'mixed_or_boundary'
def main(a):
 out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
 def save(n,x):pd.DataFrame(x).to_csv(out/(n+'.csv'),index=False)
 z=zz(a.r90,'8a6353f2a0429285207abfd9fa38ed02e08139c1f431d996ecade0db03695c83');r=zz(a.r44,'f3ca100177a220faaa722650526bc89a5f9e9a4d7960aa3d373e5f24fc209c9a')
 for line in z.read('SHA256SUMS.txt').decode().splitlines():
  s,n=line.split(maxsplit=1);assert H(z.read(n.strip()))==s;Q['R90_manifest']+=1
 for n in ['02_Parent_Evidence/R9_Controlled_Research_Audit.zip','R8_Controlled_Research_Audit.zip','R7_Controlled_Research_Audit.zip','R6_Controlled_Research_Audit.zip']:
  r=zipfile.ZipFile(io.BytesIO(r.read(n)));assert r.testzip() is None
 raw=r.read('locked_R5/baseline/amman/Source_Reconstructed_Master_44.csv');assert H(raw)=='e1804049d7e2819e8b1228eb55db81524caaa18cb6d4745000c20d3ce609d105'
 d=pd.read_csv(io.BytesIO(raw)).dropna(subset=['Fine_LF_reconstructed','Coarse_LF_reconstructed','Fine_FD_pct','Coarse_FD_pct']).set_index('Sample').sort_index();c=tab(z,'source_scenarios_PRIVATE').set_index('id').sort_index();assert len(d)==43 and list(d.index)==list(c.index) and 24 not in d.index;assert max(abs(d.Cd_mgkg-c.workbook))<1e-10;assert list(c.index[c.flagged])==[16,22,23,44]
 v={m:d[m+'_mgkg'].to_dict() for m in MET[:-1]};assert all(len(set(t.values()))==43 for t in v.values());cd={s:c[k].to_dict() for s,k in zip(SC,['workbook','thesis','flagged_only','publication'])}
 o=tab(z,'paired_orders_PRIVATE');rr=tab(z,'paired_recall_PRIVATE');dd=tab(z,'paired_depth_PRIVATE');bats={r.batch:(frozenset(ids(r.base_order)),int(r.h)) for r in o.query("scenario=='workbook' and layer=='frozen' and kind=='STATIC' and added=='HF'").itertuples()};assert len(bats)==45
 for b,(u,h) in bats.items():assert h==math.ceil(len(u)/4) and u==frozenset(d.index[d.StationNumber.isin(ids(b))]);Q['geometry']+=1
 cuts={};tr=[];fr=[];mr=[]
 for b,(u,h) in (bats|{'FULL43':(frozenset(d.index),11)}).items():
  fs={s:fam(cut(x,u,h)) for s,x in cd.items()};cuts[b]=fs;U=set.union(*fs.values());N=set.intersection(*(set(t) for t in U));P=set.union(*(set(t) for t in U));loose=math.comb(len(P-N),h-len(N));assert loose>=len(U)
  tr.append(dict(batch=b,n=len(u),h=h,distinct_targets=len(U),necessary=len(N),possible=len(P),ambiguous=len(P-N),loose_combinations=loose,spurious=loose-len(U),necessary_ids=fmt(N),possible_ids=fmt(P),max_replaced=max(len(x-y) for x in fs['workbook'] for y in U)))
  for s,t in fs.items():
   for x in sorted(t,key=lambda x:sorted(x)):fr.append(dict(batch=b,scenario=s,target=fmt(x)))
  for i in sorted(u):mr.append(dict(batch=b,id=i,status='necessary' if i in N else 'possible_only' if i in P else 'excluded',sources_possible='|'.join(s for s,t in fs.items() if any(i in x for x in t))))
 save('target_certificate_PRIVATE',tr);save('target_family_PRIVATE',fr);save('target_membership_PRIVATE',mr)
 worlds=[];wrows=[];sigrows=[]
 for s,x in cd.items():
  active=C.defaultdict(list);fixed={}
  for b,(u,h) in bats.items():
   A,T,k,q=cut(x,u,h)
   if k==len(T):fixed[b]=A|T
   else:active[q].append((b,A,T,k))
  groups=[]
  for q,ls in sorted(active.items()):
   U=sorted(set.union(*(set(t) for b,a,t,k in ls)));unique={}
   for p in I.permutations(U):
    m={b:a|frozenset([i for i in p if i in t][:k]) for b,a,t,k in ls};unique.setdefault(tuple(fmt(m[b]) for b,a,t,k in ls),(p,m));Q['priority_permutations']+=1
   for j,(p,m) in enumerate(unique.values()):
    for b,A,T,k in ls:assert m[b] in cuts[b][s];Q['priority_witness_checks']+=1
    sigrows.append(dict(scenario=s,tie_value=q,priority='|'.join(map(str,p)),batches=';'.join(b for b,A,T,k in ls),signature=';'.join(fmt(m[b]) for b,A,T,k in ls)))
   groups.append(list(unique.values()))
  signatures=set()
  for j,choice in enumerate(I.product(*groups)):
   t=dict(fixed);w=[]
   for p,m in choice:t.update(m);w.append('|'.join(map(str,p)))
   signature=tuple(fmt(t[b]) for b in sorted(bats));assert signature not in signatures;signatures.add(signature);wid=f'{s}:{j:02}';worlds.append((wid,s,t))
   for b in sorted(bats):wrows.append(dict(world=wid,scenario=s,batch=b,target=fmt(t[b]),priority=';'.join(w)))
  for b in bats:assert {t[b] for w,sc,t in worlds if sc==s}==cuts[b][s];Q['global_projection_checks']+=1
 save('global_worlds_PRIVATE',wrows);save('tie_signatures_PRIVATE',sigrows);worlds.append(('no_Cd:00','no_Cd',{}));routes=list(o[K].drop_duplicates().itertuples(index=False,name=None));assert len(routes)==6
 O=o.set_index(['scenario']+K+['batch']);R=rr.set_index(['scenario']+K+['batch','budget','metal']);D=dd.set_index(['scenario']+K+['batch','threshold','release']);assert O.index.is_unique and R.index.is_unique and D.index.is_unique
 base={b:{m:next(iter(fam(cut(x,u,h)))) for m,x in v.items()} for b,(u,h) in bats.items()};BR=C.defaultdict(set);BD=C.defaultdict(set);WR=[];WD=[]
 for w,s,t in worlds:
  metals=MET[:-1] if s=='no_Cd' else MET
  for route in routes:
   acc=C.defaultdict(list);sv=C.defaultdict(list)
   for b,(u,h) in bats.items():
    row=O.loc[(s,*route,b)];A,B=ids(row.base_order),ids(row.added_order);assert set(A)==set(B)==u;n=len(u);T=dict(base[b]);
    if s!='no_Cd':T['Cd']=t[b]
    p0={i:j+1 for j,i in enumerate(A)};p1={i:j+1 for j,i in enumerate(B)}
    for quota,k in [('quarter',h),('half',math.ceil(n/2))]:
     for m in metals:
      x=F(len(set(A[:k])&T[m]),h);y=F(len(set(B[:k])&T[m]),h);acc[quota,m].append(y-x);BR[s,*route,b,k,m].add((x,y,y-x))
    for th in TH:
     k=math.ceil(F(th)*h);a0=max(sorted(p0[i] for i in T[m])[k-1] for m in metals);a1=max(sorted(p1[i] for i in T[m])[k-1] for m in metals)
     for rel in REL:
      x,y=[min(n,math.ceil(F(j,rel))*rel) for j in [a0,a1]];sv[th,rel].append(x-y);BD[s,*route,b,th,rel].add((x,y,x-y))
   for (quota,m),x in acc.items():WR.append(dict(world=w,scenario=s,**dict(zip(K,route)),quota=quota,metal=m,delta=mean(x)))
   minimum=min(mean(acc['quarter',m]) for m in metals);macro=mean([mean(acc['quarter',m]) for m in metals]);
   for (th,rel),x in sv.items():WD.append(dict(world=w,scenario=s,**dict(zip(K,route)),threshold=th,release=rel,saving=sum(x),worst_metal=minimum,macro=macro,gate=int(minimum>=0 and sum(x)>0)))
 for k,row in R.iterrows():
  v=BR[k];assert (min(x[2] for x in v),max(x[2] for x in v))==(F(str(row.paired_lo)),F(str(row.paired_hi)));assert (F(str(row.base_recall)),F(str(row.added_recall)),F(str(row.delta))) in v;Q['R90_recall_checks']+=3
 for k,row in D.iterrows():
  v=BD[k];assert (min(x[2] for x in v),max(x[2] for x in v))==(row.paired_lo,row.paired_hi);assert (row.base_depth,row.added_depth,row.saving) in v;Q['R90_depth_checks']+=3
 assert len(BR)==len(R) and len(BD)==len(D);save('world_recall',WR);save('world_depth',WD)
 dc=[];rc=[]
 def enclosure(world,scs,local,agg):
  vals=[x[1] for x in world];l,h=min(vals),max(vals);sl=[];su=[]
  for s in scs:
   sl.append(agg([min(local(s,b)) for b in bats]));su.append(agg([max(local(s,b)) for b in bats]))
  l1,h1=min(sl),max(su);l2=agg([min(min(local(s,b)) for s in scs) for b in bats]);h2=agg([max(max(local(s,b)) for s in scs) for b in bats]);assert l2<=l1<=l<=h<=h1<=h2;Q['enclosure']+=1
  return dict(exact_lo=l,exact_hi=h,lo_world=world[vals.index(l)][0],hi_world=world[vals.index(h)][0],source_coherent_local_ties_lo=l1,source_coherent_local_ties_hi=h1,independent_batch_lo=l2,independent_batch_hi=h2,strict_tie_tightening=int(l1<l or h<h1),strict_source_tightening=int(l2<l1 or h1<h2),status=status(l,h))
 for route in routes:
  for panel,scs,metals in [('nine_metal',SC,MET),('eight_metal',['no_Cd'],MET[:-1])]:
   common=dict(panel=panel,**dict(zip(K,route)))
   for th,rel in I.product(TH,REL):
    ws=[x for x in WD if x['scenario'] in scs and tuple(x[k] for k in K)==route and x['threshold']==th and x['release']==rel];v=enclosure([(x['world'],x['saving']) for x in ws],scs,lambda s,b:[x[2] for x in BD[s,*route,b,th,rel]],sum);p=sum(x['gate'] for x in ws);dc.append(dict(**common,threshold=th,release=rel,worlds=len(ws),**v,joint_pass_worlds=p,joint_certificate='universal' if p==len(ws) else 'conditional' if p else 'none'))
   for quota,m in I.product(['quarter','half'],metals):
    ws=[x for x in WR if x['scenario'] in scs and tuple(x[k] for k in K)==route and x['quota']==quota and x['metal']==m];v=enclosure([(x['world'],x['delta']) for x in ws],scs,lambda s,b:[x[2] for x in BR[s,*route,b,bats[b][1] if quota=='quarter' else math.ceil(len(bats[b][0])/2),m]],mean);rc.append(dict(**common,quota=quota,metal=m,**v))
 save('depth_certificates',dc);save('recall_certificates',rc)
 nested=[]
 for mode in ['common','individual']:
  n=tab(z,mode+'_case_summary');ks=['source','treatment','deleted','objective']+(['metal'] if mode=='individual' else [])
  for k,g in n[n.scenario.isin(SC)].groupby(ks,sort=True):
   assert set(g.scenario)==set(SC) and len(g)==4
   for m in ['frequency_delta','expanded_vs_base','expanded_vs_frequency','frequency_joint','expanded_joint']:
    x=g[m];p=int((x>1e-12).sum());nested.append(dict(mode=mode,**dict(zip(ks,k)),metric=m,lo=x.min(),hi=x.max(),lo_source=g.loc[x.idxmin(),'scenario'],hi_source=g.loc[x.idxmax(),'scenario'],passes=p,certificate='universal' if p==4 else 'conditional' if p else 'none'))
 save('nested_source_certificates',nested)
 # Independent readback of world table endpoints and exact conjunction; no re-use of enclosure algorithm.
 for res,world,cols,value in [(dc,WD,['threshold','release'],'saving'),(rc,WR,['quota','metal'],'delta')]:
  for q in res:
   scs=SC if q['panel']=='nine_metal' else ['no_Cd'];w=[x for x in world if x['scenario'] in scs and all(x[k]==q[k] for k in K+cols)];v=sorted(x[value] for x in w);assert (v[0],v[-1])==(q['exact_lo'],q['exact_hi']);Q['endpoint_recheck']+=1
   if value=='saving':assert sum(x['gate'] for x in w)==q['joint_pass_worlds'];Q['gate_recheck']+=1
 stat=dict(worlds=dict(C.Counter(s for w,s,t in worlds)),full_target=tr[-1],ambiguous_batches=sum(x['ambiguous']>0 for x in tr[:-1]),spurious_batches=sum(x['spurious']>0 for x in tr[:-1]),qa=dict(Q))
 for name,res in [('depth',dc),('recall',rc)]:
  g=[x for x in res if x['panel']=='nine_metal'];stat[name]=dict(cases=len(g),source_tighter=sum(x['strict_source_tightening'] for x in g),tie_tighter=sum(x['strict_tie_tightening'] for x in g),status=dict(C.Counter(x['status'] for x in g)))
 stat['gate_pass_cells']=dict(C.Counter(x['panel'] for x in dc if x['joint_pass_worlds']));(out/'QA.json').write_text(json.dumps(stat,sort_keys=True,indent=2)+'\n');print(json.dumps(stat,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--r90',required=True);p.add_argument('--r44',required=True);p.add_argument('--out',required=True);main(p.parse_args())
