# Target & Assay Certificate — v2.0

**[Open the public HTML application](https://shaikhamalkawi-ux.github.io/amman-airport-magnetic-screening/target-certification/)**. Download `index.html` for local browser use; no Python, installation, account or network service is required for calculation. The public interface automatically loads an explicitly synthetic worked example. The original v1.0 is preserved at commit `28b9627cb3c22511d310f67b0992c57ac6b28049`.

## Three steps

1. Set target fraction, fixed assay budget, required recall and release size; run the certificate.
2. Read the paired saving interval, joint decision, absolute baseline/added depths, per-metal recall bounds and target membership. Expand batch details and the two attainable endpoint witnesses. Export JSON, CSV summaries/targets/batches, or print a report to PDF.
3. Optionally run the exact one-factor sensitivity grid (7 budget levels, 3 recall levels, 4 release sizes, with duplicated settings removed and current settings retained). No setting is automatically selected as optimal.

## Own data

The **Use your own data** panel provides two downloadable CSV examples. Fill `source,metal,sample,concentration` and `batch,sample,baseline_rank,added_rank` with UTF-8 comma-separated records. Ranks start at 1 and are consecutive in each order. Alternatively load `example.json` and edit a copy. Each source needs the same complete sample/metal panel; each batch must contain two permutations of identical IDs. Use comparable documented analytical definitions and units, with decimal strings or safe integers (up to 12 integer and fractional digits). Decimal strings prevent loss of precision in JSON. Duplicate or incomplete input fails closed. Files must be at most 2 MB.

The browser uses a bounded Web Worker; user stop, timeout or exceeded exact limits produces no partial certificate. Limits: 8 sources, 4 metals, 12 batches, 40 specimens per batch, 80 distinct specimens, 50,000 exact worlds, 250,000 search nodes, 100,000 target-family entries, 200,000 local joint assignments and 2,000,000 tie edges before allocation. Absolute marginal depth and recall bounds must not be subtracted to infer paired changes; use the paired certificate. World counts are not probabilities. The two witnesses use a single source and globally compatible target memberships. Data stay in the browser.

## Verified scope

The previous 101 exhaustive synthetic tests were expanded to verify absolute depth/recall ranges, per-batch/source extrema and 202 endpoint witnesses. Nine malformed or excessive inputs are rejected. Thirteen local Chromium document checks cover the worked example, sensitivity, JSON/CSV imports and exports, reset, invalid-input handling, printable report and mobile layout. Hosted deployment is tracked by GitHub Actions. Tests check implementation, not empirical instrument accuracy or prospective savings.

This remains a retrospective **fixed-order** finite-source illustration: no model refit, uncertainty calibration, source adjudication, hazard clearance or prospective stopping is claimed. Positive differences count specimen opportunities, not monetary savings or unique assays in overlapping batches. Use [Python reproduction code](../../research_tools/README.md) for the specified empirical refit. The underlying study results are unchanged.
