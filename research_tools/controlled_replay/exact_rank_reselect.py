#!/usr/bin/env python3
"""R92 numerical follow-up: reselect inner common list with integer midranks."""
import argparse, collections, json, io, math, itertools, pathlib
from fractions import Fraction as F
import pandas as pd, numpy as np
from replay_budget import *
COST=[1,1,2,2,2,3,3,4];NAMES=list(FEAT);MEN=[[0,1],[0,1,2,3],[0,1,4],[0,1,2,3,4],list(range(8))]
def choose(rec,mae,menu,obj):
    c=list(menu)
    if obj=='REC':a=max(rec[j] for j in c);c=[j for j in c if a-rec[j]<=TOL]
    a=min(mae[j] for j in c);c=[j for j in c if mae[j]-a<=TOL];return min(c,key=lambda j:(COST[j],j))
def masks(z,k,ids):
    o=np.lexsort((np.broadcast_to(ids,z.shape),-z),axis=1);p=np.zeros_like(z,dtype=int);np.put_along_axis(p,o[:,:k],1,axis=1);return p,o

def execute(r44p,r90p,out):
    out.mkdir(exist_ok=True,parents=True);q=collections.Counter();r44=open_zip(r44p,R44SHA);r90=open_zip(r90p,R90SHA)
    r6=nest(nest(nest(nest(r44,'02_Parent_Evidence/R9_Controlled_Research_Audit.zip'),'R8_Controlled_Research_Audit.zip'),'R7_Controlled_Research_Audit.zip'),'R6_Controlled_Research_Audit.zip');b=r6.read('locked_R5/baseline/amman/Source_Reconstructed_Master_44.csv');assert H(b)==SRC
    a=pd.read_csv(io.BytesIO(b));cols=['Fine_LF_reconstructed','Coarse_LF_reconstructed','Fine_FD_pct','Coarse_FD_pct'];a=a.dropna(subset=cols).sort_values('Sample').reset_index(drop=True);ids=a.Sample.to_numpy(int);G=a.StationNumber.to_numpy(int);groups=sorted(set(G));assert len(a)==43 and 24 not in ids
    alt=r6.read('Sahab_V34_Amman44_primary.csv');assert hashlib.sha1(b'blob '+str(len(alt)).encode()+b'\0'+alt).hexdigest()=='81881e3d7d4596ea2fd1ce2be7295f9cd366e6d7';alt=pd.read_csv(io.BytesIO(alt)).set_index('sample_id');X0=a[cols].to_numpy();X1=X0.copy();X1[:,:2]=alt.loc[ids,['Fine_LF','Coarse_LF']];X0[:,:2]=np.log10(X0[:,:2]);X1[:,:2]=np.log10(X1[:,:2]);Y=np.log10(a[[m+'_mgkg' for m in MET]].to_numpy())
    def splits(pool):
        for aa,bb in itertools.combinations(sorted(set(G[pool])),2):
            mask=np.isin(G[pool],[aa,bb]);yield (aa,bb),pool[~mask],pool[mask]
    geo=[];ixs={};plans=[]
    def reg(tr,te):
        k=(tuple(tr),tuple(te));
        if k not in ixs:ixs[k]=len(geo);geo.append((tr,te))
        return ixs[k]
    for deleted in [0]+groups:
        pool=np.flatnonzero(G!=deleted) if deleted else np.arange(len(ids))
        for (aa,bb),tr,te in splits(pool):plans.append((deleted,f'{aa}|{bb}',[reg(t,u) for _,t,u in splits(tr)],reg(tr,te)))
    blocks=collections.defaultdict(list)
    for j,(tr,te) in enumerate(geo):blocks[tuple(te),len(tr)].append(j)
    ns=sorted({len(geo[o][1]) for _,_,_,o in plans});points=sorted({F(1,5),F(1,2),F(1,4)}|{F(j,n) for n in ns for j in range(n+1) if F(1,5)<=F(j,n)<=F(1,2)})
    alphas=[];seen=set()
    for x in points:
        v=tuple(ceil_frac(x,n) for n in ns)
        if v not in seen:alphas.append(x);seen.add(v)
    assert len(alphas)==28;qi=alphas.index(F(1,4));D=86400;allrows=[];summ=[];tiecells=[]
    N=len(geo);assert N==4185
    for source,Xbase in [('reconstructed',X0),('alternate',X1)]:
      for treatment in ['raw','nonnegative','deadband1','deadband2']:
        X=Xbase.copy()
        if treatment=='nonnegative':X[:,2:]=np.maximum(X[:,2:],0)
        if treatment.startswith('deadband'):X[:,2:]=np.where(X[:,2:]>=int(treatment[-1]),X[:,2:],0)
        # integer scaled exact budget metrics for 2 conventions, 8 candidate models + 2 direct
        V=np.empty((N,2,10,28,2),np.int64);MAE=np.empty((N,8));Qre=np.empty((N,2,10,8));Ntest=np.empty(N,int);Htest=np.empty(N,int)
        for (tekey,ntr),ii in blocks.items():
            te=np.array(tekey);tr=np.stack([geo[j][0] for j in ii]);ii=np.array(ii);n=len(te);h=math.ceil(n/4);ks=np.array([ceil_frac(al,n) for al in alphas])-1;tid=ids[te];gg=G[te];chem=Y[te];tar=np.zeros((n,8),int)
            for m in range(8):tar[order(chem[:,m],tid)[:h],m]=1
            scale=math.lcm(*[int((gg==g).sum()) for g in np.unique(gg)]);W=np.empty_like(tar);weight=np.zeros(n)
            for g in np.unique(gg):mask=gg==g;W[mask]=tar[mask].sum(0)*(scale//int(mask.sum()));weight[mask]=1/(len(np.unique(gg))*mask.sum())
            E=tar*scale-W;d=8*h*scale;assert D%d==0;Ntest[ii]=n;Htest[ii]=h
            for j,fs in enumerate(FEAT.values()):
                xx=X[tr][...,fs];mu=xx.mean(1,keepdims=True);sd=xx.std(1,keepdims=True);sd[sd<1e-12]=1.;A=np.concatenate([np.ones((len(ii),ntr,1)),(xx-mu)/sd],axis=2);B=np.concatenate([np.ones((len(ii),n,1)),(X[te][:,fs][None,:,:]-mu)/sd],axis=2);Q,R=np.linalg.qr(A,mode='reduced');coef=np.linalg.solve(R,np.swapaxes(Q,1,2)@Y[tr]);pred=B@coef
                svd=B[0]@np.linalg.lstsq(A[0],Y[tr[0]],rcond=None)[0];assert np.max(abs(pred[0]-svd))<1e-10;q['SVD_prediction_cells']+=svd.size;q['fits']+=len(ii)
                rr=2*(pred[:,:,None,:]>pred[:,None,:,:]).sum(2)+(pred[:,:,None,:]==pred[:,None,:,:]).sum(2)
                for u,z in enumerate([(rr/(2*n)).mean(2),rr.sum(2)]):
                    _,o=masks(z,h,tid);c=np.cumsum(tar[o],axis=1);e=np.cumsum(E[o],axis=1);V[ii,u,j,:,0]=c[:,ks,:].sum(2)*(D//(8*h));V[ii,u,j,:,1]=e[:,ks,:].sum(2)*(D//d);Qre[ii,u,j]=c[:,h-1,:]/h
                MAE[ii,j]=np.sum(abs(pred-chem[None,:,:])*weight[None,:,None],axis=1).mean(1)
            for j in range(2):
                o=order(X[te,j],tid);c=np.cumsum(tar[o],axis=0);e=np.cumsum(E[o],axis=0)
                for u in range(2):V[ii,u,8+j,:,0]=c[ks].sum(1)*(D//(8*h));V[ii,u,8+j,:,1]=e[ks].sum(1)*(D//d);Qre[ii,u,8+j]=c[h-1]/h
        prefix=f'results/outer_ledgers/{source}_no_Cd_{treatment}_common.csv.gz';arch=read(r90,prefix).set_index(['deleted','batch','objective','policy']).to_dict('index')
        vals=collections.defaultdict(list)
        for deleted,batch,inn,o in plans:
            inn=np.array(inn);di=int((V[inn,0,9,qi,0]-V[inn,0,8,qi,0]).mean()/D>TOL)
            for obj in OBJ:
                choices=[]
                for u in range(2):
                    # R90 historical means: mean over metals and batches for recall; MAE mean over batch and metals.
                    rec=Qre[inn,u,:8].mean((0,2));mae=MAE[inn].mean(0);ch=[choose(rec,mae,menu,obj) for menu in MEN]+[8,9,8+di];choices.append(ch);vals[deleted,obj,u].append(V[o,u,ch]);
                    for pi,(p,j) in enumerate(zip(POL,ch)):
                        rr=V[o,u,j,qi,0]/D;ee=V[o,u,j,qi,1]/D;name=NAMES[j] if j<8 else ['F','C'][j-8]
                        if u==0:
                            r=arch[deleted,batch,obj,p];assert r['chosen']==name and abs(rr-r['macro_recall'])<TOL and abs(ee-r['macro_excess'])<TOL,('parity',source,treatment,deleted,batch,obj,p,r['chosen'],name,rr,r['macro_recall']);assert max(abs(Qre[o,u,j]-np.array([r[m+'_recall'] for m in MET])))<TOL;q['historic_quarter_fields']+=11
                        allrows.append(dict(source=source,treatment=treatment,deleted=deleted,batch=batch,objective=obj,convention=['float','integer'][u],policy=p,chosen=name,macro_recall=rr,macro_excess=ee,**{m+'_recall':Qre[o,u,j,mi] for mi,m in enumerate(MET)}))
                q['reselected_policy_changes']+=sum(x!=y for x,y in zip(*choices));q['paired_policies']+=8
        for (deleted,obj,u),v in vals.items():
            v=np.stack(v) # B, policy,A, metric
            for label,idx,comp in [('frequency',1,[0,5,6,7]),('expanded',4,[0,1,5,6,7])]:
                margins=np.concatenate([v[:,idx,:,1,None]]+[v[:,idx,:,:]-v[:,c,:,:] for c in comp],axis=2);eq=margins.sum(0);pos=np.maximum(margins,0).sum(0);neg=-np.minimum(margins,0).sum(0)
                for ai,alpha in enumerate(alphas):summ.append(dict(source=source,treatment=treatment,deleted=deleted,objective=obj,convention=['float','integer'][u],comparison=label,alpha=str(alpha),quarter=int(ai==qi),equal=int((eq[ai]>0).all()),ratio_1p5=int((2*pos[ai]-3*neg[ai]>0).all()),ratio_2=int((pos[ai]-2*neg[ai]>0).all())))
        print(source,treatment,'exact rank reselect done',flush=True)
    df=pd.DataFrame(allrows);df.to_csv(out/'rank_reselect_quarter.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    ss=pd.DataFrame(summ);ss.to_csv(out/'rank_reselect_budget_cases.csv',index=False);cols=['equal','ratio_1p5','ratio_2'];rows=[]
    for (obj,u,comp),g in ss.query('deleted!=0').groupby(['objective','convention','comparison']):
        for scope,z in [('quarter',g.query('quarter==1')),('full',g)]:rows.append(dict(objective=obj,convention=u,comparison=comp,scope=scope,cases=len(z),**{c:int(z[c].sum()) for c in cols},all_case_vectors=int((z.groupby('alpha').equal.sum()==80).sum())))
    pd.DataFrame(rows).to_csv(out/'rank_reselect_summary.csv',index=False)
    qq=df.query("source=='reconstructed' and treatment=='raw' and deleted==0").groupby(['objective','convention','policy'])[['macro_recall','macro_excess']].mean().reset_index();qq.to_csv(out/'rank_reselect_central.csv',index=False)
    (out/'QA_rank_reselect.json').write_text(json.dumps(dict(q,status='PASS',geometry=N,rows=len(df),budget_rows=len(ss)),indent=2,sort_keys=True)+'\n');print((out/'QA_rank_reselect.json').read_text())
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--r44',type=P,required=True);p.add_argument('--r90',type=P,required=True);p.add_argument('--out',type=P,required=True);a=p.parse_args();execute(a.r44,a.r90,a.out)
