#!/usr/bin/env python3
"""Replay two locked R103 scientific dependencies using lawfully supplied archives. No network, no redistribution, no new fitting/selection beyond original R94 fixed-policy replay."""
import argparse, hashlib, json, os, pathlib, subprocess, sys, tempfile, zipfile
P=pathlib.Path; root=P(__file__).resolve().parent
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def safe_extract(z,d):
 for n in z.namelist():
  target=(d/n).resolve()
  if not target.is_relative_to(d.resolve()):raise ValueError('unsafe archive member')
 z.extractall(d)
def main():
 a=argparse.ArgumentParser();a.add_argument('--inputs',type=P,required=True);a.add_argument('--report',type=P,required=True);args=a.parse_args()
 spec=json.loads((root/'INPUTS.json').read_text());paths={n:(args.inputs/n).resolve() for n in spec['archives']}
 for n,p in paths.items():
  assert H(p)==spec['archives'][n]['sha256'],n
  with zipfile.ZipFile(p) as z:assert z.testzip() is None,n
 env=os.environ.copy();env['OPENBLAS_NUM_THREADS']='1';env['OMP_NUM_THREADS']='1'
 with tempfile.TemporaryDirectory() as tmp:
  d=P(tmp);t=paths['Gharram_Current_NewChat_Transfer_20261209.zip'];r44=paths['Gharram_R44_Integrated_AuthorReview_PRIVATE.zip'];r77=paths['Gharram_R77_NewChat_Transfer_PRIVATE.zip'];r78=paths['Gharram_R78_PairedDecisionAudit_PRIVATE.zip']
  with zipfile.ZipFile(t) as z:
   for n,h in spec['nested_in_transfer'].items():
    p=d/n;p.write_bytes(z.read(n));assert H(p)==h,n
  r94=d/'r94';r94.mkdir();r78d=d/'r78';r78d.mkdir();results=d/'r94_results'
  with zipfile.ZipFile(d/'Gharram_R94_ExactRankWorkloadClosure_AUTHOR_REVIEW_PRIVATE.zip') as z:assert z.testzip() is None;safe_extract(z,r94)
  with zipfile.ZipFile(r78) as z:safe_extract(z,r78d)
  commands=[[sys.executable,str(r94/'analysis/reproduce.py'),'--r44',str(r44),'--r92',str(d/'35a_R92_CadmiumIndependentScientificCore_RESEARCH_ONLY.zip'),'--out',str(results)],[sys.executable,str(r78d/'verify_release.py'),str(r77)]]
  logs=[]
  for cmd in commands:
   p=subprocess.run(cmd,env=env,capture_output=True,text=True,check=True);logs.append(p.stdout+p.stderr)
  ref=r94/'analysis/results';assert {p.name for p in ref.iterdir()}=={p.name for p in results.iterdir()}
  match={p.name:H(p)==H(results/p.name) for p in ref.iterdir()};assert all(match.values()) and len(match)==6
  assert 'PASS: all result files match' in logs[1]
  qa94=json.loads((results/'QA.json').read_text());qa78=json.loads((r78d/'results/QA.json').read_text());assert qa94['checks']['aggregate_cells']==576 and qa94['checks']['gate_pass']==0
  report={'status':'PASS','archive_count':len(paths),'nested_archive_count':len(spec['nested_in_transfer']),'R94':qa94,'R94_result_byte_matches':match,'R78_result_byte_matches':len(list((r78d/'results').iterdir())),'R78':qa78,'scope':'R94 frozen-selection workload replay and R78 shared-target fixed-order audit only; not a complete historical refit or new empirical experiment','python':sys.version}
  args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_text(json.dumps(report,indent=2)+'\n')
  print(json.dumps(report,indent=2))
if __name__=='__main__':main()
