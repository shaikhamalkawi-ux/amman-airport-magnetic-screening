# Research companion: exact target and assay bounds

This author-review companion supports *Evaluating Additional Magnetic Measurements for Soil-Metal Screening: Exact Paired Bounds on Chemical Assay Savings*. It is a code/data release, not a journal publication or acceptance. The public scope extends the original historical reproduction release without replacing its frozen inputs or algorithms.

## Reproduce actual public-data results

From the repository root (Python 3.11+ with NumPy):

```sh
python -m pip install numpy
python research_tools/reproduce_amman.py
```

`reproduce_amman.py` checks the original, already-public reconstructed Amman source table (SHA-256 `e1804049d7e2819e8b1228eb55db81524caaa18cb6d4745000c20d3ce609d105`), admits the same 43 paired specimens, uses eight non-Cd targets, 45 overlapping held-out two-number-block pairs, eight candidate OLS configurations, the REC/MAE training-only selector and exact integer midrank aggregation. It refits the reconstructed LF representation under four contrast treatments and checks all **288 aggregate workload rows** against `r94_reconstructed_reference.csv`. The 1,080 selected outer policies, not independent field samples, use three measurement-access menus. Reference rows use rational strings for exact recall changes. The script writes a new `public_refit_results.csv` outside the reference file. The reproduced subset has 0/288 joint passes. These are retrospective computational comparisons, not measurements of monetary savings.

`r94_aggregate_reference.csv` records all 576 R94 aggregate workload rows, including the alternate LF representation. The full table is provided for traceability; only the 288 reconstructed-source rows have a self-contained public-input refit in this companion. `r91_depth_summary.csv` and `r91_recall_summary.csv` provide source-coherent finite-family aggregate bounds without sample-level witness data. `r91_full_cohort_target_counts.csv` contains counts only. These are author-owned derived results, not new independent observations. `controlled_replay/` holds selected archived research scripts whose protected input archives are **not** distributed here; the scripts cannot independently establish a complete public replay. The full controlled replay and external third-party sample-level evidence remain subject to lawful reviewer access and source rights.

## Interactive demonstrations

**Current certificate v2.1:** [Open directly](https://shaikhamalkawi-ux.github.io/amman-airport-magnetic-screening/target-certification/) · [Download standalone HTML](../docs/target-certification/index.html) · [Excel example workbook](../docs/target-certification/SoilMag_Example.xlsx). The new single-workbook XLSX input, exact common-weight thresholds, hypothetical cost cap and source-order diagnostics use the same fixed-order certificate. The expanded input limits are eight metals and 45 batches, subject to the same fail-closed exact-search limits. See the [v2.1 user guide](../docs/target-certification/README.md) and [later public proof/source audits](extended_audits/README.md). The historical v2.0 description below is retained for provenance; it describes the previous version's interface and capacity.

- [Target & Assay Certificate source](../docs/target-certification/index.html): download the self-contained HTML using GitHub's download control and open it in a modern browser. Its built-in example is synthetic. No installation or server is required. The default example has 8 specimens, 2 metals, 2 complete reference representations, and 3 overlapping batches. At 25% target and budget, 75% recovery and release size 1, the independent-batch saving envelope is [-2,1]; the globally coherent interval is [-1,0]. These numbers are illustrative, not study results.
- [SoilMag Select v1.1 source](../docs/soilmag-select/index.html): the previously released measurement-menu companion. Its prior scope and license notices remain unchanged.
- **Open the public HTML applications:** [Target & Assay Certificate](https://shaikhamalkawi-ux.github.io/amman-airport-magnetic-screening/target-certification/) and [SoilMag Select](https://shaikhamalkawi-ux.github.io/amman-airport-magnetic-screening/soilmag-select/). GitHub Pages is enabled and the [deployment of the companion](https://github.com/shaikhamalkawi-ux/amman-airport-magnetic-screening/actions/runs/47640635770) succeeded on 6 December 2026; the author confirmed the public links open. The downloadable HTML files remain available independently of hosting. The HTML/JavaScript applications are the primary user interfaces; Python is for scientific reproduction and independent tests only.

The v2.0 certificate accepts complete chemistry by source and metal, with two fixed screening orders per batch. It requires a single source across batches and metals; for each source/metal, a consistent tie refinement across overlapping batches exists exactly when the induced selected-before-unselected graph on cutoff ties is acyclic. It enumerates distinct source-labelled target-set signatures, not all strict rankings, and computes paired workload endpoints and equal-batch recall changes with exact integer/rational arithmetic. The fixed-order app does not reproduce all source-dependent refits in the research archive. Its limits are 8 sources, 4 metals, 12 batches, 40 specimens per batch, 80 distinct specimens, 50,000 exact worlds, 250,000 search nodes, 100,000 target-family entries, 200,000 local joint assignments and 2,000,000 tie edges before allocation. Its bounded browser worker fails closed on timeout, cancellation or exceeded limits. No sampling replaces exact enumeration. Data entered in the app stay in the browser. The output is not a hazard classification, instrument validation, confidence interval or prospective stopping guarantee.

### Check the application

Requires Python standard library and Node.js (18+):

```sh
python research_tools/test_certificate.py
```

The independent oracle enumerates all globally consistent full tie refinements for 101 synthetic small instances and compares the exact and relaxed bounds, target memberships, coherent world counts and joint gates. The v2.0 extension independently checks absolute depth/recall ranges, batch/source extrema and 202 endpoint witnesses; nine invalid or excessive inputs must fail closed. The browser interface adds CSV import templates, exact one-factor sensitivity, JSON/CSV exports and printable reports. Thirteen local Chromium document checks cover those functions and mobile overflow. Hosted access of the preceding version was confirmed by the author after successful deployment; a separate hosted-browser functional test is not claimed. See [application guide](../docs/target-certification/README.md).

### Scope, citations and rights

Read the repository's existing `LICENSING.md` and `PUBLIC_RELEASE_POLICY.md`. New original software is MIT; new author-owned aggregate data and documentation are CC BY 4.0. Third-party files keep their own rights. Existing study data are referenced at their pinned public revision, not copied or changed. The unresolved Cd source discrepancy remains disclosed: the earlier public workbook is preserved as recorded and is not a certified corrected chemical reference. This companion does not authorize redistribution of original private theses, external datasets, reviewer correspondence, or protected raw archives. Cite the repository commit and the existing campaign-source citations. Do not present the historical original data as a corrected Cd record or the software example as an observed experiment.

`SHA256SUMS.txt` in this directory covers the new companion files by path from the repository root. The original repository checksum manifest is historical and does not describe later README or companion changes.
