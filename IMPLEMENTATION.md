# Utah ZIP Implementation Notes

## Resolved PRD Decisions

- Not-found behavior: `get_by_zip` returns `None` for a valid ZIP that is not in the data set. Collection lookups such as county and city queries return an empty tuple for no matches. Invalid ZIP input raises `ValueError` so callers can distinguish malformed entry from a valid but unsupported value.
- Public county names: returned records use county names with the `County` suffix, such as `Salt Lake County`.
- City annotations: returned `city` values preserve the Utah.gov source text, including annotations such as `Holladay (SLC)`. The `source_city` field stores the original source text and currently matches `city`.
- Data sources: the first release uses only the Utah.gov ZIP-code-by-county page. Supplemental postal or geospatial sources can be added later after their precedence rules are documented.
- CLI scope: the first implementation includes the Python API and data refresh module first. The CLI remains optional until the core library and README are complete.
- Ambiguity behavior: `get_by_zip` returns one record only when the normalized ZIP maps to exactly one distinct record. If a ZIP has multiple records, `get_by_zip` raises `AmbiguousZipCodeError`, and callers should use `get_all_by_zip`.

## Implementation Approaches

1. Static generated data plus in-memory indexes.
   - Most effective. Runtime has no network dependency, lookups are fast, package behavior is deterministic, and data refresh can be tested separately.
2. Static hand-maintained Python constants.
   - Simple at runtime, but weak traceability and harder refresh workflow.
3. Runtime scrape with local cache.
   - Keeps data fresh, but adds network failure modes to every application using the library.
4. SQLite-backed package data.
   - Useful for larger data sets, but unnecessary complexity for a few hundred Utah ZIP records.
5. External hosted API wrapper.
   - Least effective for the first release because the PRD explicitly calls for a lightweight Python library, not a hosted service.

Selected approach: static generated data plus in-memory indexes.

## Module Boundaries

- `utahzip.models`: public immutable data models and custom exceptions.
- `utahzip.normalize`: ZIP, county, and city normalization helpers.
- `utahzip.lookup`: public lookup functions and in-memory indexes.
- `utahzip._data`: generated static package data.
- `utahzip.ingest`: parser and generator support for the Utah.gov source page.
- `utahzip.cli`: optional command-line interface after the core API is stable.
