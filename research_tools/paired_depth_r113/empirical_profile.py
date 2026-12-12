"""Aggregate frozen-order tie burden and same-output state-set timings. Controlled inputs only.
No specimen IDs or chemical values emitted. Grouped policy/threshold appearances are dependent.
"""
import argparse,csv,json,time,math,statistics,collections,platform,sys,zipfile
from pathlib import Path
from itertools import combinations
from fractions import Fraction as F
from replay import families,digest,read
from paired_depth import Family,max_join
import r78_original as old

def enum_states(f):
    R=set()
    for u in combinations(f.T,f.k):
        c=f.H|frozenset(u)
        R.add(tuple(sorted(r[i] for i in c)[f.q-1] for r in (f.r0,f.r1)))
    return R

def enum_joint(fs):
    V={(0,0)};P=[]
    for f in fs:
        p=enum_states(f);P.append(p);V={(max(x,a),max(y,b)) for x,y in V for a,b in p}
    return P,V

def direct_joint(fs):
    V={(0,0)};P=[]
    for f in fs:
        p=set(f.states());P.append(p);V=set(max_join(V,p,f.n))
    return P,V

def run(a):
    groups=collections.defaultdict(list);batchmap=collections.defaultdict(dict)
    def add(group,batch,oa,ob,chem,metals):
        h=(len(oa)+3)//4;fs=[families(oa,ob,chem,metals,math.ceil(t*h)) for t in old.TH]
        groups[group].append(fs);batchmap[group][batch]=len(oa)
    for r in old.rows_from(a.transfer):add((r['source'],r['scenario'],r['grouping'],r['hold']),r['batch'],r['base'],r['alt'],r['chem'],r['metals'])
    assert digest(a.master)=='e1804049d7e2819e8b1228eb55db81524caaa18cb6d4745000c20d3ce609d105';assert digest(a.r94)=='a722f6643b7593ff47a85eaa655cd163427ea402921677c41042660119239c7c'
    M=('Fe','Zn','Cu','Cr','Co','Ni','Mn','Pb');chem={r['Sample']:{m:r[m+'_mgkg'] for m in M} for r in csv.DictReader(open(a.master,encoding='utf-8-sig'))};z=zipfile.ZipFile(a.r94);orders=old.unique(read(z,'analysis/results/orders_PRIVATE.csv'),('source','treatment','batch','objective','policy'))
    for s,tr,b,o in sorted({k[:4] for k in orders}):
        for p0,p1 in [('M00','M10'),('M00','Mplus'),('M10','Mplus')]:add(('Amman','R94','two-block','2'),b,orders[s,tr,b,o,p0]['order'].split('|'),orders[s,tr,b,o,p1]['order'].split('|'),chem,M)
    rows=[]
    for group,records in sorted(groups.items()):
        ms=collections.Counter();cs=collections.Counter();ps=collections.Counter();vs=collections.Counter();js=collections.Counter();familycount=0;ambig=0
        for rec in records:
            for f in rec[0]:
                c=math.comb(len(f.T),f.k);ms[len(f.T)]+=1;cs[c]+=1;familycount+=1;ambig+=c>1
            js[math.prod(math.comb(len(f.T),f.k) for f in rec[0])]+=1
            for fs in rec:
                P,V=direct_joint(fs);assert (P,V)==enum_joint(fs)
                for p in P:ps[len(p)]+=1
                vs[len(V)]+=1
        times={'enum':[],'direct':[]}
        for rep in range(3):
            for name,fn in ([('enum',enum_joint),('direct',direct_joint)] if rep%2==0 else [('direct',direct_joint),('enum',enum_joint)]):
                t=time.perf_counter()
                for rec in records:
                    for fs in rec:fn(fs)
                times[name].append(time.perf_counter()-t)
        row=dict(zip(('source','scenario','grouping','hold'),group));row.update(batches=len(batchmap[group]),order_pairs=len(records),target_family_appearances=familycount,unique=familycount-ambig,ambiguous=ambig,tie_size_hist=dict(sorted(ms.items())),membership_count_hist=dict(sorted(cs.items())),joint_membership_hist=dict(sorted(js.items())),P_hist=dict(sorted(ps.items())),V_hist=dict(sorted(vs.items())),enum_s=times['enum'],direct_s=times['direct'],enum_median_s=statistics.median(times['enum']),direct_median_s=statistics.median(times['direct']));rows.append(row)
    out=dict(status='PASS',scope='frozen order-pair appearances, each target family counted once per order pair; P and V counts span three recall thresholds; repeated records not independent. Times for same explicit P/V sets with preindexed Family inputs, no witness output, 3 alternating trials per analysis group.',python=sys.version,platform=platform.platform(),groups=rows)
    sizes=batchmap['Amman','R94','two-block','2'];budgets=[F((n+3)//4,n) for n in sizes.values()];out['amman_budget']={'batches':len(sizes),'size_hist':dict(collections.Counter(sizes.values())),'min':str(min(budgets)),'max':str(max(budgets)),'equal_batch_mean':str(sum(budgets,F(0))/len(budgets)),'min_pct':float(min(budgets)*100),'max_pct':float(max(budgets)*100),'mean_pct':float(sum(budgets,F(0))/len(budgets)*100)}
    a.out.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out['amman_budget'],indent=2))
    for source in sorted({r['source'] for r in rows}):
        R=[r for r in rows if r['source']==source];print(source,{k:sum(r[k] for r in R) for k in ('order_pairs','target_family_appearances','unique','ambiguous')},'max_T',max(int(k) for r in R for k in r['tie_size_hist']),'max_C',max(int(k) for r in R for k in r['membership_count_hist']),'max_P',max(int(k) for r in R for k in r['P_hist']),'max_V',max(int(k) for r in R for k in r['V_hist']),'sum medians',sum(r['enum_median_s'] for r in R),sum(r['direct_median_s'] for r in R))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--transfer',type=Path,required=True);p.add_argument('--master',type=Path,required=True);p.add_argument('--r94',type=Path,required=True);p.add_argument('--out',type=Path,required=True);run(p.parse_args())
