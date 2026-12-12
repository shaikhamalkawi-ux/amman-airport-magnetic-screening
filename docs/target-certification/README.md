# Target & Assay Certificate — v2.1

**[Open the application directly](https://shaikhamalkawi-ux.github.io/amman-airport-magnetic-screening/target-certification/)** · **[Download the Excel example](SoilMag_Example.xlsx)** · **[Standalone HTML](index.html)**

Download `index.html` and open it in a current Chrome or Edge browser. The full calculation engine, styling, example and Excel workbook are embedded in this single HTML file. No Python, account, local server, CDN or network service is needed for calculation. Browser-local data are not uploaded. The previous v2.0 file is preserved at commit `ddd21598833fe710af758fce2e028101b8cf7d4d`.

## Start here

1. **Download Excel example (.xlsx).** The application opens with an explicitly synthetic worked example; try it before replacing the data. The workbook has `Start here`, `Chemistry` and `Orders` sheets.
2. Edit the two data sheets, keep their exact names and headers, then save as `.xlsx`. **Open Excel workbook** imports both sheets and automatically runs the certificate with the current settings. No formulas, missing values, or incomplete source panels are filled. Rank 1 is assayed first.
3. Set target fraction, chemical-testing budget, required recall and release size. Select **Run certificate** after changing settings. Read the exact paired saving interval and the joint recovery-and-workload decision. Optional weight and cost panels use the same result, without refitting models.

The default example has eight distinct synthetic specimens, two metals, two chemical sources, three overlapping batches, and settings 25% target, 25% budget, 75% required recall and release size 1. Its exact saving interval is −1 to 0 specimen opportunities, with two coherent target worlds and no joint pass.

## Input workbook format

| Sheet | Exact column names (row 1) | Meaning |
|---|---|---|
| `Chemistry` | `source, metal, sample, concentration` | Complete reference chemistry for every source, metal and distinct specimen |
| `Orders` | `batch, sample, baseline_rank, added_rank` | Two fixed screening orders over identical IDs in each batch |

Preserve identifiers as text, especially leading zeros. Use comparable documented chemical definitions and units. For exact concentration precision, enter plain decimal text (up to 12 integer and fractional digits). Excel numeric cells are read from their stored XML decimal values; Excel's own numeric precision can differ from the intended value. Ranks must be consecutive positive integers from 1 through n in each order. The minimal local XLSX reader supports unencrypted standard ZIP/OOXML workbooks with stored or DEFLATE-compressed parts, shared strings, inline strings and plain numeric cells. It rejects formulas in the two data sheets, unsupported cell types, incomplete fields, external relationships used by the required sheets, excessive workbook expansion and invalid ZIP integrity. It does not evaluate spreadsheet formulas or macros. If your browser lacks raw DEFLATE decompression, use the retained CSV or JSON input in **Advanced input**.

The two CSV templates and JSON import/export remain available. For JSON, use decimal strings or safe integers. The tool does not generate screening orders from raw magnetometry; the earlier [measurement-menu companion](../soilmag-select/) remains available for a separate simplified workflow. Supply already fixed orders to this certificate.

## New in v2.1: research-linked diagnostics

- **Exact paired bounds and coherent targets:** all existing v2.0 outputs, including source-locked and globally tie-consistent intervals, per-metal recall, source/batch extrema and attainable endpoint witnesses, are retained. The main joint condition still uses equal-batch means and strictly positive assay-depth savings.
- **Common-weight robustness:** for every admitted world and metal, sum positive batch recall changes P and absolute negative changes Q. Strict positivity for all positive common weights with maximum/minimum ratio at most rho requires P − rho Q > 0. Intersect the exact rational thresholds across coherent worlds; a zero margin with Q=0 rules out universal strict gain. A finite equality threshold permits nonnegative, not strict, improvement. This extends the archived R109 fixed-policy sign condition to the supplied coherent worlds at the selected budget; it is not a refit or a copy of the historical Cr threshold.
- **Hypothetical cost check:** with exact saving S, positive unit chemical cost C, fixed positive extra-reading count E, nonnegative unit extra-reading cost M and additional development cost D, compare S*C − E*M − D. The lower endpoint gives the strict favorable cost cap `(S_lower*C − D)/E`. Costs are user inputs in consistent units; no empirical cost is assumed. The recovery criterion is reported separately.
- **Source-order diagnostic:** counts strict reversals and ties between every pair of supplied chemical sources over distinct specimens, per metal. This is a local pair-order diagnostic, not adjudication of a correct source or a full replication of the archived R102 target-membership audit.
- **Study evidence:** a clearly separate panel links the latest public R102/R106/R109 checks and frozen aggregate results. User-entered results and synthetic examples are not new research observations.

The app now accepts up to 8 sources, 8 metals, 45 batches, 40 specimens per batch and 80 distinct specimens. These are input maxima, not a guarantee that all such instances are computationally tractable. Exact enumeration still fails closed above 50,000 worlds, 250,000 search nodes, 100,000 target-family entries, 200,000 local joint assignments or 2,000,000 tie edges before allocation. Files are limited to 2 MB compressed and the XLSX expansion is bounded. User cancellation and timeout produce no partial certificate. The one-factor sensitivity grid is an audit, not an optimizer. Absolute marginal ranges cannot be subtracted to obtain the paired bounds.

## Export and reproducibility

Export the complete JSON certificate (including exact weight thresholds, source-order counts and the optional user cost/weight inputs), CSV summaries, targets, batch ledgers and sensitivity tables; or print a report. Technical tables are available under expandable sections. The workbook is embedded byte-for-byte in the HTML and separately available as a file.

```sh
python research_tools/test_certificate.py
python research_tools/test_v21_audits.py
# Optional browser conformance tests (not an app dependency):
python -m pip install playwright
python -m playwright install chromium
python research_tools/test_v21_browser.py --require-file
```

The existing independent oracle verifies 101 finite synthetic instances and 202 endpoint witnesses; nine malformed or excessive inputs are rejected. The new tests check 62 synthetic cases and 930 explicit weight-corner signs, the exact 5/3 boundary, source-order counts, the 8-metal/45-batch capacity and rejection beyond it, plus embedded workbook identity. Browser checks cover offline operation, actual workbook download, round-trip import, edited decimal/shared-string import, malformed workbook rejection, weight/cost equality boundaries, CSV compatibility, exports and mobile layout. These are implementation tests, not measurement validation.

## Scientific scope

This is a retrospective, fixed-order, finite-source certificate for provided reference chemistry and priority lists. It does not train a new model, adjudicate discrepant measurements, calibrate uncertainty, identify environmental hazards, demonstrate prospective stopping, or measure monetary savings. Batch opportunity totals may repeat specimens. Coherent target counts are not probabilities. The full empirical analysis, protected alternative-source inputs, external laboratory records and unpublished manuscript remain separate. See the [public reproduction code](../../research_tools/README.md), [extended audits](../../research_tools/extended_audits/README.md), and [licensing policy](../../LICENSING.md). No scientific result or accepted manuscript has been modified by this software update.
