#!/usr/bin/env python3
"""R92: frozen R90 no-Cd policy outer refit, budget and exact weight-sign audit."""
import argparse, collections, hashlib, io, itertools, json, math, pathlib, zipfile
from fractions import Fraction as F
import numpy as np
import pandas as pd
P=pathlib.Path
R44SHA='f3ca100177a220faaa722650526bc89a5f9e9a4d7960aa3d373e5f24fc209c9a'
R90SHA='8a6353f2a0429285207abfd9fa38ed02e08139c1f431d996ecade0db03695c83'
SRC='e1804049d7e2819e8b1228eb55db81524caaa18cb6d4745000c20d3ce609d105'
MET=['Fe','Zn','Cu','Cr','Co','Ni','Mn','Pb']; PANELS=['common8']+MET
FEAT=dict(zip(['F','C','Fv','Cv','FC','FCvF','FCvC','FCvB'],[[0],[1],[0,2],[1,3],[0,1],[0,1,2],[0,1,3],[0,1,2,3]]))
POL=['M00','M10','M01','M11','Mplus','DF','DC','DI']; OBJ=['REC','MAE']; TOL=1e-12
H=lambda b:hashlib.sha256(b).hexdigest()
def open_zip(p,sha):
    assert H(p.read_bytes())==sha,(p,'hash'); z=zipfile.ZipFile(p);assert z.testzip() is None;return z
def nest(z,n):
    a=zipfile.ZipFile(io.BytesIO(z.read(n))); assert a.testzip() is None;return a
def read(z,n):return pd.read_csv(io.BytesIO(z.read(n)),compression='gzip' if n.endswith('.gz') else None)
def ceil_frac(a,n):return (a.numerator*n+a.denominator-1)//a.denominator
def order(x,ids):return np.lexsort((ids,-x))
def ranking(pred):return (pred[:,None,:]>pred[None,:,:]).sum(1)*2+(pred[:,None,:]==pred[None,:,:]).sum(1)
def ratio(p,q):
    if p<=q:return F(1)
    if q==0:return None
    return F(int(p),int(q))
def execute(r44p,r90p,out):
    out.mkdir(parents=True,exist_ok=True);qa=collections.Counter();maxerr=0.;r44=open_zip(r44p,R44SHA);r90=open_zip(r90p,R90SHA)
    for line in r90.read('SHA256SUMS.txt').decode().splitlines():
        h,n=line.split(maxsplit=1);assert H(r90.read(n.lstrip('*')))==h;qa['R90_manifest']+=1
    r6=nest(nest(nest(nest(r44,'02_Parent_Evidence/R9_Controlled_Research_Audit.zip'),'R8_Controlled_Research_Audit.zip'),'R7_Controlled_Research_Audit.zip'),'R6_Controlled_Research_Audit.zip')
    b=r6.read('locked_R5/baseline/amman/Source_Reconstructed_Master_44.csv');assert H(b)==SRC
    a=pd.read_csv(io.BytesIO(b));cols=['Fine_LF_reconstructed','Coarse_LF_reconstructed','Fine_FD_pct','Coarse_FD_pct'];a=a.dropna(subset=cols).sort_values('Sample').reset_index(drop=True)
    ids=a.Sample.to_numpy(int);G=a.StationNumber.to_numpy(int);groups=sorted(set(G));assert len(a)==43 and 24 not in ids and len(groups)==10
    alt=r6.read('Sahab_V34_Amman44_primary.csv');assert hashlib.sha1(b'blob '+str(len(alt)).encode()+b'\0'+alt).hexdigest()=='81881e3d7d4596ea2fd1ce2be7295f9cd366e6d7';alt=pd.read_csv(io.BytesIO(alt)).set_index('sample_id')
    X0=a[cols].to_numpy();X1=X0.copy();X1[:,:2]=alt.loc[ids,['Fine_LF','Coarse_LF']];X0[:,:2]=np.log10(X0[:,:2]);X1[:,:2]=np.log10(X1[:,:2]);Y=np.log10(a[[m+'_mgkg' for m in MET]].to_numpy())
    plans={};denoms=[];ns=set()
    for deleted in [0]+groups:
        pool=np.flatnonzero(G!=deleted) if deleted else np.arange(len(ids));sub=[]
        for aa,bb in itertools.combinations(sorted(set(G[pool])),2):
            mask=np.isin(G[pool],[aa,bb]);tr=pool[~mask];te=pool[mask];n=len(te);h=math.ceil(n/4);nn=[int((G[te]==g).sum()) for g in [aa,bb]];d=8*h*math.lcm(*nn);denoms.append(d);ns.add(n);sub.append((f'{aa}|{bb}',tr,te,n,h,nn,d))
        plans[deleted]=sub
    D=math.lcm(*denoms);assert D<10**12
    points=sorted({F(1,5),F(1,2),F(1,4)}|{F(j,n) for n in ns for j in range(n+1) if F(1,5)<=F(j,n)<=F(1,2)})
    seen=set();alphas=[];cells=[]
    for x in points:
        v=tuple(ceil_frac(x,n) for n in sorted(ns))
        if v not in seen:alphas.append(x);cells.append(v);seen.add(v)
    assert len(alphas)==28,(len(alphas),alphas)
    qidx=cells.index(tuple(ceil_frac(F(1,4),n) for n in sorted(ns)));assert alphas[qidx]==F(1,4)
    pd.DataFrame([dict(alpha=str(x),**{f'n{n}':k for n,k in zip(sorted(ns),v)}) for x,v in zip(alphas,cells)]).to_csv(out/'budget_vectors.csv',index=False)
    results=[];tieaudit=[]
    for source,Xb in [('reconstructed',X0),('alternate',X1)]:
      for treatment in ['raw','nonnegative','deadband1','deadband2']:
        X=Xb.copy()
        if treatment=='nonnegative':X[:,2:]=np.maximum(X[:,2:],0)
        if treatment.startswith('deadband'):X[:,2:]=np.where(X[:,2:]>=int(treatment[-1]),X[:,2:],0)
        prefix=f'results/outer_ledgers/{source}_no_Cd_{treatment}_';cs=read(r90,prefix+'common.csv.gz').set_index(['deleted','batch','objective','policy']);is_=read(r90,prefix+'individual.csv.gz').set_index(['deleted','batch','objective','metal','policy']);assert cs.index.is_unique and is_.index.is_unique
        cdict=cs.to_dict('index');idict=is_.to_dict('index')
        for deleted,pl in plans.items():
          B=len(pl);vals=np.empty((B,28,2,9,8,2),dtype=np.int64); nvec=np.empty(B,dtype=np.int64); hvec=nvec.copy()
          for bi,(batch,tr,te,n,h,nn,d) in enumerate(pl):
            tid=ids[te];gg=G[te];nvec[bi]=n;hvec[bi]=h;assert d>0 and D%d==0
            scale=math.lcm(*nn);chem=Y[te];tar=np.zeros((n,8),dtype=np.int64)
            for m in range(8):
                assert len(set(chem[:,m]))==n
                tar[order(chem[:,m],tid)[:h],m]=1;qa['unique_chemical_targets']+=1
            wt=np.empty_like(tar)
            for g in np.unique(gg):
                mask=gg==g;wt[mask]=tar[mask].sum(0)*(scale//int(mask.sum()))
            er=tar*scale-wt
            cp={};ip={}
            for name,fs in FEAT.items():
                xx=X[tr][:,fs];mu=xx.mean(0);sd=xx.std(0);sd[sd<1e-12]=1
                A=np.column_stack((np.ones(len(tr)),(xx-mu)/sd));C=np.column_stack((np.ones(n),(X[te][:,fs]-mu)/sd));Q,R=np.linalg.qr(A,mode='reduced');coef=np.linalg.solve(R,Q.T@Y[tr]);pred=C@coef;svd=C@np.linalg.lstsq(A,Y[tr],rcond=None)[0]
                err=float(np.max(np.abs(pred-svd)));maxerr=max(err,maxerr);assert err<1e-10;qa['outer_fits']+=1;qa['SVD_prediction_cells']+=pred.size
                rn=ranking(pred);rns=ranking(svd);assert np.array_equal(rn,rns),('QR/SVD ranking mismatch',source,treatment,deleted,batch,name);qa['SVD_rank_cells']+=rn.size
                cp[name]=order((rn/(2*n)).mean(1),tid);exact=order(rn.sum(1),tid);ip[name]=[order(pred[:,m],tid) for m in range(8)]
                if not np.array_equal(cp[name],exact):
                    tieaudit.append(dict(source=source,treatment=treatment,deleted=deleted,batch=batch,model=name,quarter_set_changed=int(set(cp[name][:h])!=set(exact[:h])),differing_budget_prefixes=sum(set(cp[name][:ceil_frac(al,n)])!=set(exact[:ceil_frac(al,n)]) for al in alphas)))
                qa['exact_midrank_comparisons']+=1
            for name,j in [('F',0),('C',1)]:
                cp['direct_'+name]=order(X[te,j],tid);ip['direct_'+name]=[cp['direct_'+name]]*8
            ks=np.array([ceil_frac(al,n) for al in alphas])-1
            for oi,obj in enumerate(OBJ):
              for pi,p in enumerate(POL):
                rr=cdict[deleted,batch,obj,p];name=rr['chosen'] if p.startswith('M') else 'direct_'+rr['chosen']
                oo=cp[name];trc=np.cumsum(tar[oo],axis=0);tec=np.cumsum(er[oo],axis=0)
                vals[bi,:,oi,0,pi,0]=trc[ks].sum(1)*(D//(8*h));vals[bi,:,oi,0,pi,1]=tec[ks].sum(1)*(D//d)
                qr=trc[h-1]/h;qe=tec[h-1].sum()/d
                assert abs(qr.mean()-rr['macro_recall'])<TOL and abs(qe-rr['macro_excess'])<TOL,('common quarter',source,treatment,deleted,batch,obj,p,qr.mean(),rr['macro_recall'],qe,rr['macro_excess'])
                assert max(abs(qr-np.array([rr[m+'_recall'] for m in MET])))<TOL;qa['common_quarter_fields']+=10
                for mi,m in enumerate(MET):
                    r=idict[deleted,batch,obj,m,p];name=r['chosen'] if p.startswith('M') else 'direct_'+r['chosen'];oo=ip[name][mi];cr=tar[oo,mi].cumsum();ce=er[oo,mi].cumsum()
                    vals[bi,:,oi,mi+1,pi,0]=cr[ks]*(D//h);vals[bi,:,oi,mi+1,pi,1]=ce[ks]*(D//(h*scale));assert abs(cr[h-1]/h-r['recall'])<TOL and abs(ce[h-1]/(h*scale)-r['excess'])<TOL;qa['individual_quarter_fields']+=2
                qa['quarter_order_records']+=9
          for oi,obj in enumerate(OBJ):
           for mi,panel in enumerate(PANELS):
            v=vals[:,:,oi,mi,:,:]
            for label,idx,compare in [('frequency',1,[0,5,6,7]),('expanded',4,[0,1,5,6,7])]:
                margins=np.concatenate([v[:,:,idx,1,None]]+[v[:,:,idx,:]-v[:,:,c,:] for c in compare],axis=2)
                eq=margins.sum(0);nw=np.einsum('b,baj->aj',nvec,margins);hw=np.einsum('b,baj->aj',hvec,margins);pos=np.maximum(margins,0).sum(0);neg=-np.minimum(margins,0).sum(0)
                for ai,alpha in enumerate(alphas):
                    p0=pos[ai];q0=neg[ai];rt=[ratio(p,q) for p,q in zip(p0,q0)];finite=[x for x in rt if x is not None];crit=min(finite) if finite else None
                    xeq=bool((eq[ai]>0).all());assert xeq==bool((eq[ai]/(D*B)>TOL).all())
                    a15=bool((2*p0-3*q0>0).all());a2=bool((p0-2*q0>0).all());assert a15==(xeq and (crit is None or crit>F(3,2))) and a2==(xeq and (crit is None or crit>2));qa['weight_identity_checks']+=2
                    results.append(dict(source=source,treatment=treatment,deleted=deleted,objective=obj,panel=panel,comparison=label,alpha=str(alpha),quarter=int(ai==qidx),batches=B,minimum_equal_margin=str(F(int(eq[ai].min()),D*B)),equal=int(xeq),n_weight=int((nw[ai]>0).all()),h_weight=int((hw[ai]>0).all()),ratio_1p5=int(a15),ratio_2=int(a2),critical_ratio=str(crit) if crit is not None else 'inf'))
        print(source,treatment,'complete',flush=True)
    df=pd.DataFrame(results);df.to_csv(out/'budget_weight_cases.csv',index=False)
    pd.DataFrame(tieaudit,columns=['source','treatment','deleted','batch','model','quarter_set_changed','differing_budget_prefixes']).to_csv(out/'midrank_tie_sensitivity.csv',index=False)
    weightcols=['equal','n_weight','h_weight','ratio_1p5','ratio_2'];summ=[]
    for (panel,obj,comparison),d in df.query('deleted!=0').groupby(['panel','objective','comparison']):
        for scope,sub in [('quarter',d.query('quarter==1')),('full',d)]:
            crit=[F(x) for x in sub.critical_ratio if x!='inf'];threshold=min(crit) if crit else None
            ss=dict(panel=panel,objective=obj,comparison=comparison,scope=scope,cases=len(sub),**{k:int(sub[k].sum()) for k in weightcols},all_case_vectors_equal=int((sub.groupby('alpha').equal.sum()==80).sum()),all_case_vectors_ratio_1p5=int((sub.groupby('alpha').ratio_1p5.sum()==80).sum()),all_case_vectors_ratio_2=int((sub.groupby('alpha').ratio_2.sum()==80).sum()),critical_ratio=str(threshold) if threshold is not None else 'inf');summ.append(ss)
    pd.DataFrame(summ).to_csv(out/'budget_weight_summary.csv',index=False)
    (out/'QA.json').write_text(json.dumps(dict(status='PASS',denominator=D,budget_vectors=len(alphas),qa=dict(qa),max_QR_SVD_error=maxerr,case_rows=len(df),midrank_tie_cases=len(tieaudit),midrank_quarter_changed=sum(t['quarter_set_changed'] for t in tieaudit)),indent=2,sort_keys=True)+'\n'); print((out/'QA.json').read_text(),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--r44',type=P,required=True);p.add_argument('--r90',type=P,required=True);p.add_argument('--out',type=P,required=True);a=p.parse_args();execute(a.r44,a.r90,a.out)
