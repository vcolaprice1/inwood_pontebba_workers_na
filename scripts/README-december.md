# December 2026 release

Run `python scripts/build_december_analysis.py` from a checkout to regenerate
`docs/december-2026/`. Python 3 standard library is sufficient for this stage.
Internet access downloads the pinned vis-network 9.1.9 browser library.

The immutable input CSV snapshots are in `inputs/`. The source workbooks were
read separately with openpyxl; their original row references and geographic
highlight flags are retained in the snapshots. Original Excel files and the
person-level records index are not included in this repository.

`scripts/december_explorer.html` is the network/map template. The same release
folder is copied to the root of the `inwood_workers` repository as
`december-2026/`. Each legacy landing page links to the new release.

Interpretation, filters, metrics and review limits are documented in the release
`report.html`. The default explorer includes all relation types; the metric
comparison uses birth–death and origin–workplace/residence only, excludes
explicitly uncertain nodes and excludes self-loops.

Checks performed: generated JavaScript parses, initial graph data load, corpus
and relation filters work, uncertainty changes the visible network, and the
Pontebba baseline remains 224 nodes / 216 directed pairs / weight 373.
