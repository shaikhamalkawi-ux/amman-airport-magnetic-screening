# Extended reproducibility audits and aggregate plotting inputs

Companion to the current study, **Evaluating Additional Magnetic Measurements for Soil-Metal Screening: Exact Paired Bounds on Chemical Assay Savings**. This supplement to the existing public code/data repository exposes the later computational checks and aggregate outputs without publishing the author-review manuscript, protected input archives, third-party datasets, or private editorial records. The historical release and the previous public refit and HTML applications remain unchanged. Cite this repository's commit, the underlying campaign publications and original data providers. No journal acceptance or field deployment is asserted.

## What is executable

| Component | Provenance and scope |
|---|---|
| `finite_boundary_oracle.py` | Exact archived R109 code: 40,555 finite computational checks, including tied target membership, paired depth states, assay release sizes, weights, and cost boundary conditions. The 45 recorded batch sizes are used only in the budget-vector enumeration. |
| `shared_tie_oracle.py` | Synthetic-only extraction of R106: 2,719 checks including global tie-order consistency. Original test body preserved; private continuity audit removed. |
| `audit_source_order.py` | Exact R102 code: compares the public reconstructed Amman source table with the archived published chemistry table, using two PDF text readers and exact finite tie-family membership. The script requires the exact original article PDF; it is not distributed here. Only aggregate references are included. |
| `reference/r92_*.csv` | Archived aggregate budget vectors, weight sensitivity and common-list rank comparisons for the restricted primary panel. These are frozen references, not new refits. |
| `plots/` | Exact R111-EP1 plotting script and four author-derived aggregate inputs. Regenerates the three results plots; no manuscript figure PDFs or raw external measurements are supplied. The workload CSV is identical to the already-public R94 aggregate reference, preserved here for portable plotting. |
| `controlled_replay/` | Archived R78 and R103 code, redacted input manifest and the aggregate R103 replay record. The input archives are not included and this is not an independently runnable full-public replay. |

Run the two finite oracles and check the extension's manifest from the repository root:

```sh
python research_tools/extended_audits/verify_public_extension.py
```

For aggregate plot generation (Python 3.13 was used in the release check):

```sh
python -m pip install numpy==2.3.5 matplotlib==3.10.8
python research_tools/extended_audits/verify_public_extension.py --plots
```

The verifier uses temporary directories and never overwrites reference outputs. To save the three plot PDFs, copy the `plots` directory to a working location, create a `figures` subdirectory and run `python regenerate_review_figures.py` there. `plots/figure_inputs/PROVENANCE.json` identifies the exact input artifacts and locked counts.

### Source-order audit (additional lawful input required)

Obtain the published Amman campaign article via its DOI [10.47011/19.2.8](https://doi.org/10.47011/19.2.8). The audit requires the exact archived PDF SHA-256 `bc9dec6f646f4a30a345a6fccf1e27fbf09d57d933b8c9636b4d4edd34903e94`, the existing public master CSV SHA-256 `e1804049d7e2819e8b1228eb55db81524caaa18cb6d4745000c20d3ce609d105`, Poppler `pdftotext` and PyMuPDF. A different publisher PDF representation may fail the identity check; do not bypass it or substitute extracted values.

```sh
python -m pip install PyMuPDF==1.26.7
python research_tools/extended_audits/verify_public_extension.py --article /path/to/original_article.pdf
```

This checks the three public aggregate reference files. The detailed sample-pair and batch-membership records produced by the original script are kept in the temporary directory and are not distributed. No concentrations are corrected or chosen as truth. The eight retained metals have zero strict reversals in 7,224 admitted within-metal pair comparisons; Cd has 156 reversals in 903. The latter remains unresolved; the original public workbook is preserved as recorded. Repeated comparisons are dependent and are not independent field observations.

### Controlled replay

The manifest identifies exact input files by name and hash, without private Drive links. With lawful access to all original archives, execute `python research_tools/extended_audits/controlled_replay/verify_replay.py --inputs /path/to/controlled-inputs --report /path/to/report.json` using the original numerical dependencies. The R78 audit can also run against the original transfer using `python research_tools/extended_audits/controlled_replay/r78_audit.py /path/to/transfer.zip /path/to/working-results`; then run `r78_stronger_gate.py` with that results directory. Keep generated sample-level ledgers private. The archived R103 report records 6/6 and 8/8 byte matches for its R94 and R78 replays, respectively; it is not a full historical public replay. Third-party data rights and lawful reviewer access are separate requirements.

## Decision scope

The primary analysis uses 43 admitted Amman specimens and eight metals. Al-Karak is a separate historical protocol. The R94 common-list workload ledger contains 576 dependent comparisons: 375 have positive released-assay depth differences; none satisfies both positive savings and nonnegative mean recovery change for every metal at the original quota. The earlier public-input refit independently covers 288 of those 576 aggregate rows. The exact paired bounds condition on fixed priority lists and admissible chemical target memberships. Overlapping-batch outer bounds need not be attainable; a common coherent source and tie refinement can narrow them. Mathematical tests are not a proof of measurement accuracy, prospective stopping, monetary savings or environmental safety. The unpublished exploratory uncertainty, external chemistry-only, solver and workflow-simulation branches remain separate from the admitted manuscript evidence. No restricted materials are copied into this release.

## Provenance and licenses

`PROVENANCE.json` records the exact archived input members and the synthetic-only adaptation. `SHA256SUMS.txt` covers this extension independently of the historical manifests. The existing [repository license policy](../../LICENSING.md) applies: MIT for original code, CC BY 4.0 for author-owned aggregate data and documentation, and unchanged third-party rights. This is a code/reproducibility update, not a new scientific baseline.
