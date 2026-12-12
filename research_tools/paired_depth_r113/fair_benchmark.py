"""Same explicit outputs; separate state construction, witness-capable construction,
and construction plus all materialized witnesses. Synthetic, no environmental data."""
from paired_depth import Family,max_join
from empirical_profile import enum_states
from itertools import combinations,product
from pathlib import Path
import csv,json,time,tracemalloc,random,math,platform,sys,gc,statistics
rng=random.Random(11339);CAP=200000

def enum_witness(f):
    out={}
    for u in combinations(f.T,f.k):
        c=f.H|frozenset(u);p=tuple(sorted(r[i] for i in c)[f.q-1] for r in (f.r0,f.r1));out.setdefault(p,c)
    return out

def direct_material(f):return {p:f.witness(p,x) for p,x in f.states().items()}

def measure(fn):
    vals=[]
    for _ in range(5):
        gc.collect();t=time.perf_counter();r=fn();vals.append(time.perf_counter()-t);del r
    gc.collect();tracemalloc.start();r=fn();_,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
    return vals,peak,r
rows=[]
for kind,n in [('tied',8),('tied',12),('tied',16),('tied',20),('tied',24),('tied',32),('tied',128),('unique',24),('unique',128)]:
    a=list(range(n));b=rng.sample(a,n);h=(n+3)//4;q=(3*h+3)//4;H=[] if kind=='tied' else a[:h-1];T=a if kind=='tied' else [a[h-1]];f=Family(a,b,H,T,h-len(H),q);C=math.comb(len(T),f.k)
    for mode,fn,ref in [('states_only',lambda:set(f.states()),lambda:enum_states(f)),('witness_capable',f.states,lambda:enum_witness(f)),('all_witnesses',lambda:direct_material(f),lambda:enum_witness(f))]:
        # Larger materialized outputs are measured only within the specified n <= 128 range.
        dt,dp,d=measure(fn);row=dict(kind=kind,n=n,mode=mode,choices=C,states=len(d),direct_trials_s='|'.join(map(str,dt)),direct_median_s=statistics.median(dt),direct_min_s=min(dt),direct_max_s=max(dt),direct_peak_bytes=dp,enum_status='SKIPPED_CAP',enum_trials_s='',enum_median_s='',enum_min_s='',enum_max_s='',enum_peak_bytes='',speedup='')
        if C<=CAP:
            et,ep,e=measure(ref);assert set(d)==set(e)
            if mode=='all_witnesses':
                for p,c in d.items():assert f.depth(c)==p and len(c)==h and f.H<=c<=f.H|f.T
                for p,c in e.items():assert f.depth(c)==p and len(c)==h
            row.update(enum_status='PASS',enum_trials_s='|'.join(map(str,et)),enum_median_s=statistics.median(et),enum_min_s=min(et),enum_max_s=max(et),enum_peak_bytes=ep,speedup=statistics.median(et)/statistics.median(dt))
        rows.append(row);print(kind,n,mode,row['enum_median_s'],row['direct_median_s'],row['speedup'],flush=True)
with open('fair_benchmark.csv','w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
Path('fair_benchmark_env.json').write_text(json.dumps(dict(status='PASS',seed=11339,cap=CAP,repeat=5,python=sys.version,platform=platform.platform(),timing='wall perf_counter, median/min/max of 5, preindexed inputs; GC before calls; separate tracemalloc call, Python allocations only',modes={'states_only':'same explicit sets, no witness materialization; direct still internally constructs compact descriptors','witness_capable':'both support one witness per state; compact descriptors versus materialized reference','all_witnesses':'both return one materialized witness per attainable state, not all admissible targets'},rows=len(rows)),indent=2)+'\n')
