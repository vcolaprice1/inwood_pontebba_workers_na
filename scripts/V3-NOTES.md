# Version 3: source collections, death destinations and cross-source associations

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
