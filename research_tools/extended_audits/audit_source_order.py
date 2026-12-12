#!/usr/bin/env python3
"""Post hoc source-order cross-check; no refitting or concentration adjudication.
Requires Python 3, PyMuPDF and Poppler pdftotext. Inputs are the existing locked
source reconstruction and archived version-of-record PDF. No source rows edited.
"""
import argparse, csv, hashlib, itertools, json, math, re, subprocess
from collections import Counter
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
import fitz
METALS = 'Fe Zn Cu Cr Co Ni Mn Pb Cd'.split()
SOURCE_SHA = 'e1804049d7e2819e8b1228eb55db81524caaa18cb6d4745000c20d3ce609d105'
PDF_SHA = 'bc9dec6f646f4a30a345a6fccf1e27fbf09d57d933b8c9636b4d4edd34903e94'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write_csv(p, rows):
    assert rows
    with p.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def read_pdf_poppler(p):
    t=subprocess.check_output(['pdftotext','-layout',str(p),'-'],stderr=subprocess.PIPE).decode('utf-8')
    t=t.split('TABLE 1. Statistical summary')[1].split('TABLE 2. Results')[0]
    rows={}
    for line in t.splitlines():
        v=line.split()
        if len(v)==10 and all(re.fullmatch(r'\d+',x) for x in v):
            i=int(v[0]); assert i not in rows; rows[i]=tuple(map(int,v[1:]))
    assert set(rows)==set(range(1,45)); return rows
def read_pdf_mupdf(p):
    # Independent text-block extraction, using the Table 1 column headings,
    # not the Poppler extraction's line layout. PDF printed pages 216--217.
    rows={}
    with fitz.open(p) as doc:
        for page,lo,hi in [(3,1,19),(4,20,44)]:
            blocks=[b[4] for b in doc[page].get_text('blocks') if b[4].startswith('No\nFe\nZn\nCu\nCr\nCo\nNi\nMn\nPb\nCd\n')]
            assert len(blocks)==1
            toks=blocks[0].split()[10:10+(hi-lo+1)*10]
            assert len(toks)==(hi-lo+1)*10
            for offset,i in enumerate(range(lo,hi+1)):
                v=list(map(int,toks[offset*10:(offset+1)*10]));assert v[0]==i and i not in rows;rows[i]=tuple(v[1:])
    assert set(rows)==set(range(1,45));return rows
def run(source,pdf,out):
    assert sha(source)==SOURCE_SHA and sha(pdf)==PDF_SHA
    out.mkdir(parents=True,exist_ok=True)
    pop=read_pdf_poppler(pdf);mu=read_pdf_mupdf(pdf);assert pop==mu
    src={int(r['Sample']):r for r in csv.DictReader(source.open(encoding='utf-8-sig'))}
    assert set(src)==set(pop)==set(range(1,45))
    ids=sorted(set(src)-{24});assert len(ids)==43
    # Match the established magnetic admission rather than assume ID 24.
    def valid(r):
        try:return all(math.isfinite(float(r[k])) for k in ('Fine_LF_reconstructed','Coarse_LF_reconstructed','Fine_FD_pct','Coarse_FD_pct'))
        except (TypeError,ValueError):return False
    assert ids==sorted(i for i,r in src.items() if valid(r))
    groups={i:int(src[i]['StationNumber']) for i in ids};G=sorted(set(groups.values()));assert len(G)==10
    batches=[(f'{g1}|{g2}',[i for i in ids if groups[i] in (g1,g2)]) for g1,g2 in itertools.combinations(G,2)]
    assert len(batches)==45 and all(b for _,b in batches)
    nset=sorted({len(b) for _,b in batches});lo,hi=Fraction(1,5),Fraction(1,2)
    breaks=sorted({lo,hi}|{Fraction(k,n) for n in nset for k in range(1,n+1) if lo<=Fraction(k,n)<=hi})
    probes=breaks+[(a+b)/2 for a,b in zip(breaks,breaks[1:])]
    vectors=sorted({tuple(math.ceil(q*len(b)) for _,b in batches) for q in probes});assert len(vectors)==28
    # Recompute distinct vectors independently using each break and right limit.
    oracle_vectors={tuple(math.ceil(q*len(b)) for _,b in batches) for q in breaks}|{tuple(math.floor(q*len(b))+1 for _,b in batches) for q in breaks if q<hi}
    assert set(vectors)==oracle_vectors
    summaries=[];inversions=[];cells=[];oracle_checks=0
    for j,m in enumerate(METALS):
        x={i:Decimal(src[i][m+'_mgkg']) for i in src}; y={i:pop[i][j] for i in pop};assert len(set(x.values()))==44 and all(v>0 for v in x.values())
        def compare(cohort):
            rank=sorted(cohort,key=lambda i:x[i],reverse=True)
            strict=[(a,b) for a,b in itertools.combinations(rank,2) if y[a]<y[b]]
            tie=sum(y[a]==y[b] for a,b in itertools.combinations(rank,2))
            # Independent pair-count oracle, no dependence on sorted order.
            q=[(a,b) for a,b in itertools.combinations(sorted(cohort),2) if (x[a]-x[b])*(y[a]-y[b])<0]
            assert {frozenset(p) for p in strict}=={frozenset(p) for p in q}
            return strict,tie
        fullrev,fulltie=compare(sorted(src));rev,tie=compare(ids)
        for a,b in fullrev:inversions.append(dict(metal=m,workbook_higher_id=a,workbook_lower_id=b,both_admitted=int(a in ids and b in ids)))
        def cell(scope,batch,b,k):
            nonlocal oracle_checks
            target=frozenset(sorted(b,key=lambda i:x[i],reverse=True)[:k]); cutoff=sorted((y[i] for i in b),reverse=True)[k-1];A=frozenset(i for i in b if y[i]>cutoff);T=sorted(i for i in b if y[i]==cutoff);need=k-len(A)
            count=math.comb(len(T),need);compatible=A<=target<=A.union(T)
            # Enumerate the actual finite tie family. The rank criterion is
            # equivalent to membership; do not assign probabilities.
            family={A.union(U) for U in itertools.combinations(T,need)}
            assert len(family)==count and (target in family)==compatible
            oracle_checks+=1
            status='compatible_unique' if compatible and count==1 else 'compatible_ambiguous' if compatible else 'incompatible'
            cells.append(dict(metal=m,scope=scope,batch=batch,n=len(b),k=k,published_target_family_size=count,status=status))
            return compatible,count
        def counts(cc):return (sum(a for a,n in cc),sum(a and n==1 for a,n in cc),sum(a and n>1 for a,n in cc),sum(not a for a,n in cc))
        full=[cell('full_43_all_k','all_admitted',ids,k) for k in range(1,len(ids)+1)]
        allk=[cell('outer_all_k',bname,b,k) for bname,b in batches for k in range(1,len(b)+1)]
        quarter=[cell('outer_quarter',bname,b,math.ceil(Fraction(len(b),4))) for bname,b in batches]
        budget=[cell('outer_budget_20_50',f'{bname};v{vi:02d}',b,k) for vi,vec in enumerate(vectors,1) for (bname,b),k in zip(batches,vec)]
        q,allc,fullc,bc=map(counts,(quarter,allk,full,budget))
        if not rev:assert q[3]==allc[3]==fullc[3]==bc[3]==0
        summaries.append(dict(metal=m,full_44_pairs=math.comb(44,2),full_44_reversals=len(fullrev),full_44_published_tied_pairs=fulltie,admitted_43_pairs=math.comb(43,2),admitted_43_reversals=len(rev),admitted_43_published_tied_pairs=tie,full_43_all_k_compatible=fullc[0],full_43_all_k_compatible_ambiguous=fullc[2],quarter_cells=len(quarter),quarter_compatible=q[0],quarter_compatible_unique=q[1],quarter_compatible_ambiguous=q[2],quarter_incompatible=q[3],all_outer_k_cells=len(allk),all_outer_k_compatible=allc[0],all_outer_k_compatible_ambiguous=allc[2],budget_cells=len(budget),budget_compatible=bc[0],budget_compatible_unique=bc[1],budget_compatible_ambiguous=bc[2],budget_incompatible=bc[3]))
    write_csv(out/'per_metal_summary.csv',summaries)
    write_csv(out/'cutoff_membership_checks.csv',cells)
    write_csv(out/'strict_reversal_pairs_PRIVATE.csv',inversions)
    write_csv(out/'budget_vectors.csv',[dict(vector_id=f'v{vi:02d}',**{bname:k for (bname,_),k in zip(batches,vec)}) for vi,vec in enumerate(vectors,1)])
    agg={k:sum(r[k] for r in summaries[:-1]) for k in summaries[0] if k!='metal'}
    assert agg['admitted_43_reversals']==0 and agg['quarter_compatible']==360 and agg['budget_compatible']==10080
    assert summaries[-1]['admitted_43_reversals']==156 and summaries[-1]['quarter_incompatible']==24
    qa=dict(source_sha256=sha(source),article_sha256=sha(pdf),pdf_readers_agree_rows=44,pdf_readers_agree_numeric_cells=396,exact_workbook_columns_distinct=True,source_cohort=44,admitted_cohort=43,excluded_id=24,block_sizes=dict(sorted(Counter(groups.values()).items())),outer_batches=45,budget_vectors=28,independent_tie_family_checks=oracle_checks,retained_eight=agg,cadmium=summaries[-1],scope='same-campaign post hoc source-order compatibility; not measurement validity, alternate-source refit, or new field evidence')
    (out/'QA.json').write_text(json.dumps(qa,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print(json.dumps(qa,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True);p.add_argument('--article',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();run(a.source,a.article,a.out)
