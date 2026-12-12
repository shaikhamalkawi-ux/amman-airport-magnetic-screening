#!/usr/bin/env python3
"""Declared post-result stronger sensitivity; no new fitting, ranking or targets."""
import csv,sys
from pathlib import Path
from collections import defaultdict
from fractions import Fraction as F
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'results'
c=list(csv.DictReader((p/'joint_decision_caps.csv').open()));d=list(csv.DictReader((p/'paired_recall_PRIVATE.csv').open()));k=('source','scenario','grouping','hold','baseline','policy');groups=defaultdict(list)
for r in d:groups[tuple(r[x] for x in k)].append(r)
checks=[]
for r in c:
 v=groups[tuple(r[x] for x in k)];q=[x for x in v if x['budget']=='quarter'];mn=min(F(x['paired_min']) for x in q);mn2=min(F(x['paired_min']) for x in v)
 checks.append(dict(**{x:r[x] for x in k},extra=r['extra'],mean_gate=r['strict_joint_gate'],quarter_all_batches_min=str(mn),both_quotas_all_batches_min=str(mn2),stronger_gate=int(r['strict_joint_gate']=='1' and mn>=0),both_quota_gate=int(r['strict_joint_gate']=='1' and mn2>=0)))
with (p/'stronger_gate_sensitivity.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(checks[0]),lineterminator='\n');w.writeheader();w.writerows(checks)
