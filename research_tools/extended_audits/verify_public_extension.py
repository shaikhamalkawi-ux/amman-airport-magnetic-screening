#!/usr/bin/env python3
"""Verify this public extension without modifying archived inputs or reference files."""
import argparse, hashlib, json, shutil, subprocess, sys, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def run(*args):
    subprocess.run([sys.executable,*map(str,args)],check=True,capture_output=True,text=True)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--plots',action='store_true',help='Regenerate three aggregate figures in a temporary directory; requires NumPy and Matplotlib.')
    p.add_argument('--article',type=Path,help='Optional lawfully obtained exact version-of-record PDF for the source-order audit.')
    p.add_argument('--source',type=Path,default=ROOT.parents[1]/'endpoint_extension'/'Source_Reconstructed_Master_44.csv')
    a=p.parse_args()
    for line in (ROOT/'SHA256SUMS.txt').read_text().splitlines():
        h,n=line.split('  ',1);f=(ROOT/n).resolve();assert f.is_relative_to(ROOT) and H(f)==h,n
    report={'manifest':'PASS'}
    with tempfile.TemporaryDirectory() as t:
        tmp=Path(t)
        for script,ref in [('finite_boundary_oracle.py','finite_boundary.json'),('shared_tie_oracle.py','shared_tie.json')]:
            out=tmp/ref;run(ROOT/script,out);v=json.loads(out.read_text());assert v==json.loads((ROOT/'reference'/ref).read_text()),ref
            report[script]=v['sum_checks']
        if a.article:
            out=tmp/'source_order';run(ROOT/'audit_source_order.py','--source',a.source.resolve(),'--article',a.article.resolve(),'--out',out)
            for f,r in [('QA.json','source_order_QA.json'),('per_metal_summary.csv','source_order_per_metal.csv'),('budget_vectors.csv','source_order_budget_vectors.csv')]:
                assert (out/f).read_bytes()==(ROOT/'reference'/r).read_bytes(),f
            report['source_order']='3/3 public aggregate reference files match; case-level outputs remain temporary'
        if a.plots:
            work=tmp/'plots';shutil.copytree(ROOT/'plots',work);(work/'figures').mkdir();run(work/'regenerate_review_figures.py')
            expected={'Fig03_decision_and_robustness.pdf','Fig05_common_list.pdf','Fig05_local_joint_workload.pdf'}
            files={f.name for f in (work/'figures').glob('*.pdf')};assert files==expected,files
            assert all((work/'figures'/n).read_bytes().startswith(b'%PDF-') for n in expected)
            report['aggregate_figures']='3/3 generated from exact archived inputs (not a cross-platform raster-parity assertion)'
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
