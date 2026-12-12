#!/usr/bin/env python3
"""Independent finite checks of v2.1's common-weight threshold and source-order diagnostic.
All generated examples are synthetic; no empirical study refit or new validation.
Uses the original full tie-refinement oracle rather than the browser's cutoff graph.
"""
import copy, itertools as it, json, random, re, subprocess, tempfile, hashlib, base64, zipfile
from fractions import Fraction as F
from pathlib import Path
from test_certificate import oracle
ROOT=Path(__file__).resolve().parents[1]
APP=ROOT/'docs/target-certification'

def call_engine(html,cases):
    js=re.search(r'<script id="engine">\s*(.*?)</script>',html,re.S).group(1)
    with tempfile.TemporaryDirectory() as t:
        p=Path(t)/'engine.js';p.write_text(js)
        r=Path(t)/'runner.js';r.write_text('const {certify}=require("./engine.js");let cases=JSON.parse(require("fs").readFileSync(0,"utf8"));console.log(JSON.stringify(cases.map(([x,o])=>{try{return certify(x,o)}catch(e){return {error:e.message}}})));')
        return json.loads(subprocess.check_output(['node',str(r)],input=json.dumps(cases),text=True))

def reference(x,o):
    q=oracle(x,o);metals=sorted(x['sources'][0]['chemistry']);bounds=[];corners=0
    for j,m in enumerate(metals):
        all_d=[]
        for _, sig in q['worldSignatures']:
            ds=[]
            for b,t in zip(x['batches'],sig):
                n=len(b['baseline']);h=(n*o['target']+99)//100;k=(n*o['budget']+99)//100;T=set(t[j]);ds.append(F(len(T.intersection(b['added'][:k]))-len(T.intersection(b['baseline'][:k])),h))
            all_d.append(ds)
        ratios=[];zero=False
        for ds in all_d:
            P=sum(d for d in ds if d>0);Q=-sum(d for d in ds if d<0)
            if Q:ratios.append(F(P,Q))
            elif P==0:zero=True
        cap=min(ratios) if ratios else None
        bounds.append((m,cap,zero))
        # Explicit box-corner enumeration, independent of the P-rho Q formula.
        for rho in (F(1),F(3,2),F(5,3),F(2),F(3)):
            low=min(sum(w*d for w,d in zip(ww,ds)) for ds in all_d for ww in it.product((F(1),rho),repeat=len(ds)))
            assert (low>=0)==(cap is None or rho<=cap)
            assert (low>0)==(not zero and (cap is None or rho<cap));corners+=2
    source=[]
    ids=sorted(set(i for b in x['batches'] for i in b['baseline']))
    for a,b in it.combinations(x['sources'],2):
        for m in metals:
            rev=one=both=0
            for i,j in it.combinations(ids,2):
                d=F(a['chemistry'][m][i])-F(a['chemistry'][m][j]);e=F(b['chemistry'][m][i])-F(b['chemistry'][m][j])
                rev+=int(d*e<0);one+=int((d==0)!=(e==0));both+=int(d==e==0)
            source.append(dict(first=a['name'],second=b['name'],metal=m,pairs=len(ids)*(len(ids)-1)//2,reversals=rev,tieMismatch=one,bothTied=both))
    return bounds,source,corners

def threshold_fixture():
    # Synthetic fixed orders with P=1, Q=3/5, so strict improvement holds for rho<5/3.
    a=[f'A{i}' for i in range(10)];b=[f'B{i}' for i in range(10)]
    c={i:str(100-j%10) for j,i in enumerate(a+b)}
    return dict(sources=[dict(name='Synthetic reference',chemistry={'Zn':c})],batches=[dict(name='Positive batch',baseline=a[5:]+a[:5],added=a),dict(name='Negative batch',baseline=b,added=b[:2]+b[5:8]+b[2:5]+b[8:])]),dict(target=50,budget=50,recovery=75,release=1)

def main():
    html=(APP/'index.html').read_text();sample=json.loads((APP/'example.json').read_text());options=dict(target=25,budget=25,recovery=75,release=1);cases=[(sample,options),threshold_fixture()]
    rng=random.Random(21109)
    for j in range(60):
        ids=[str(i) for i in range(rng.randint(4,6))];metals=['Pb','Zn'][:1+j%2];src=[]
        for i in range(1+j%3):
            chem={m:{id:str(rng.randrange(1,8)) for id in ids} for m in metals};src.append(dict(name=f'Source {i}',chemistry=chem))
        batches=[dict(name='Full',baseline=rng.sample(ids,len(ids)),added=rng.sample(ids,len(ids)))]
        for i in range(1+j%2):
            s=rng.sample(ids,len(ids)-1);batches.append(dict(name=f'Batch {i}',baseline=rng.sample(s,len(s)),added=rng.sample(s,len(s))))
        cases.append((dict(sources=src,batches=batches),dict(target=rng.choice([25,50,75]),budget=rng.choice([25,50,75]),recovery=75,release=rng.choice([1,2,4]))))
    results=call_engine(html,cases);corners=0
    for (x,o),r in zip(cases,results):
        expected,src,c=reference(x,o);corners+=c;actual=[(w['metal'],None if w['cap'] is None else F(w['cap']),w['zeroMargin']) for w in r['weightRobustness']];assert expected==actual,(expected,actual);assert src==r['sourceOrder']
    assert results[1]['weightRobustness']==[dict(metal='Zn',cap='5/3',zeroMargin=False)]
    # Expanded capacity, but unchanged bounded-enumeration protections.
    ids=[str(i) for i in range(8)];x=dict(sources=[dict(name='Synthetic',chemistry={f'M{i}':dict(zip(ids,map(str,range(8)))) for i in range(8)})],batches=[dict(name=f'Batch {i+1}',baseline=ids,added=ids[::-1]) for i in range(45)])
    nine=copy.deepcopy(x);nine['sources'][0]['chemistry']['Ninth']=dict(zip(ids,map(str,range(8))))
    many=copy.deepcopy(x);many['batches'].append(dict(name='Batch 46',baseline=ids,added=ids[::-1]))
    capacity,invalid_m,invalid_b=call_engine(html,[(x,options),(nine,options),(many,options)])
    assert capacity['batches']==45 and len(capacity['metals'])==8 and capacity['exact']['worlds']==1
    assert 'error' in invalid_m and 'error' in invalid_b
    wb=(APP/'SoilMag_Example.xlsx').read_bytes();embedded=base64.b64decode(re.search(r'<script id="workbook-base64" type="text/plain">(.*?)</script>',html,re.S).group(1),validate=True);assert wb==embedded
    with zipfile.ZipFile(APP/'SoilMag_Example.xlsx') as z:assert z.testzip() is None
    assert not re.search('[\u0600-\u06ff]',html)
    print(json.dumps(dict(status='PASS',synthetic_cases=len(cases),explicit_weight_corner_sign_checks=corners,source_order_cases=len(cases),strict_threshold='5/3',capacity='8 metals / 45 batches',excessive_capacity_rejected=2,example_xlsx_sha256=hashlib.sha256(wb).hexdigest(),embedded_workbook='byte-identical'),indent=2))
if __name__=='__main__':main()
