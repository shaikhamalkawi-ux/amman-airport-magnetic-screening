# Amman–Airport magnetic screening: V11R3 reproducibility

Research data and software accompanying **When predictive fit and screening utility diverge: choosing frequency or particle size in roadside-soil magnetometry**.

This release makes the original study workbook, the supplied reconstructed analysis table, the endpoint-directed extension code and reference outputs available with explicit execution checks. The scientific results are unchanged. The study contains 44 archived soil samples, 43 complete fine/coarse magnetic pairs and nine measured metals.

Release: `v11r3-reproducibility` (2026-09-26). Archive DOI: [10.5281/zenodo.22973207](https://doi.org/10.5281/zenodo.22973207).

## Contents and checked scope

| Directory | Contents |
|---|---|
| `endpoint_extension/` | Original workbook, hash-locked master CSV, unchanged author scripts, original protocol, reference CSVs and archived presentation artifacts. |
| `data/` | Input for the earlier central public implementation, mapped directly from the master CSV. |
| `code/` | Earlier central implementation, new input-schema adapter and independent context verifier. |
| `verification/` | New independent replay and source-reconstruction utilities, distinguished from historical author code. |
| `results/` | Earlier aggregate reference tables and central-script outputs. |
| `docs/` | Data dictionary, execution reports and exact coverage limits. |

The original workbook SHA-256 is `4ff48393b15d83306e9099efa30e12ee2d797cd57a0b75c44b8f99726380becb`. Its bytes are unchanged, including additional archived laboratory sheets outside the analysis cohort. See [DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md).

The unchanged author extension passed 878 source-to-table checks. All 12 regenerated CSVs matched 21,139 numerical cells within floating-point tolerance; all 462 checked numerical entries in Main Table 4 and Supplement S14–S18 matched at displayed precision. See [REPRODUCTION_REPORT.md](docs/REPRODUCTION_REPORT.md). Selector-score ties use an absolute tolerance of `1e-12`; exact sample-ranking ties use numerical sample ID. Source distances are in metres.

## Run

Python 3.12 was used for release checks. Create and activate a virtual environment, then run from the repository root:

```bash
python -m pip install -r requirements-reproduction.txt
python verification/verify_reproduction.py endpoint_extension --report reproduction_check.json
python code/prepare_analysis_input.py
python code/analyse_public.py
python code/verify_public.py
python code/verify_context_independently.py
```

The first verifier executes the author code in a temporary directory and compares new CSVs with reference files. Running `endpoint_extension/run_all.py` directly replaces outputs beside its inputs; use a working copy if doing so. The central script writes aggregate outputs under `results/`. See [verification/README.md](verification/README.md) for the new workbook reconstruction utility. Its numerically matching output does not replace the hash-locked author master.

## Interpretation and limits

The release verifies the available workflows. The original generators for several older auxiliary analyses and plot/workbook presentation files are not included. New reconstruction and context checks are identified as such. See [RELEASE_SCOPE.md](docs/RELEASE_SCOPE.md) and [CONTEXT_REPRODUCTION.md](docs/CONTEXT_REPRODUCTION.md).

Chemistry was measured once per sample on the analytical portion, not separately in both magnetic fractions. The study concerns retrospective screening/triage within one campaign. Number blocks are a code-derived convention; the 45 outer batches overlap. Reproduction does not establish instrument accuracy, independent geographic validation, causal sources or prospective monetary savings.

The campaign article and 2022 Yarmouk University master's thesis are ordinary scientific sources cited in the accompanying metadata. This data/software deposit does not represent journal publication or acceptance of the new manuscript.

## Licenses and citation

Original software: MIT. Author-owned research data and documentation: CC BY 4.0. Licenses apply to separate components, not as alternatives for all files. Third-party rights remain unchanged. See [LICENSING.md](LICENSING.md) and [CITATION.cff](CITATION.cff).


## Extended research companion: exact target and assay bounds

For the restricted eight-metal author-review study, see [public reproducibility code, aggregate ledgers and scope](research_tools/README.md). The independent public-input refit reproduces 288/288 archived R94 aggregate workload rows from the reconstructed Amman table without cadmium or protected archives. The original workbook remains preserved as recorded; its Cd reporting discrepancy is unresolved and it must not be treated as an adjudicated corrected reference.

**Interactive application:** [Target & Assay Certificate (download HTML)](docs/target-certification/index.html) with an automatically loaded synthetic worked example and an exact finite-source / common-tie certificate. The earlier [SoilMag Select v1.1](docs/soilmag-select/index.html) remains available. Both run locally in a browser after downloading their HTML files. **Open the [public HTML application](https://shaikhamalkawi-ux.github.io/amman-airport-magnetic-screening/target-certification/).** GitHub Pages deployment succeeded on 6 December 2026 ([deployment record](https://github.com/shaikhamalkawi-ux/amman-airport-magnetic-screening/actions/runs/47640635770)); the author confirmed that the public links open. HTML/JavaScript is the primary user interface, while Python is used for scientific reproduction and independent testing. Version 2.0 adds CSV input templates, absolute recovery and assay-depth ranges, batch and endpoint ledgers, an exact one-factor sensitivity grid, CSV/JSON export and printable reports. The underlying empirical analysis and original source data are unchanged. Downloadable HTML remains available as a fallback.

The new public subset and tests are separate from the historical release. The existing SHA256SUMS.txt pertains to its historical snapshot, and [research_tools/SHA256SUMS.txt](research_tools/SHA256SUMS.txt) records the new companion files. Full public replay of all scientific extensions, source reconciliation and prospective validation are not claimed.

## Extended mathematical and source-order audits (December 2026)

The [extended reproducibility companion](research_tools/extended_audits/README.md) includes later finite exact-bound checks, the source-order audit with lawfully obtained article input, archived aggregate sensitivity records, and the three aggregate-plot generators used in the final editorial review. The original data, historical release, previous public refit, and browser applications are preserved. The current paper remains an author-review candidate. Protected inputs and draft manuscripts are not distributed.

## Standalone certificate v2.1 — Excel input and latest mathematical audits

[Open the current application directly](https://shaikhamalkawi-ux.github.io/amman-airport-magnetic-screening/target-certification/) · [Standalone HTML](docs/target-certification/index.html) · [Excel example workbook](docs/target-certification/SoilMag_Example.xlsx) · [User guide](docs/target-certification/README.md). The built-in synthetic example runs immediately. A single XLSX workbook contains the reference chemistry and two fixed screening orders. The new optional weight-ratio, cost-bound and source-order diagnostics are tied to the existing exact certificate and latest public audit methods. No scientific result, original study data, or legacy measurement-menu application is replaced. The previous v2.0 remains available at commit `ddd21598833fe710af758fce2e028101b8cf7d4d`.

## Direct paired-depth algorithm and explicit-state audit (R113)

[Research code and verified aggregate outputs](research_tools/paired_depth_r113/README.md) · [Open standalone v2.2](https://shaikhamalkawi-ux.github.io/amman-airport-magnetic-screening/target-certification-v22/) · [Excel example](docs/target-certification-v22/SoilMag_Example.xlsx). The new local mode gives exact fixed-source, fixed-batch depth bounds and witnesses without enumerating cutoff memberships, while the coherent global mode retains its separate finite-search limits. The previous v2.1 remains available. The output-size proof concerns explicit single-metal state sets; neither an endpoint-only lower bound nor global polynomial-time complexity is asserted. Protected inputs and unpublished manuscripts are not distributed. No empirical model fitting or environmental result has changed.
