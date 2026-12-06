#!/usr/bin/env python3
"""R94: reconstruct frozen R92 outer selections; exact common-list workload."""
import argparse,collections,hashlib,io,itertools,json,math,zipfile
from pathlib import Path
from fractions import Fraction as F
import numpy as np
import pandas as pd
H=lambda x:hashlib.sha256(x).hexdigest()
R44SHA='f3ca100177a220faaa722650526bc89a5f9e9a4d7960aa3d373e5f24fc209c9a'
R92SHA='eae54fce1e5e5f5671213efc344a636d2cea461691448a3ad8ae6d8a6abeee39'
MET=['Fe','Zn','Cu','Cr','Co','Ni','Mn','Pb'];FEAT=dict(zip(['F','C','Fv','Cv','FC','FCvF','FCvC','FCvB'],[[0],[1],[0,2],[1,3],[0,1],[0,1,2],[0,1,3],[0,1,2,3]]));PAIRS=[('M00','M10'),('M00','Mplus'),('M10','Mplus')];TH=[F(1,2),F(3,4),F(9,10)];REL=[1,2,4,8]
def archive(p,h):
 assert H(p.read_bytes())==h; z=zipfile.ZipFile(p);assert z.testzip() is None;return z

def run(r44p,r92p,out):
 out.mkdir(parents=True,exist_ok=True);qa=collections.Counter();r44=archive(r44p,R44SHA);r92=archive(r92p,R92SHA)
 for line in r92.read('SHA256SUMS.txt').decode().splitlines():
  h,p=line.split(maxsplit=1);assert H(r92.read(p.lstrip('*')))==h;qa['R92_manifest']+=1
 r6=r44
 for p in ['02_Parent_Evidence/R9_Controlled_Research_Audit.zip','R8_Controlled_Research_Audit.zip','R7_Controlled_Research_Audit.zip','R6_Controlled_Research_Audit.zip']:
  r6=zipfile.ZipFile(io.BytesIO(r6.read(p)));assert r6.testzip() is None
 b=r6.read('locked_R5/baseline/amman/Source_Reconstructed_Master_44.csv');assert H(b)=='e1804049d7e2819e8b1228eb55db81524caaa18cb6d4745000c20d3ce609d105'
 c=['Fine_LF_reconstructed','Coarse_LF_reconstructed','Fine_FD_pct','Coarse_FD_pct'];a=pd.read_csv(io.BytesIO(b)).dropna(subset=c).sort_values('Sample').reset_index(drop=True);ids=a.Sample.to_numpy(int);G=a.StationNumber.to_numpy(int);assert len(a)==43 and 24 not in ids and len(set(G))==10
 alt=r6.read('Sahab_V34_Amman44_primary.csv');assert hashlib.sha1(b'blob '+str(len(alt)).encode()+b'\0'+alt).hexdigest()=='81881e3d7d4596ea2fd1ce2be7295f9cd366e6d7';alt=pd.read_csv(io.BytesIO(alt)).set_index('sample_id');X0=a[c].to_numpy();X1=X0.copy();X1[:,:2]=alt.loc[ids,['Fine_LF','Coarse_LF']];X0[:,:2]=np.log10(X0[:,:2]);X1[:,:2]=np.log10(X1[:,:2]);Y=np.log10(a[[m+'_mgkg' for m in MET]].to_numpy());assert np.isfinite(Y).all()
 archiveq=pd.read_csv(io.BytesIO(r92.read('results/rank_reselect_quarter.csv.gz')),compression='gzip');archiveq=archiveq.query("deleted==0 and convention=='integer' and policy in ['M00','M10','Mplus']").set_index(['source','treatment','batch','objective','policy']);assert archiveq.index.is_unique and len(archiveq)==2160
 rows=[];depths=[];maxerr=0.
 for src,xx in [('reconstructed',X0),('alternate',X1)]:
  for treat in ['raw','nonnegative','deadband1','deadband2']:
   X=xx.copy()
   if treat=='nonnegative':X[:,2:]=np.maximum(X[:,2:],0)
   if treat.startswith('deadband'):X[:,2:]=np.where(X[:,2:]>=int(treat[-1]),X[:,2:],0)
   for ga,gb in itertools.combinations(sorted(set(G)),2):
    batch=f'{ga}|{gb}';te=np.flatnonzero(np.isin(G,[ga,gb]));tr=np.flatnonzero(~np.isin(G,[ga,gb]));n=len(te);h=(n+3)//4;tid=ids[te];chem=Y[te];g=G[te];tar=np.zeros((n,8),int)
    for m in range(8):
     assert len(set(chem[:,m]))==n,('target ties',batch,m);tar[np.lexsort((tid,-chem[:,m]))[:h],m]=1;qa['unique_targets']+=1
    cache={}
    def get(name):
     nonlocal maxerr
     if name in cache:return cache[name]
     cols=FEAT[name];z=X[tr][:,cols];mu=z.mean(0);sd=z.std(0);sd[sd<1e-12]=1;A=np.c_[np.ones(len(tr)),(z-mu)/sd];B=np.c_[np.ones(n),(X[te][:,cols]-mu)/sd];Q,R=np.linalg.qr(A,mode='reduced');p=B@np.linalg.solve(R,Q.T@Y[tr]);p2=B@np.linalg.lstsq(A,Y[tr],rcond=None)[0];maxerr=max(maxerr,float(np.max(abs(p-p2))));assert np.max(abs(p-p2))<1e-10
     def rank(pred):return (2*(pred[:,None,:]>pred[None,:,:]).sum(1)+(pred[:,None,:]==pred[None,:,:]).sum(1)).sum(1)
     o=np.lexsort((tid,-rank(p)));o2=np.lexsort((tid,-rank(p2)));assert np.array_equal(o,o2),('QR/SVD order',src,treat,batch,name)
     # independent pairwise rank sum vs ordinal average rank formula
     from scipy.stats import rankdata
     rr=np.rint(2*rankdata(p,axis=0,method='average')-1).astype(int).sum(1);assert np.array_equal(rr,rank(p));qa['fit_order_checks']+=1;qa['prediction_cells']+=p.size;cache[name]=o;return o
    for obj in ['REC','MAE']:
     for pol in ['M00','M10','Mplus']:
      ar=archiveq.loc[src,treat,batch,obj,pol];name=ar.chosen;o=get(name);ss=o[:h];rc=tuple(F(int(v),h) for v in tar[ss].sum(0));match=[]
      for m in range(8):
       match.append(sum((F(int((g[ss]==gg).sum())*int(tar[g==gg,m].sum()),int((g==gg).sum())*h) for gg in [ga,gb]),F(0)))
      exc=sum((x-y for x,y in zip(rc,match)),F(0))/8
      assert abs(float(sum(rc,F(0))/8)-ar.macro_recall)<1e-12 and abs(float(exc)-ar.macro_excess)<1e-12
      assert all(abs(float(rc[m])-ar[MET[m]+'_recall'])<1e-12 for m in range(8));qa['quarter_fields']+=10
      info=dict(source=src,treatment=treat,batch=batch,objective=obj,policy=pol,chosen=name,n=n,h=h);rows.append(dict(**info,order='|'.join(map(str,tid[o])),**{m+'_recall':str(x) for m,x in zip(MET,rc)},macro_recall=str(sum(rc,F(0))/8),macro_excess=str(exc)))
      for t in TH:
       q=math.ceil(t*h);# exact kth occurrence per metal
       d=max(int(np.flatnonzero(tar[o,m])[q-1])+1 for m in range(8));cum=np.cumsum(tar[o],axis=0);d2=int(np.flatnonzero((cum>=q).all(1))[0])+1;assert d==d2;qa['independent_depth']+=1
       for ell in REL:
        k=min(n,ell*((d+ell-1)//ell));assert (cum[k-1]>=q).all();assert k==min(v for v in [*range(ell,n,ell),n] if (cum[v-1]>=q).all());qa['release_checks']+=1;depths.append(dict(**info,recovery=str(t),release=ell,depth=d,released=k))
 R=pd.DataFrame(rows);D=pd.DataFrame(depths);assert len(R)==2160 and len(D)==25920
 summary=[];bpair=[]
 for (src,trt,obj),r in R.groupby(['source','treatment','objective'],sort=True):
  dep=D[(D.source==src)&(D.treatment==trt)&(D.objective==obj)]
  for p0,p1 in PAIRS:
   a0=r[r.policy==p0].set_index('batch');a1=r[r.policy==p1].set_index('batch');assert len(a0)==45 and a0.index.equals(a1.index)
   delta={m:sum((F(y)-F(x) for x,y in zip(a0[m+'_recall'],a1[m+'_recall'])),F(0))/45 for m in MET};worst=min(delta.values());macro=sum(delta.values(),F(0))/8
   for t in TH:
    for ell in REL:
     z=dep[(dep.recovery==str(t))&(dep.release==ell)];d0=z[z.policy==p0].set_index('batch');d1=z[z.policy==p1].set_index('batch');assert len(d0)==45 and d0.index.equals(d1.index);sv=d0.released-d1.released;saving=int(sv.sum());gate=int(worst>=0 and saving>0)
     info=dict(source=src,treatment=trt,objective=obj,base=p0,added=p1,recovery=str(t),release=ell)
     summary.append(dict(**info,batches=45,base_released=int(d0.released.sum()),added_released=int(d1.released.sum()),saving=saving,macro_delta=str(macro),worst_metal_delta=str(worst),**{m+'_delta':str(v) for m,v in delta.items()},gate=gate))
     for ba,v in sv.items():bpair.append(dict(**info,batch=ba,saving=int(v)))
 S=pd.DataFrame(summary);assert len(S)==576 and len(bpair)==25920
 for name,df in [('orders_PRIVATE',R),('depths_PRIVATE',D),('paired_batch_PRIVATE',pd.DataFrame(bpair)),('summary',S)]:df.to_csv(out/(name+'.csv'),index=False)
 G4=S.groupby(['source','treatment','objective','base','added','recovery']).agg(min_saving=('saving','min'),max_saving=('saving','max'),all_release_gate=('gate','min'),passing_release_cells=('gate','sum')).reset_index();G4.to_csv(out/'all_release_summary.csv',index=False)
 qa.update({'archive_quarter_orders':len(R),'aggregate_cells':len(S),'all_release_cells':len(G4),'gate_pass':int(S.gate.sum()),'all_release_pass':int(G4.all_release_gate.sum())});(out/'QA.json').write_text(json.dumps(dict(status='PASS',max_prediction_error=maxerr,checks=dict(qa)),sort_keys=True,indent=2)+'\n');print((out/'QA.json').read_text());print(S.query("source=='reconstructed' and treatment=='raw' and objective=='REC' and recovery=='3/4'")[["base","added","release","saving","worst_metal_delta","gate"]].to_string(index=False));print(G4[G4.all_release_gate==1].to_string(index=False))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--r44',type=Path,required=True);p.add_argument('--r92',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();run(a.r44,a.r92,a.out)
