# Version 3: source collections, death destinations and cross-source associations

## Full usage audit

All 834 source records have one row in `v3/data-usage-audit.csv` and JSON. These report baseline eligibility separately for archive, death point, death line, place network and surname network, with reasons for all non-inclusions. The UI's collapsible Data coverage and exclusions panel additionally classifies all records against the active view and filters and exports that current-view classification. It distinguishes missing origin coordinates (point remains visible) from missing destination coordinates and from source types outside the death-map scope. Columns not used to draw an edge remain retained and searchable.

Seventeen previously unused explicit birth/origin coordinates are now recovered without replacing already reconciled coordinate positions. Eleven Transylvanian infant fields contain a locality after the age/status prefix; that locality is extracted into the analytical field while preserving the original string and every raw cell. These links are dotted and explicitly labelled family-origin associations, not individual migration. Bare newborn/infant values remain non-geographic. The multi-dated Czód/Nagytalmács field still requires event transcription, rather than inventing a trajectory.

Baseline coverage: archive 834; death points 512; death lines 495; place network 791; surname network 808. The 43 records excluded from the place network comprise 20 age/status-only destination fields, 17 missing origins, five missing destinations, and one compound dated-locality field. Every usable record is asserted present in the corresponding unfiltered network in the regression tests. Raw source fields, counts and version 2 are preserved. No new external geocoding or automatic person linkage was performed.

## Death-coordinate recovery

The map now reads the explicit death coordinates from the retained Pontebba source fields (AD), preferring the geocoded locality (AG) when a broad historical name matches several locations. Birthplace uncertainty no longer suppresses an independently located death place. A single unflagged locality/country coordinate in the source can also be reused for exact matching records. No new external geocoding is introduced. Coordinates whose own source cells are flagged remain excluded; three records with unflagged supplied coordinates but flagged locality identification are shown with a dashed ochre border and warning. Each unmapped record exposes a specific mapping reason. This recovers 73 previously omitted records, bringing mapped death records from 439 to 512; 228 usable death records still have no accepted coordinates. The explanatory Transylvania paragraph below the graphs has been removed.

## Place-to-place network revision

The main network now connects analytical origins to destinations directly. Both endpoint roles use the same `place:` namespace and reconciled locality identifiers, so a locality can receive and originate links from multiple collections. Source collections are edge attributes only. Unreconciled/uncertain place identifiers remain separate rather than merging uncertain homonyms. Missing/non-geographic origins are excluded from this network, but their records remain in the dataset and surname view. Same-place loops are explicitly labelled non-movements.

Links retain corpus and destination type and show direction. Blue marks origins, the three municipal colours identify principal origin nodes when not also destinations, red marks destinations, and purple marks places in both roles. Source colours remain on edges. Layout begins radially and runs a bounded force stabilization, then freezes. The surname network, map and source records are unchanged. Tests assert a single Pontebba node with incoming links and outgoing links from both Pontebba and Transylvanian evidence.

## Interface revision

Latest correction: the supplied `con semplificazione origine` workbook inserts column D. All 89 rows are checked against the previous workbook with the one-column shift. Nonempty D values replace 69 analytical origins; 20 previous origins remain. The revised original workbook and all 15 columns remain downloadable/browsable. The prior origin and correction reference are retained. Birth/infant classifications are not reinterpreted as Italian birthplaces solely because a simplified family origin is provided.

The legacy coordinate repertory contained both “Moggio” and “Moggio Udinese” with slightly different coordinates. Both now resolve to the existing Moggio Udinese municipal node. This restores missing origin-to-death lines without inventing destination coordinates. Unselected municipal markers use Leaflet marker opacity, rather than the path-only styling API. Both graphs now use stable radial layouts; the earlier two-column presentation described below is superseded.

The public network selector now contains only collection–destination and surname–destination views. Fixed two-column coordinates keep labels separated; the initial view preserves legible scale and users pan vertically, filter, or use Fit graph for an overview. Physics is disabled. A legend distinguishes source colours, destination/surname nodes and the two evidence types. The Transylvania explanation identifies it as an archival corpus, not a birthplace.

The map adds an in-map legend, three always-present municipal collection centres, markers for every drawn line endpoint, a municipal-collection filter and click highlighting. Region choices are restricted to mapped results under other active filters. English display labels leave all original data unchanged; uncertain regional spellings remain explicitly labelled. Regional totals continue to include unmapped evidence.

Dataset browsing has no bottom evidence panel. The separate closable panel on map/network views describes only records supporting the current selection and is cleared when filters or views change. The refinement test checks endpoint coverage, three municipal centres, collection filtering and highlighting, legends, region choices, fixed layout and removal of the two unwanted graph options. Browser visual verification remains unavailable in this environment.

The home page is the new three-view release. `docs/version-2/` is the frozen previous site, including its graph and map. Its homepage's external map link is redirected to its own archived map. Existing `december-2026/` URLs are retained for compatibility.

## Evidence rules

- 834 records: Pontebba 405, Moggio 223, Dogna 117, Transylvania 89. These are records, not deduplicated people.
- Original workbooks are supplied as unchanged downloads, with their SHA-256 checked against the previous archival manifest. Source tables retain their separate columns, original values and highlighted cells. Common analytical filters do not rewrite these values.
- Origin uses the explicit birth/origin field. Missing Italian origins alone are assumed from the register municipality. Explicit other origins are preserved.
- The death map uses only the three Italian register collections. Transylvanian workplace/residence entries are not relabelled as death events. Free-text death events require subsequent manual transcription.
- Line colours denote register corpus, not nationality or occupation. Missing country values remain included when Italy is excluded and are not classified as known foreign deaths.
- Coordinates reuse the established repertory by exact label/alias with compatible country. Ambiguous coordinate matches and uncertain identifications remain unmapped, with an explicit coverage list. No geocoding guesses are made.
- Occupation groups use transparent lexical rules in the builder. The occupation network retains the recorded occupation text. Group assignments should be reviewed for compound occupations.
- Under 18 is the analytical child threshold. Explicit newborn/infant text also identifies children. Transylvanian birth notes identify locally born children; non-place newborn/infant destination fields never become geographic nodes.
- Surname matches normalise case/diacritics only. Slash-separated variants are retained, not silently equated. Named mother/spouse full-name matches across corpora are candidates only. Named relatives within a record remain distinct assertions, with no automatic person merging or proof of family identity. Free-text kinship remains available in source details.
- The graphs are bipartite association networks, not reconstructed journeys. Typed edges retain corpus and destination semantics; weights count record–relation attestations.

## Build and checks

Run `python scripts/v3/build_v3.py` from this repository. It reads the retained `docs/december-2026/data/full_archive.json` and graph repertory, verifies the original workbook hashes on the research drive, and regenerates the new homepage and `docs/v3/`. An existing version-2 snapshot is never overwritten.

The source originals and older release are not modified. Tested counts, searches, all four network modes, raw-field equality, missing-origin assumptions, uncertainty exclusions and non-place infant entries with a JavaScript VM harness. Syntax and Git whitespace checks passed. Browser rendering could not be verified in the execution environment: local browser launch/network/security restrictions blocked preview. Review the deployed page before conference use.
