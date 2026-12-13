# SoilMag v3.1 — laboratory assay comparison

[Open the browser companion](https://shaikhamalkawi-ux.github.io/amman-airport-magnetic-screening/target-certification-v31/) or download the raw `index.html` and open it in a recent Chrome or Edge browser. No server, Python, or external JavaScript library is required for calculations.

## Three steps
1. Select **Load example & run**. For your own recorded chemistry and two fixed rankings, download **Excel example (.xlsx)** within the app. Edit the **Data** sheet: `batch,sample,baseline_rank,added_rank`, followed by one column per metal (e.g. Fe_mgkg). Use consecutive ranks, consistent units, complete values and unique specimen IDs in each batch. Formulas are rejected. CSV and exported JSON are also supported. The embedded XLSX and accompanying CSV contain the same synthetic example.
2. Choose target fraction, required recovery, matched quota, release size, and hypothetical cutoff tolerance. Select **Require positive saving at all four release sizes (1, 2, 4 and 8)** for the external-study criterion.
3. Run, inspect paired savings and per-metal recovery, then export the readable report or reproducibility JSON. A loss of an outer-envelope certificate for overlapping batches is not necessarily an attainable globally coherent failure.

The five-specimen synthetic example saves one opportunity at zero tolerance with release 1; the first inclusive failure is 2%. It already fails at zero when every release size must show positive savings. This is intentional, not a software error.

v3.1 preserves the exact v3.0 graded arithmetic engine and the original v2.2 fixed-target HTML (embedded as a downloadable legacy companion). It adds direct bounded XLSX import, an embedded downloadable Excel template, a visible four-release gate, report identification and input error handling. The app does not fit rankings, impute chemistry, estimate chemical measurement error, classify toxicological risk, establish measured financial savings or certify prospective stopping.

Original software: MIT, see repository LICENSE. Teaching data are synthetic. No private manuscript, controlled empirical fixtures, or protected raw data are included. Public app release is not journal submission or author approval.
