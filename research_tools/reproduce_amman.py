#!/usr/bin/env python3
"""Public-input independent refit of the R94 reconstructed-source common-list subset.

No private archive, alternate LF values, cadmium or external datasets are used.
All model selections use training-side two-block holdouts only. The public source
hash is fixed; compare results against the supplied aggregate reference table.
"""
import argparse, csv, hashlib, io, itertools, math
from fractions import Fraction as F
from pathlib import Path
from functools import lru_cache
import numpy as np

MET = ['Fe','Zn','Cu','Cr','Co','Ni','Mn','Pb']
FEATURES = [[0],[1],[0,2],[1,3],[0,1],[0,1,2],[0,1,3],[0,1,2,3]]
NAMES = ['F','C','Fv','Cv','FC','FCvF','FCvC','FCvB']
COST = [1,1,2,2,2,3,3,4]
MENUS = {'M00':[0,1], 'M10':[0,1,2,3], 'Mplus':list(range(8))}
PAIRS = [('M00','M10'),('M00','Mplus'),('M10','Mplus')]
SRC = 'e1804049d7e2819e8b1228eb55db81524caaa18cb6d4745000c20d3ce609d105'
COLS = ['Fine_LF_reconstructed','Coarse_LF_reconstructed','Fine_FD_pct','Coarse_FD_pct']
TOL = 1e-12

def reproduce(path):
    raw=Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=SRC: raise ValueError('Public source checksum mismatch')
    allrows=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
    def valid(r):
        try: return all(math.isfinite(float(r[c])) for c in COLS)
        except (ValueError,TypeError): return False
    rows=sorted([r for r in allrows if valid(r)],key=lambda r:int(r['Sample']))
    ids=np.array([int(r['Sample']) for r in rows]); G=np.array([int(r['StationNumber']) for r in rows]); groups=tuple(sorted(set(G)))
    assert len(rows)==43 and 24 not in ids and len(groups)==10
    X0=np.array([[float(r[c]) for c in COLS] for r in rows]); X0[:,:2]=np.log10(X0[:,:2]);Y=np.log10(np.array([[float(r[m+'_mgkg']) for m in MET] for r in rows]));assert np.isfinite(Y).all()
    def split(pool):
        pool=np.array(pool); return [(tuple(pool[~np.isin(G[pool],pair)]),tuple(pool[np.isin(G[pool],pair)])) for pair in itertools.combinations(sorted(set(G[pool])),2)]
    result=[]; selected=[]
    for treatment in ['raw','nonnegative','deadband1','deadband2']:
        X=X0.copy()
        if treatment=='nonnegative': X[:,2:]=np.maximum(X[:,2:],0)
        if treatment.startswith('deadband'): X[:,2:]=np.where(X[:,2:]>=int(treatment[-1]),X[:,2:],0)
        @lru_cache(None)
        def evaluate(tr,te):
            tr,te=np.array(tr),np.array(te);n=len(te);h=(n+3)//4;tid=ids[te];chem=Y[te];gg=G[te]
            targets=np.zeros((n,8),int)
            for m in range(8):
                assert len(set(chem[:,m]))==n
                targets[np.lexsort((tid,-chem[:,m]))[:h],m]=1
            weight=np.zeros(n)
            for g in np.unique(gg): mask=gg==g;weight[mask]=1/(len(np.unique(gg))*mask.sum())
            out=[]
            for fs in FEATURES:
                xx=X[tr][:,fs];mu=xx.mean(0);sd=xx.std(0);sd[sd<1e-12]=1
                A=np.c_[np.ones(len(tr)),(xx-mu)/sd];B=np.c_[np.ones(n),(X[te][:,fs]-mu)/sd]
                Q,R=np.linalg.qr(A,mode='reduced');pred=B@np.linalg.solve(R,Q.T@Y[tr]);
                ranks=(2*(pred[:,None,:]>pred[None,:,:]).sum(1)+(pred[:,None,:]==pred[None,:,:]).sum(1)).sum(1)
                o=np.lexsort((tid,-ranks));rec=tuple(F(int(v),h) for v in targets[o[:h]].sum(0));mae=float((abs(pred-chem)*weight[:,None]).sum(0).mean())
                cumulative=np.cumsum(targets[o],axis=0)
                depth={t:int(np.flatnonzero((cumulative>=math.ceil(F(t)*h)).all(1))[0])+1 for t in ['1/2','3/4','9/10']}
                out.append((rec,mae,depth,n,tuple(int(i) for i in tid[o])))
            return out
        outer=split(tuple(range(len(ids)))); assert len(outer)==45
        acc={}
        for tr,te in outer:
            inn=[evaluate(t,u) for t,u in split(tr)]; ev=evaluate(tr,te)
            rec=[sum((sum(v[j][0],F(0))/8 for v in inn),F(0))/len(inn) for j in range(8)]
            mae=[sum(v[j][1] for v in inn)/len(inn) for j in range(8)]
            batch='|'.join(str(g) for g in sorted(set(G[list(te)])))
            for obj in ['REC','MAE']:
                for pol,menu in MENUS.items():
                    candidates=list(menu)
                    if obj=='REC':
                        best=max(rec[j] for j in candidates);candidates=[j for j in candidates if float(best-rec[j])<=TOL]
                    best=min(mae[j] for j in candidates);candidates=[j for j in candidates if mae[j]-best<=TOL];j=min(candidates,key=lambda j:(COST[j],j))
                    acc[batch,obj,pol]=ev[j];selected.append(dict(treatment=treatment,batch=batch,objective=obj,policy=pol,chosen=NAMES[j]))
        for obj in ['REC','MAE']:
            for p0,p1 in PAIRS:
                a=[v for (b,o,p),v in acc.items() if o==obj and p==p0]; b=[v for (b,o,p),v in acc.items() if o==obj and p==p1]
                delta=[sum((v[0][m]-u[0][m] for u,v in zip(a,b)),F(0))/45 for m in range(8)];worst=min(delta);macro=sum(delta,F(0))/8
                for t,ell in itertools.product(['1/2','3/4','9/10'],[1,2,4,8]):
                    def total(v):return sum(min(x[3],ell*((x[2][t]+ell-1)//ell)) for x in v)
                    d0,d1=total(a),total(b);saving=d0-d1
                    result.append(dict(source='reconstructed',treatment=treatment,objective=obj,base=p0,added=p1,recovery=t,release=str(ell),batches='45',base_released=str(d0),added_released=str(d1),saving=str(saving),macro_delta=str(macro),worst_metal_delta=str(worst),**{m+'_delta':str(v) for m,v in zip(MET,delta)},gate=str(int(worst>=0 and saving>0))))
        evaluate.cache_clear()
    return result,selected

def main():
    root=Path(__file__).resolve().parents[1];p=argparse.ArgumentParser();p.add_argument('--input',type=Path,default=root/'endpoint_extension/Source_Reconstructed_Master_44.csv');p.add_argument('--reference',type=Path,default=Path(__file__).with_name('r94_reconstructed_reference.csv'));p.add_argument('--out',type=Path,default=Path('public_refit_results.csv'));a=p.parse_args();result,selected=reproduce(a.input)
    keys=['source','treatment','objective','base','added','recovery','release']
    idx=lambda rows:{tuple(r[k] for k in keys):r for r in rows}
    with a.reference.open(newline='',encoding='utf-8') as f: ref=idx(csv.DictReader(f))
    actual=idx(result);assert len(ref)==len(actual)==288 and set(ref)==set(actual)
    for k,r in actual.items():
        assert r==ref[k],(k,r,ref[k])
    with a.out.open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=list(result[0]));w.writeheader();w.writerows(result)
    print(f'PASS: {len(actual)}/288 aggregate rows; {len(selected)} nested selected policies; {sum(int(r["gate"]) for r in result)} joint gates.')
if __name__=='__main__':main()
