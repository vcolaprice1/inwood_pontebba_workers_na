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

## Research portal and weighted map

After the base build, run `python scripts/update_research_site.py` to generate
the research-oriented portal, searchable dataset and revised weighted map.
This step downloads pinned MapLibre 4.7.1 and Leaflet adapter 0.0.22 assets,
and derives a natural-only white basemap from the OpenFreeMap Liberty style.
Only landcover, water and waterway layers are retained, without labels,
roads, buildings or modern administrative boundaries. Attribution is retained.

The map uses the same weighted-strength scale for every place. The default
relation filter selects birth–death and origin–workplace associations. Node
weights include selected relations whose other endpoint lacks coordinates;
those unmapped endpoints are explicitly listed rather than silently discarded.

The dataset includes place and relation tables plus 312 source observations
from the two new workbooks (223 Moggio and 89 Transylvania). These observations
preserve names, occupations, original date fields and documentary references.
They are not a deduplicated person census. Arrival/departure fields are shown
as recorded and are not automatically interpreted as migration dates.
The extraction snapshot is retained in `inputs/december-2026/observations.json`.

The previous GIS remains in the map repository at `legacy-map.html`, preserving
its original temporal interface and KDE heatmap. The new main map uses the
multicorpus model. Downloaded historical geometry is cached at
`docs/december-2026/assets/europe1900.js`.

## Full records and historical layers correction

`build_full_archive.py` extracts every primary cell from 405 Pontebba,
223 Moggio and 89 Transylvanian observations. It preserves 97 source-specific
columns using corpus, original column letter and label, so duplicate headers
cannot overwrite one another. It aligns shared fields separately and preserves
raw values, source highlighting, cell comments and formula text/cache metadata.
Birthplace and origin are distinct; residence and workplace/residence are also
distinct. The complete JSON is cached in `inputs/december-2026/full_archive.json`.
Summary and helper sheets are not appended as additional people.

The exact historical sources are `EU_1900_rect.shp` and
`Austro_Hungarian_Empire_Lands.shp`, transformed from ETRS89-LAEA to WGS84.
Draw order: natural OSM, Europe 1900 (34 features), Austria-Hungary lands
(18 features), relations, points. Point labels are hover-only.

Run `python scripts/build_full_archive.py` with the original files available;
set `INWOOD_SOURCE_DATA` and `INWOOD_HISTORICAL_BASEMAPS` for alternate input
directories. Run `python scripts/finalize_research_corrections.py` after the
base generation/update to apply the complete dataset and corrected layers.
Set `INWOOD_MAP_REPO` to synchronize another local map checkout.

The integrated graph uses the earlier blue/red/purple role palette and stops
physics after initial stabilization (including the iteration-limit event).
Nodes remain draggable without a continuously running simulation.

## Dogna addition — 7 December 2026

Dogna Stato civile Morti (1).xlsx, Data Entry, contributes 117 primary
observations. The unified archive now has 834 observations and 133 raw source
columns. All 717 prior observations, prior edge evidence and existing node
identities are preserved unchanged. The inherited Conti summary is not used.

After rebuilding the full archive, run `python scripts/include_dogna.py`,
then `python scripts/report_four_corpora.py`, followed by
`python scripts/finalize_research_corrections.py`. These steps preserve the
retained three-corpus graph and add Dogna idempotently; later reruns replace
only Dogna relations and source-specific node references.

Dogna contributes 115 birth–death, 14 birth–residence and 15 residence–death
attestations before filters. The primary view excludes self-loops and explicit
geographic uncertainty, leaving 104 Dogna birth–death attestations.
Six uncertain geographic identifications remain separate. Existing compatible
coordinates locate 24 places also attested in Dogna; new unresolved places
remain in the graph and full dataset without fabricated coordinates.

The current integrated comparison has 418 nodes, 458 unique directed pairs
and documentary weight 716. Do not compare this primary-relation measure
with the all-relation selector without accounting for repeated biographies.
Earlier Pontebba-only visualisations retain their historical scope.

Audit outputs include `dogna_audit.json`, `dogna_place_decisions.csv`,
`dogna_mentions.csv`, `dogna_relations.csv` and `dogna_review.csv`.
The integrated data snapshot is retained in
`inputs/december-2026/integrated_with_dogna.json`.
