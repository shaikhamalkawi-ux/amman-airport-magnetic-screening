"""Controlled re-execution of depth stages only; no model fitting, source adjudication or raw redistribution."""
import csv,io,zipfile,math,collections,json,hashlib,sys,time,platform,argparse
from pathlib import Path
from fractions import Fraction as F
import r78_original as old
from paired_depth import *

def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(z,p):return list(csv.DictReader(io.StringIO(z.read(p).decode('utf-8-sig'))))
def validate_joint(fs,P,B,p):
    targets=joint_witness(fs,p,P,B);d=[]
    for f,c in zip(fs,targets):
        assert f.H<=c<=(f.H|f.T) and len(c&f.T)==f.k
        d.append(f.depth(c))
    assert p==tuple(max(x[j] for x in d) for j in (0,1))

def families(a,b,chem,metals,q):
    h=(len(a)+3)//4;fs=[]
    for m in metals:
        v={i:F(chem[i][m]) for i in a};cut=sorted(v.values(),reverse=True)[h-1];H={i for i in a if v[i]>cut};T={i for i in a if v[i]==cut};fs.append(Family(a,b,H,T,h-len(H),q))
    return fs

def external(transfer,r78,out):
    assert digest(r78)=='2076a5bcf89b4b66f7a7a7092ec3413c67d44ab1a8971f84f7fd15c031df6839'
    z=zipfile.ZipFile(r78);assert z.testzip() is None
    for line in z.read('SHA256SUMS.txt').decode().splitlines():
        h,p=line.split(maxsplit=1);assert hashlib.sha256(z.read(p.lstrip('*'))).hexdigest()==h
    keys=('source','scenario','grouping','hold','batch','baseline','policy');arch=old.unique(read(z,'results/paired_depth_PRIVATE.csv'),keys+('target','release'));qa=collections.Counter();tot=collections.Counter();recall=collections.defaultdict(list);agg=collections.defaultdict(lambda:[0,0,0]);maxprod=0;minpoly=0
    for r in old.rows_from(transfer):
        a,b=r['base'],r['alt'];n=len(a);h,T=old.targets(a,r['chem'],r['metals']);pos0={i:j for j,i in enumerate(a,1)};pos1={i:j for j,i in enumerate(b,1)};key=tuple(str(r[x]) for x in keys);qa['order_pairs']+=1;qa[r['source']+'_order_pairs']+=1;maxprod=max(maxprod,math.prod(len(x[4]) for x in T))
        # Recall remains the original computation; verify all original batch-level recall fields independently.
        for m,lo,hi,mid in old.recall_difference(a,b,T,h,h):recall[key[:4]+key[5:]+(m,)].append(lo)
        for t in old.TH:
            q=math.ceil(t*h);fs=families(a,b,r['chem'],r['metals'],q);V,P,B=joint(fs)
            for f,p,(_,H,Ti,k,C) in zip(fs,P,T):
                ref=exhaustive(a,b,H,Ti,k,q);assert set(p)==set(ref);qa['metal_state_sets']+=1
                for pair,x in p.items():assert f.depth(f.witness(pair,x))==pair;qa['metal_witnesses']+=1
            ori=old.paired_states(pos0,pos1,T,t,h);brute=old.brute_states(a,b,T,t,h);assert set(V)==set(ori)==brute;qa['joint_state_sets']+=1;qa[r['source']+'_joint_state_sets']+=1
            for ell in old.REL:
                lo,hi,lp,hp=bounds(V,n,ell);ar=arch.pop(key+(str(t),str(ell)));assert (lo,hi,len(V),*lp,*hp)==tuple(int(ar[x]) for x in ('paired_min','paired_max','attainable_depth_pairs','min_witness_base','min_witness_alt','max_witness_base','max_witness_alt'))
                for p in (lp,hp):validate_joint(fs,P,B,p);qa['endpoint_witnesses']+=1
                qa['released_intervals']+=1;ak=key[:4]+key[5:]+(str(t),str(ell));zagg=agg[ak];zagg[0]+=lo;zagg[1]+=hi;zagg[2]+=int(ar['separate_worst_savings'])
    assert not arch
    cap=read(z,'results/joint_decision_caps.csv');sums=read(z,'results/paired_depth_summary.csv');
    for row in sums:
        ak=tuple(row[k] for k in ('source','scenario','grouping','hold','baseline','policy','target','release'));assert agg[ak]==[int(row[x]) for x in ('paired_min','paired_max','separate_worst_savings')];qa['aggregate_rows']+=1
    for row in cap:
        ak=tuple(row[k] for k in ('source','scenario','grouping','hold','baseline','policy'));lo=min(agg[ak+('3/4',str(r))][0] for r in old.REL);worst=min(sum(v,F(0))/len(v) for k,v in recall.items() if k[:-1]==ak);gate=int(int(row['extra'])>0 and lo>0 and worst>=0);assert lo==int(row['min_paired_saving']) and worst==F(row['quarter_worst_metal_paired_delta']) and gate==int(row['strict_joint_gate']);qa['decision_caps']+=1
    prim=[r for r in cap if (r['source']=='Manipal' and r['hold']=='1' or r['source']=='Belgium' and r['scenario']=='primary60') and int(r['extra'])>0]
    assert len(prim)==25 and sum(int(r['strict_joint_gate']) for r in prim)==4
    bel=[{k:r[k] for k in ('scenario','grouping','baseline','policy','target','release','paired_min','paired_max','separate_worst_savings')} for r in sums if r['source']=='Belgium' and r['target']=='3/4' and r['baseline']=='surface_rank' and r['policy']=='joint_rank']
    out.update(external=dict(counts=dict(qa),primary_comparisons=len(prim),primary_joint_passes=sum(int(r['strict_joint_gate']) for r in prim),max_joint_memberships=maxprod,archived_caps_matched=len(cap),archived_grouped_summary_matched=len(sums),primary_labels=sorted({(r['source'],r['scenario'],r['hold']) for r in cap}),belgium_rank_comparisons=bel,primary_cap_rows=[{k:r[k] for k in ('source','scenario','grouping','hold','baseline','policy','extra','min_paired_saving','strict_joint_gate')} for r in cap]))

def amman(master,r94,out):
    assert digest(master)=='e1804049d7e2819e8b1228eb55db81524caaa18cb6d4745000c20d3ce609d105';assert digest(r94)=='a722f6643b7593ff47a85eaa655cd163427ea402921677c41042660119239c7c';z=zipfile.ZipFile(r94);assert z.testzip() is None
    for line in z.read('SHA256SUMS.txt').decode().splitlines():
        h,p=line.split(maxsplit=1);assert hashlib.sha256(z.read(p.lstrip('*'))).hexdigest()==h
    M=('Fe','Zn','Cu','Cr','Co','Ni','Mn','Pb');chem={r['Sample']:{m:r[m+'_mgkg'] for m in M} for r in csv.DictReader(open(master,encoding='utf-8-sig'))};keys=('source','treatment','batch','objective','policy');orders=old.unique(read(z,'analysis/results/orders_PRIVATE.csv'),keys);depth=old.unique(read(z,'analysis/results/depths_PRIVATE.csv'),keys+('recovery','release'));pairkeys=('source','treatment','objective','base','added','recovery','release','batch');arch=old.unique(read(z,'analysis/results/paired_batch_PRIVATE.csv'),pairkeys);agg=collections.Counter();rec=collections.defaultdict(list);qa=collections.Counter()
    for s,tr,b,o in sorted({k[:4] for k in orders}):
        for p0,p1 in [('M00','M10'),('M00','Mplus'),('M10','Mplus')]:
            row0=orders[s,tr,b,o,p0];row1=orders[s,tr,b,o,p1];a=row0['order'].split('|');c=row1['order'].split('|');assert '24' not in a and set(a)==set(c);n=len(a);h=int(row0['h']);assert h==(n+3)//4;qa['order_pairs']+=1
            for t in old.TH:
                fs=families(a,c,chem,M,math.ceil(t*h));assert all(f.k==len(f.T) for f in fs);V,P,B=joint(fs);assert len(V)==1;pair=next(iter(V));validate_joint(fs,P,B,pair);qa['joint_state_sets']+=1
                for f,p,m in zip(fs,P,M):
                    assert set(p)==set(exhaustive(a,c,f.H,f.T,f.k,f.q));qa['metal_state_sets']+=1
                    if t==old.TH[0]:
                        C=f.H|f.T;rr=[F(len(set(z[:h])&C),h) for z in (a,c)];assert rr==[F(row0[m+'_recall']),F(row1[m+'_recall'])];rec[s,tr,o,p0,p1,m].append(rr[1]-rr[0]);qa['quarter_recall_pairs']+=1
                for ell in old.REL:
                    lo,hi,lp,hp=bounds(V,n,ell);assert lo==hi;ar=arch.pop((s,tr,o,p0,p1,str(t),str(ell),b));assert lo==int(ar['saving']);qa['paired_release_rows']+=1
                    for j,pol in enumerate((p0,p1)):
                        d=depth[s,tr,b,o,pol,str(t),str(ell)];assert pair[j]==int(d['depth']) and released(pair[j],n,ell)==int(d['released']);qa['archived_depth_fields']+=1
                    agg[s,tr,o,p0,p1,str(t),str(ell)]+=lo
    assert not arch
    rows=read(z,'analysis/results/summary.csv');positive=0;passes=0
    for r in rows:
        k=tuple(r[x] for x in ('source','treatment','objective','base','added','recovery','release'));v=agg[k];assert v==int(r['saving']);deltas={m:sum(rec[k[:5]+(m,)],F(0))/len(rec[k[:5]+(m,)]) for m in M};assert all(deltas[m]==F(r[m+'_delta']) for m in M);gate=int(v>0 and min(deltas.values())>=0);assert gate==int(r['gate']);qa['aggregate_rows']+=1;positive+=v>0;passes+=gate
    out.update(amman=dict(counts=dict(qa),positive_savings=positive,joint_passes=passes,unique_targets=True))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--transfer',type=Path,required=True);p.add_argument('--r78',type=Path,required=True);p.add_argument('--master',type=Path,required=True);p.add_argument('--r94',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();t=time.perf_counter();res={'scope':'controlled frozen-order replay; no raw-to-fit replay, no redistribution of original inputs','input_sha256':{x:digest(getattr(a,x)) for x in ('transfer','r78','master','r94')}};external(a.transfer,a.r78,res);amman(a.master,a.r94,res);res.update(status='PASS',seconds=time.perf_counter()-t,python=sys.version,platform=platform.platform());a.out.write_text(json.dumps(res,indent=2)+'\n');print(json.dumps({k:v.get('counts',v) if isinstance(v,dict) else v for k,v in res.items()},indent=2))
