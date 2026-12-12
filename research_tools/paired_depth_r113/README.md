# Direct paired-depth state construction and closure checks

Companion to the author-review study *Evaluating Additional Magnetic Measurements for Soil-Metal Screening: Quadratic-Time Local Paired Assay Bounds*. The fixed-order local algorithm and independent enumeration/Cartesian and cumulative join-count oracles are included. The explicit single-metal output-size result concerns full recovery in reverse orders with an all-tied chemical target. It is not a lower bound for just two endpoints. Lattice join convolution and summed-area tables are established tools; see Björklund et al. (2012), DOI 10.1137/1.9781611973099.113, Crow (1984), DOI 10.1145/800031.808600, and Dobra and Fienberg (2000), DOI 10.1073/pnas.97.22.11885. The contribution is a specialized endpoint-forced feasibility test with recoverable witnesses and paired released-depth evaluation.

Run from this directory:

```sh
python test_depth.py
python closure_tests.py
python test_js.py && node test_js.js
python fair_benchmark.py
```

Python standard library and Node.js are sufficient for tests. The benchmark records five trials and separate Python allocation peaks, with enumeration capped at 200,000 memberships. It is synthetic. `make_teaching_figure.py` uses matplotlib. `empirical_profile.json` gives aggregate counts and recorded times on frozen order pairs, not independent observations. Belgian families are small; the direct construction was slower in the observed comparison.

`replay.py` and `empirical_profile.py` require lawfully obtained frozen input archives, which are not distributed; see their command-line help. These scripts do not refit models or adjudicate sources. Archived empirical results remain unchanged. Public tests do not constitute full public replay of protected source data. No author-review manuscript, raw third-party data, correspondence or private source archives are included.

Application: [standalone v2.2](../../docs/target-certification-v22/index.html), separate local and coherent modes. MIT for original code and CC BY 4.0 for author-owned documentation and aggregate results, as in the repository policy. Third-party rights remain unchanged.
