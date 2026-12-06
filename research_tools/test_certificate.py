#!/usr/bin/env python3
"""Independent small-instance exhaustive oracle for the browser-local certificate.

Requires Node.js and Python standard library only. Enumerates full globally shared
strict orders within concentration ties, rather than cutoff-graph search. All
fixtures are synthetic. This checks arithmetic, not scientific validity.
"""
from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
import itertools as I, json, random, math, re, subprocess, tempfile, copy

ROOT=Path(__file__).resolve().parents[1]
APP=ROOT/'docs/target-certification'

def oracle(x,o):
    metals=sorted(x['sources'][0]['chemistry']); batches=x['batches']; B=len(batches)
    samples=sorted(set().union(*(set(b['baseline']) for b in batches)))
    h=[math.ceil(F(o['target'],100)*len(b['baseline'])) for b in batches]
    k=[math.ceil(F(o['budget'],100)*len(b['baseline'])) for b in batches]
    def metrics(bi,targets):
        b=batches[bi];a,z=b['baseline'],b['added'];q=math.ceil(F(o['recovery'],100)*h[bi]);
        delta=tuple(F(len(set(z[:k[bi]])&T)-len(set(a[:k[bi]])&T),h[bi]) for T in targets)
        def depth(p):return min(len(p),math.ceil(F(max(sorted(p.index(i)+1 for i in T)[q-1] for T in targets),o['release']))*o['release'])
        return depth(a)-depth(z),delta
    def sumworld(v):return (sum(s for s,d in v),tuple(sum((d[m] for s,d in v),F(0))/B for m in range(len(metals))))
    exact=[];local=[];by=[];target_sets=defaultdict(set)
    global_abs=[]; batch_abs=[[] for _ in batches]; source_abs=[]; world_signatures=set()
    def absolute(bi,targets):
        b=batches[bi];a,z=b['baseline'],b['added'];q=math.ceil(F(o['recovery'],100)*h[bi]);
        def calc(order):
            hit=tuple(F(len(set(order[:k[bi]])&T),h[bi]) for T in targets)
            d=max(sorted(order.index(i)+1 for i in T)[q-1] for T in targets)
            return min(len(order),math.ceil(F(d,o['release']))*o['release']),hit
        a,ar=calc(a);z,zr=calc(z);return a,z,ar,zr
    def sumabs(v):return (sum(t[0] for t in v),sum(t[1] for t in v),tuple(sum((t[2][m] for t in v),F(0))/B for m in range(len(metals))),tuple(sum((t[3][m] for t in v),F(0))/B for m in range(len(metals))))
    def absrange(v):return ([min(t[0] for t in v),max(t[0] for t in v)],[min(t[1] for t in v),max(t[1] for t in v)],[(str(min(t[2][m] for t in v)),str(max(t[2][m] for t in v)),str(min(t[3][m] for t in v)),str(max(t[3][m] for t in v))) for m in range(len(metals))])
    for s in x['sources']:
        msign=[]
        for mi,m in enumerate(metals):
            v={i:F(str(s['chemistry'][m][i])) for i in samples};groups=[sorted(i for i in samples if v[i]==a) for a in sorted(set(v.values()),reverse=True)]
            signatures=set()
            for p in I.product(*(I.permutations(g) for g in groups)):
                order=[i for g in p for i in g]
                signatures.add(tuple(tuple(sorted([i for i in order if i in b['baseline']][:h[bi]])) for bi,b in enumerate(batches)))
            msign.append(sorted(signatures))
            for bi in range(B):target_sets[bi,mi].update(sig[bi] for sig in signatures)
        ws=[];ls=[set() for _ in batches]; sa=[]
        for q in I.product(*msign):
            vv=[];aa=[];signature=[]
            for bi in range(B):
                t=[set(sig[bi]) for sig in q];v=metrics(bi,t);vv.append(v);ls[bi].add(v);av=absolute(bi,t);aa.append(av);batch_abs[bi].append(av);signature.append(tuple(tuple(sorted(T)) for T in t))
            ws.append(sumworld(vv));sa.append(sumabs(aa));world_signatures.add((s['name'],tuple(signature)))
        global_abs.extend(sa);source_abs.append(absrange(sa));exact.extend(ws);local.append(ls);by.append((s['name'],len(ws),sum(a>0 and min(d)>=0 for a,d in ws)))
    def rangeof(vals):
        return ([min(v[0] for v in vals),max(v[0] for v in vals)],[(str(min(v[1][m] for v in vals)),str(max(v[1][m] for v in vals))) for m in range(len(metals))])
    loose=[sumworld(v) for v in I.product(*(set().union(*(s[bi] for s in local)) for bi in range(B)))];sc=[sumworld(v) for s in local for v in I.product(*s)]
    def normalize(a):return (a[0],[(str(F(l)),str(F(u))) for l,u in a[1]])
    counts=[]
    for (bi,mi),t in sorted(target_sets.items()):
        u=set.union(*(set(z) for z in t));c=set.intersection(*(set(z) for z in t));counts.append((len(t),math.comb(len(u-c),h[bi]-len(c))-len(t),sorted(c),sorted(u-c)))
    return {'exact':normalize(rangeof(exact)),'sourceCoherent':normalize(rangeof(sc)),'independentBatch':normalize(rangeof(loose)),'worlds':len(exact),'passing':sum(s>0 and min(d)>=0 for s,d in exact),'targets':counts,'by':by,'absolute':absrange(global_abs),'batches':[absrange(v) for v in batch_abs],'sourceAbs':source_abs,'worldSignatures':world_signatures}

def main():
    rng=random.Random(96091);cases=[(json.loads((APP/'example.json').read_text()),dict(target=25,budget=25,recovery=75,release=1))]
    for j in range(100):
        n=rng.randint(4,7);ids=[chr(65+i) for i in range(n)];metals=['Pb','Zn'][:1+j%2];sources=[]
        for si in range(1+j%3):
            chem={}
            for m in metals:
                p=list(range(n));rng.shuffle(p)
                if j%3!=0:p[p.index(1)]=0
                if j%5==0:p[p.index(3)]=2
                chem[m]=dict(zip(ids,map(str,p)))
            sources.append(dict(name='Source '+str(si),chemistry=chem))
        batches=[dict(name='Full',baseline=rng.sample(ids,n),added=rng.sample(ids,n))]
        for b in range(1+j%2):
            q=rng.sample(ids,n-1);batches.append(dict(name=f'Part {b+1}',baseline=rng.sample(q,len(q)),added=rng.sample(q,len(q))))
        cases.append((dict(sources=sources,batches=batches),dict(target=rng.choice([25,40,50,75]),budget=rng.choice([25,50,75]),recovery=rng.choice([50,75,100]),release=rng.choice([1,2,4]))))
    engine=re.search(r'<script id="engine">\s*(.*?)</script>',(APP/'index.html').read_text(),re.S).group(1)
    with tempfile.TemporaryDirectory() as t:
        p=Path(t)/'engine.js';p.write_text(engine);r=Path(t)/'runner.js';r.write_text('const {certify}=require("./engine.js");const fs=require("fs");const cases=JSON.parse(fs.readFileSync(0,"utf8"));console.log(JSON.stringify(cases.map(([x,o])=>certify(x,o))));');results=json.loads(subprocess.check_output(['node',str(r)],input=json.dumps(cases),text=True))
    def normalized_absolute(v):return (v['baselineDepth'],v['addedDepth'],[tuple(str(F(z)) for z in (*m['baseline'],*m['added'])) for m in v['recall']])
    for (x,o),r in zip(cases,results):
        q=oracle(x,o)
        for label in ['exact','sourceCoherent','independentBatch']:
            actual=(r[label]['saving'],[(str(F(z['lo'])),str(F(z['hi']))) for z in r[label]['recall']]);assert actual==q[label],(label,actual,q[label])
        assert (r['exact']['worlds'],r['exact']['passing'])==(q['worlds'],q['passing'])
        assert [(z['targets'],int(z['unsupported']),z['necessary'],z['ambiguous']) for z in r['targetRows']]==q['targets']
        assert [(s['source'],s['worlds'],s['pass']) for s in r['bySource']]==q['by']
        assert normalized_absolute(r['absolute'])==q['absolute']
        assert [normalized_absolute(b) for b in r['batchDetails']]==q['batches']
        assert [normalized_absolute(v) for v in r['bySource']]==q['sourceAbs']
        for i,key in enumerate(('minimum','maximum')):
            w=r['witnesses'][key]; sig=(w['source'],tuple(tuple(tuple(m['targets']) for m in b['metals']) for b in w['batches']))
            assert sig in q['worldSignatures']
            saving=0
            for b,wb in zip(x['batches'],w['batches']):
                h=math.ceil(F(o['target'],100)*len(b['baseline']));k=math.ceil(F(o['budget'],100)*len(b['baseline']));need=math.ceil(F(o['recovery'],100)*h)
                for j,m in enumerate(wb['metals']):
                    T=set(m['targets']);assert len(T)==h==m['targetCount'];assert len(T&set(b['baseline'][:k]))==m['baselineHits'];assert len(T&set(b['added'][:k]))==m['addedHits']
                def dep(p):return min(len(p),math.ceil(F(max(sorted(p.index(j)+1 for j in m['targets'])[need-1] for m in wb['metals']),o['release']))*o['release'])
                a,z=dep(b['baseline']),dep(b['added']);assert (a,z,a-z)==(wb['baselineDepth'],wb['addedDepth'],wb['saving']);saving+=a-z
            assert saving==r['exact']['saving'][i]
    # Rejected inputs must never yield a certificate.
    base,opts=cases[0]; invalid=[]
    def mutate(fn):
        x=copy.deepcopy(base);fn(x);invalid.append((x,opts))
    mutate(lambda x:x['sources'][0]['chemistry']['Zn'].__setitem__('A', ['90']))
    mutate(lambda x:x['sources'][0]['chemistry']['Zn'].__setitem__('A', 90.1))
    mutate(lambda x:x['sources'][0]['chemistry']['Zn'].pop('A'))
    mutate(lambda x:x['batches'][0]['added'].__setitem__(0,x['batches'][0]['added'][1]))
    mutate(lambda x:x['batches'][1].update(name=x['batches'][0]['name']))
    mutate(lambda x:x['sources'][1].update(name=x['sources'][0]['name']))
    invalid.append((base,{**opts,'budget':0}));invalid.append((base,{**opts,'release':41}))
    ids=[str(i) for i in range(40)];huge={'sources':[{'name':'All ties','chemistry':{'Zn':{i:'1' for i in ids}}}],'batches':[{'name':'Large','baseline':ids,'added':ids}]};invalid.append((huge,{**opts,'target':50}))
    with tempfile.TemporaryDirectory() as t:
        p=Path(t)/'engine.js';p.write_text(engine);r=Path(t)/'reject.js';r.write_text('const {certify}=require("./engine.js");const fs=require("fs");console.log(JSON.stringify(JSON.parse(fs.readFileSync(0,"utf8")).map(([x,o])=>{try{certify(x,o);return false}catch(e){return true}})));');rejected=json.loads(subprocess.check_output(['node',str(r)],input=json.dumps(invalid),text=True))
    assert all(rejected)
    print(f'PASS: {len(cases)} independent exact-order oracle cases, including the built-in synthetic example; absolute depths, recalls, per-batch/source extrema and {2*len(cases)} endpoint witnesses verified. {len(invalid)}/{len(invalid)} malformed or excessive inputs rejected.')
if __name__=='__main__':main()
