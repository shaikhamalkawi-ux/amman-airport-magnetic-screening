#!/usr/bin/env python3
"""Exact paired tie audit on frozen orders. Pure Python standard library."""
import csv,json,hashlib,io,zipfile,math,itertools as it,collections as co,sys,random
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1]
# The exact preceding transfer is the self-contained input (no network).
TRANSFER_SHA='797be30e2aef5f2e7a05e2d90e84ea95eab2e2cb9c64c838989f4b4d3d529724'
TH=(F(1,2),F(3,4),F(9,10)); REL=(1,2,4,8)
QA=co.Counter()

def readcsv(z,p):return list(csv.DictReader(io.StringIO(z.read(p).decode('utf-8-sig'))))
def unique(rows,keys):
    d={tuple(x[k] for k in keys):x for x in rows};assert len(d)==len(rows);return d

def sha(b):return hashlib.sha256(b).hexdigest()
def write(out,name,rows):
    assert rows
    with (out/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)

def targets(ids,chem,metals):
    h=(len(ids)+3)//4; result=[]
    for m in metals:
        v={i:F(chem[i][m]) for i in ids}; cut=sorted(v.values(),reverse=True)[h-1]; H=tuple(sorted(i for i in ids if v[i]>cut));T=tuple(sorted(i for i in ids if v[i]==cut));k=h-len(H);assert 1<=k<=len(T)
        # Enumerate actual chemical target memberships (no probability/measurement error assumption).
        C=tuple(frozenset((*H,*s)) for s in it.combinations(T,k));assert all(len(c)==h for c in C);result.append((m,H,T,k,C))
    return h,result

def boundary(d,n,r):return min(n,((d+r-1)//r)*r)
def paired_states(pos0,pos1,T,t,h):
    req=math.ceil(t*h); states={(0,0):()}
    for _,_,_,_,choices in T:
        opt={}
        for i,c in enumerate(choices):
            a=sorted(pos0[j] for j in c)[req-1];b=sorted(pos1[j] for j in c)[req-1];opt.setdefault((a,b),i)
        new={}
        for (a,b),w in states.items():
            for (x,y),i in opt.items():new.setdefault((max(a,x),max(b,y)),w+(i,))
        states=new
    return states

def brute_states(o0,o1,T,t,h):
    # Independent reference: exhaustive Cartesian membership assignments, scan prefixes.
    res=set(); n=len(o0)
    for cc in it.product(*(x[4] for x in T)):
        d=[]
        for o in (o0,o1):
            hits=[0]*len(cc)
            for i,s in enumerate(o,1):
                for j,c in enumerate(cc):hits[j]+=s in c
                if all(F(v,h)>=t for v in hits):d.append(i);break
        assert len(d)==2;res.add(tuple(d))
    return res

def fractional_depth(o,T,h,t,mode):
    # Independent expected fractional or worst-hit prefix threshold as originally defined.
    seen=set()
    for i,s in enumerate(o,1):
        seen.add(s);r=[]
        for _,H,U,k,_ in T:
            a=sum(x in seen for x in H);b=sum(x in seen for x in U)
            r.append((F(a)+F(k*b,len(U)))/h if mode=='fractional' else F(a+max(0,k-(len(U)-b)),h))
        if min(r)>=t:return i
    raise AssertionError('no complete depth')

def recall_difference(o0,o1,T,h,k):
    s0=set(o0[:k]);s1=set(o1[:k]);ans=[]
    for m,H,U,l,choices in T:
        d=[int(x in s1)-int(x in s0) for x in U];c=sum(int(x in s1)-int(x in s0) for x in H)
        a=F(c+sum(sorted(d)[:l]),h);b=F(c+sum(sorted(d,reverse=True)[:l]),h);mid=(F(c)+F(l*sum(d),len(U)))/h
        oracle=[F(len(x&s1)-len(x&s0),h) for x in choices];assert (a,b,mid)==(min(oracle),max(oracle),sum(oracle,F(0))/len(oracle));QA['paired_recall_oracle_checks']+=1
        ans.append((m,a,b,mid))
    return ans

def rows_from(transfer):
    # Source hashes and CRC are verified at the immutable transfer level; nested archives verified too.
    raw=transfer.read_bytes();assert sha(raw)==TRANSFER_SHA,'Wrong R77 transfer';z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
    def nested(prefix):
        names=[n for n in z.namelist() if n.startswith(prefix) and n.endswith('.zip')];assert len(names)==1,names
        zz=zipfile.ZipFile(io.BytesIO(z.read(names[0])));assert zz.testzip() is None;QA['nested_archives']+=1
        manifests=[n for n in zz.namelist() if n.endswith('SHA256SUMS.txt')];assert len(manifests)==1,manifests
        p=manifests[0].rsplit('/',1)[0]+'/' if '/' in manifests[0] else ''
        for line in zz.read(manifests[0]).decode().splitlines():
            if not line.strip():continue
            h,fn=line.split(maxsplit=1);fn=fn.strip().lstrip('*');assert sha(zz.read(p+fn))==h,(prefix,fn);QA['input_manifest_entries']+=1
        return zz,p
    # R74 Banjarmasin HOLD; India is included via R75 below.
    a,p=nested('Gharram_R74_');chem={r['id']:r for r in readcsv(a,p+'inputs/chemistry_table2.csv')};oo=unique(readcsv(a,p+'results/primary_orders_PRIVATE.csv'),('batch','action'));dd=unique(readcsv(a,p+'results/primary_depth_PRIVATE.csv'),('batch','action','threshold','release_size'))
    for batch in sorted({k[0] for k in oo}):
        for action in ('LF_plus_FD','LF_minus_FD'):
            b=oo[batch,'LF'];c=oo[batch,action];n=len(c['trace'].split('|')); ref=lambda pol,t,r:dd[batch,pol,str(t),str(r)]
            yield dict(source='Banjarmasin_HOLD',scenario='R74_primary',grouping='source_group',hold='1',batch=batch,baseline='LF',policy=action,extra=n,metals=('Cr','Mn','Fe','Ni'),chem=chem,base=b['trace'].split('|'),alt=c['trace'].split('|'),ref=ref)
    a,p=nested('Gharram_R75_');chem={r['id']:r for r in readcsv(a,p+'results/manipal_joined_PRIVATE.csv')};oo=unique(readcsv(a,p+'results/orders_PRIVATE.csv'),('grouping','hold','batch','policy'));dd=unique(readcsv(a,p+'results/depth_PRIVATE.csv'),('grouping','hold','batch','policy','target','release_size'))
    for g,h,batch in sorted({k[:3] for k in oo}):
        for baseline,policy in [('direct_LF','direct_LF_plus_FD'),('direct_LF','direct_LF_minus_FD'),('L','F'),('L','A'),('L','S'),('L','select_LF_FD'),('L','select_expanded')]:
            b=oo[g,h,batch,baseline];c=oo[g,h,batch,policy];ref=lambda pol,t,r:dd[g,h,batch,pol,str(t),str(r)]
            yield dict(source='Manipal',scenario='R75',grouping=g,hold=h,batch=batch,baseline=baseline,policy=policy,extra=int(c['extra_slots']),metals=('Cr','Mn','Fe','Zn'),chem=chem,base=b['ordered_ids'].split('|'),alt=c['ordered_ids'].split('|'),ref=ref)
    a,p=nested('Gharram_R77_');chem={r['id']:r for r in readcsv(a,p+'results/source_rows_PRIVATE.csv')};oo=unique(readcsv(a,p+'results/orders_PRIVATE.csv'),('scenario','grouping','batch','policy'));dd=unique(readcsv(a,p+'results/depth.csv'),('scenario','grouping','batch','policy','target','release'))
    for s,g,batch in sorted({k[:3] for k in oo}):
        for baseline,policy in [('surface_rank','joint_rank'),('surface_OLS','joint_OLS'),('surface_OLS','selected_OLS')]:
            b=oo[s,g,batch,baseline];c=oo[s,g,batch,policy];ref=lambda pol,t,r:dd[s,g,batch,pol,str(t),str(r)]
            yield dict(source='Belgium',scenario=s,grouping=g,hold='1',batch=batch,baseline=baseline,policy=policy,extra=int(c['profile_opportunities']),metals=('Mn','Fe','Cu','Zn','Pb'),chem=chem,base=b['ordered_ids'].split('|'),alt=c['ordered_ids'].split('|'),ref=ref)

def analyze(transfer,out):
    out.mkdir(parents=True,exist_ok=True);depth=[];rec=[];ties=[];max_prod=0
    for q in rows_from(transfer):
        a,b=q['base'],q['alt'];n=len(a);assert len(set(a))==n and len(b)==n and set(a)==set(b);h,T=targets(a,q['chem'],q['metals']);p0={x:i+1 for i,x in enumerate(a)};p1={x:i+1 for i,x in enumerate(b)}
        info={k:q[k] for k in ('source','scenario','grouping','hold','batch','baseline','policy','extra')};info.update(n=n,h=h);QA['matched_pairs']+=1
        prod=math.prod(len(x[4]) for x in T);max_prod=max(max_prod,prod);assert prod<=100000,(info,prod)
        ties.append(dict(**info,ambiguous_metals=sum(len(x[4])>1 for x in T),joint_assignments=prod))
        for budget,k in [('quarter',h),('half',(n+1)//2)]:
            for m,lo,hi,mid in recall_difference(a,b,T,h,k):rec.append(dict(**info,budget=budget,k=k,metal=m,paired_min=lo,paired_max=hi,fractional_delta=mid))
        for t in TH:
            states=paired_states(p0,p1,T,t,h);oracle=brute_states(a,b,T,t,h);assert set(states)==oracle;QA['paired_depth_state_oracle_checks']+=1;QA['enumerated_joint_assignments']+=prod
            f0,f1=[fractional_depth(o,T,h,t,'fractional') for o in (a,b)];w0,w1=[fractional_depth(o,T,h,t,'worst') for o in (a,b)];assert w0==max(x[0] for x in states) and w1==max(x[1] for x in states)
            for rel in REL:
                points={x:boundary(x[0],n,rel)-boundary(x[1],n,rel) for x in states};lo=min(points.values());hi=max(points.values());lo_pair=min(x for x in points if points[x]==lo);hi_pair=min(x for x in points if points[x]==hi)
                # Both extrema are attained by one explicit shared assignment.
                for x,v in [(lo_pair,lo),(hi_pair,hi)]:
                    cs=[T[j][4][i] for j,i in enumerate(states[x])];dd=tuple(max(sorted(p[s] for s in c)[math.ceil(t*h)-1] for c in cs) for p in (p0,p1));assert dd==x and boundary(dd[0],n,rel)-boundary(dd[1],n,rel)==v;QA['witness_checks']+=1
                f=[boundary(x,n,rel) for x in (f0,f1)];w=[boundary(x,n,rel) for x in (w0,w1)]
                for pol,j in [(q['baseline'],0),(q['policy'],1)]:
                    r=q['ref'](pol,t,rel);assert (f[j],w[j])==(int(r['completed']),int(r['worst_tie_completed'])),(info,t,rel,pol,f,w,r);QA['archived_depth_pairs_verified']+=1
                depth.append(dict(**info,target=str(t),release=rel,joint_assignments=prod,attainable_depth_pairs=len(states),fractional_base=f[0],fractional_alt=f[1],fractional_savings=f[0]-f[1],separate_worst_savings=w[0]-w[1],paired_min=lo,paired_max=hi,min_witness_base=lo_pair[0],min_witness_alt=lo_pair[1],max_witness_base=hi_pair[0],max_witness_alt=hi_pair[1]))
    keys=('source','scenario','grouping','hold','baseline','policy')
    def group(rs,k):
        d=co.defaultdict(list)
        for r in rs:d[tuple(r[x] for x in k)].append(r)
        return sorted(d.items())
    summ=[];rsumm=[];caps=[]
    for k,v in group(depth,keys+('target','release')):
        lo=sum(x['paired_min'] for x in v);hi=sum(x['paired_max'] for x in v);f=sum(x['fractional_savings'] for x in v);sw=sum(x['separate_worst_savings'] for x in v)
        # Difference of marginal maxima lies in paired min/max interval, fractional difference need not.
        assert lo<=sw<=hi
        summ.append(dict(**dict(zip(keys+('target','release'),k)),batches=len(v),slots=sum(x['n'] for x in v),extra=sum(x['extra'] for x in v),fractional_savings=f,separate_worst_savings=sw,paired_min=lo,paired_max=hi,interpretation='OUTER_ENVELOPE_OVERLAPPING' if k[3]=='2' else 'SHARP_DISJOINT_BATCH_FAMILY',sign='STRICT_GAIN' if lo>0 else 'STRICT_LOSS' if hi<0 else 'NONNEGATIVE' if lo==0 and hi>0 else 'NONPOSITIVE' if hi==0 and lo<0 else 'TIE' if lo==hi==0 else 'AMBIGUOUS'))
    for k,v in group(rec,keys+('budget','metal')):
        rsumm.append(dict(**dict(zip(keys+('budget','metal'),k)),batches=len(v),fractional_mean=sum((x['fractional_delta'] for x in v),F(0))/len(v),paired_lower_mean=sum((x['paired_min'] for x in v),F(0))/len(v),paired_upper_mean=sum((x['paired_max'] for x in v),F(0))/len(v)))
    rr={k:v for k,v in group([r for r in rsumm if r['budget']=='quarter'],keys)}
    for k,v in group([x for x in summ if x['target']=='3/4'],keys):
        assert len(v)==4 and len({x['extra'] for x in v})==1; e=v[0]['extra'];lo=min(x['paired_min'] for x in v);hi=min(x['paired_max'] for x in v);f=min(x['fractional_savings'] for x in v);sw=min(x['separate_worst_savings'] for x in v);w=min(x['paired_lower_mean'] for x in rr[k]);macro=sum((x['fractional_mean'] for x in rr[k]),F(0))/len(rr[k]);
        cap=lambda x:'NO_ADDITIONAL_OPPORTUNITIES' if e==0 else str(F(x,e)) if x>0 else 'NONE'
        caps.append(dict(**dict(zip(keys,k)),extra=e,min_fractional_saving=f,min_separate_worst_saving=sw,min_paired_saving=lo,min_per_release_paired_upper=hi,cap_fractional=cap(f),cap_separate_worst=cap(sw),cap_paired=cap(lo),quarter_macro_delta=macro,quarter_worst_metal_paired_delta=w,strict_joint_gate=int(e>0 and lo>0 and w>=0)))
    for name,rs in [('paired_depth_PRIVATE.csv',depth),('paired_recall_PRIVATE.csv',rec),('tie_inventory_PRIVATE.csv',ties),('paired_depth_summary.csv',summ),('paired_recall_summary.csv',rsumm),('joint_decision_caps.csv',caps)]:write(out,name,rs)
    return dict(QA,depth_rows=len(depth),recall_rows=len(rec),summary_rows=len(summ),cap_rows=len(caps),max_joint_membership_assignments=max_prod)

def synthetic():
    rng=random.Random(7801)
    for _ in range(120):
        n=rng.randrange(4,11); ids=[str(i) for i in range(n)];ms=('a','b','c');chem={i:{m:str(rng.randrange(3)) for m in ms} for i in ids};a=ids[:];b=ids[:];rng.shuffle(a);rng.shuffle(b);h,T=targets(ids,chem,ms)
        for t in TH:
            p0={x:i+1 for i,x in enumerate(a)};p1={x:i+1 for i,x in enumerate(b)};st=paired_states(p0,p1,T,t,h);assert set(st)==brute_states(a,b,T,t,h);QA['synthetic_state_checks']+=1
            rev=paired_states(p1,p0,T,t,h);assert set(rev)=={(y,x) for x,y in st};QA['synthetic_antisymmetry_checks']+=1
        recall_difference(a,b,T,h,h)
    return 120

if __name__=='__main__':
    transfer=Path(sys.argv[1]);out=Path(sys.argv[2]) if len(sys.argv)>2 else ROOT/'results';n=synthetic();q=analyze(transfer,out);q.update(status='PASS',synthetic_cases=n,transfer_sha256=TRANSFER_SHA,scope='exact fixed-order shared cutoff membership audit; not raw measurement uncertainty; overlapping batches are outer envelopes; no retraining');(out/'QA.json').write_text(json.dumps(q,sort_keys=True,indent=2)+'\n');print(json.dumps(q,indent=2))
