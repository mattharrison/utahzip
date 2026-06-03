# Utah ZIP Code Library PRD

## Overview

`utahzip` is a Python library for looking up Utah address metadata from a ZIP code. Its primary purpose is to support address entry workflows where a user enters a ZIP code and the consuming application auto-populates the city, state, and county.

The initial customer context is a legal collections workflow. Staff need fast, consistent address entry and county lookup so collection matters, notices, filings, and internal records are routed to the correct Utah county.

The seed data source is the Utah.gov "Utah State Zip Codes By County" page:

<https://secure.utah.gov/datarequest/zipcodes.html>

## Goals

- Provide a simple Python API for ZIP-code-based lookup of Utah city, state, and county.
- Support county-based lookup for legal workflows that need to group, filter, or route accounts by county.
- Keep the package lightweight enough for direct use in web applications, scripts, and backend services.
- Make source data traceable to Utah.gov and reproducible from a documented ingestion process.
- Handle common address-entry issues such as whitespace, numeric input, and ZIP+4 input.
- Return predictable, typed data structures that are easy to serialize into JSON.

## Non-Goals

- Validate full street addresses.
- Confirm deliverability of a mailing address with USPS.
- Geocode addresses or return latitude/longitude.
- Resolve ZIP codes outside Utah.
- Decide legal jurisdiction for a specific dispute when ZIP boundaries or county boundaries are ambiguous.
- Provide a hosted API service in the first release.

## Users

### Legal Collections Staff

Collections staff enter debtor, consumer, client, court, and mailing addresses. They need the ZIP code to populate city, state, and county so records are consistent and county-specific workflows are less error-prone.

### Legal Operations and Intake Teams

Operations users need to search, filter, and report by county. They may also need to audit entered addresses for missing or invalid Utah ZIP codes.

### Developers

Developers integrate the library into web forms, CRMs, case-management systems, import pipelines, and validation scripts.

## User Stories

- As a data-entry user, I can enter `84101` and get `Salt Lake City`, `UT`, and `Salt Lake County`.
- As a data-entry user, I can enter `84101-1234` and still get the correct ZIP-level metadata.
- As a developer, I can call one function with a ZIP code and receive a typed result or a clear "not found" response.
- As a legal operations user, I can list all ZIP codes for a county.
- As a developer, I can distinguish invalid ZIP formats from valid ZIPs that are not in the Utah data set.
- As a maintainer, I can regenerate the package data from the Utah.gov source page and verify that the generated data matches expected constraints.

## Functional Requirements

### ZIP Lookup

The library must provide a public lookup function that accepts a ZIP code as a string or integer-like value and returns address metadata for Utah ZIP codes.

Required output fields:

- `zip_code`: five-character ZIP code string.
- `city`: city or postal place name from the Utah.gov source.
- `state`: always `UT`.
- `county`: Utah county name with `County` suffix in public output.
- `source_city`: original city text from the source data when different normalization is applied.

The lookup must support:

- Five-digit strings such as `84043`.
- Values with surrounding whitespace.
- ZIP+4 strings such as `84043-1234`, normalized to `84043`.
- Integer input when it can be unambiguously formatted as a five-digit ZIP code.

The lookup must reject or return no match for:

- Empty input.
- Fewer than five digits.
- More than five digits unless formatted as ZIP+4.
- Non-numeric ZIP values.
- ZIP codes not present in the Utah data set.

### County Lookup

The library must provide county-level lookup for legal workflows.

Required capabilities:

- List all supported Utah counties.
- Return all ZIP-code records for a county.
- Accept county names with or without the `County` suffix.
- Treat county lookup case-insensitively.

### City Lookup

The library should support city-level lookup as a secondary feature.

Required capabilities:

- Return all ZIP-code records for a city name.
- Treat city lookup case-insensitively.
- Preserve distinct ZIP records when the same city appears in multiple ZIP codes.

### Ambiguity Handling

The source page is county-grouped, but ZIP code geography can be messy. The product must explicitly document how duplicate ZIP/city rows and possible multi-county ZIPs are handled.

For the first release:

- A ZIP lookup should return a primary record when the source has one county assignment.
- If duplicate identical source records exist, the generated data should deduplicate them.
- If the same ZIP appears with different county or city values, the library should expose all matches through a multi-result API and avoid silently choosing one unless a documented primary-selection rule exists.

### Data Source and Ingestion

The package must include a generated static data file built from the Utah.gov ZIP-code-by-county page.

The ingestion workflow should:

- Fetch the Utah.gov source page.
- Parse county headings and ZIP/city rows.
- Normalize county names, city names, state, and ZIP code values.
- Detect duplicate rows.
- Detect ZIP codes assigned to multiple cities or counties.
- Write generated data in a deterministic format.
- Record source URL and generation date in package metadata.

The generated data should be committed to the repository so runtime lookups do not depend on network access.

### Public API

Initial API shape:

```python
from utahzip import get_by_zip, get_by_county, get_by_city, is_utah_zip

record = get_by_zip("84101")
records = get_by_county("Salt Lake")
city_records = get_by_city("Provo")
valid = is_utah_zip("84043")
```

Expected data model:

```python
from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class ZipCodeRecord:
    zip_code: str
    city: str
    state: str
    county: str
    source_city: str
```

If ambiguity support requires multiple records for a ZIP, add:

```python
matches = get_all_by_zip("84000")
```

### CLI

A small command-line interface is desirable after the core API is stable.

Potential commands:

```bash
utahzip lookup 84101
utahzip county "Salt Lake"
utahzip city Provo
utahzip refresh-data --verbose
```

Any CLI must include a `--verbose` flag for diagnostic logging.

## Non-Functional Requirements

### Accuracy

- Data must be derived from the Utah.gov source page unless a future release adds documented supplemental sources.
- Tests must verify representative ZIPs from multiple Utah counties.
- Tests must cover duplicate and ambiguous source rows.
- Public documentation must explain that this is ZIP-level metadata, not full address validation.

### Performance

- ZIP lookup should be effectively constant time using in-memory indexes.
- Import time should remain low enough for web application startup.
- Runtime lookups must not require network access.

### Type Safety

- Public functions and classes must include type hints.
- The package must continue to include `py.typed`.
- Data returned by the API should be immutable or treated as read-only.

### Compatibility

- The package currently targets Python `>=3.14`.
- The implementation should avoid unnecessary runtime dependencies.
- Development tooling should use `uv`, `pytest`, `ruff`, and `ty`.

### Observability

- Library functions should not print.
- Data refresh or CLI commands should use logging.
- Exceptions should be allowed to propagate unless the library can add meaningful context and re-raise.

## Testing Requirements

Use test-driven development for implementation.

Required test areas:

- ZIP normalization.
- Successful ZIP lookup.
- Unknown ZIP lookup.
- ZIP+4 handling.
- Invalid ZIP formats.
- County lookup with and without `County`.
- Case-insensitive county and city lookup.
- Generated data invariants.
- Duplicate source-row handling.
- Ambiguous ZIP handling.

Suggested invariant checks:

- Every record has a five-digit ZIP code.
- Every record has state `UT`.
- Every record has a non-empty city.
- Every record has a non-empty county ending in `County`.
- Every generated row includes source metadata.
- County names come from the Utah county set represented in the source page.

## Documentation Requirements

The README should include:

- Installation instructions.
- Basic ZIP lookup example.
- County lookup example.
- Explanation of ZIP+4 normalization.
- Explanation of not-found behavior.
- Data source attribution.
- Data refresh instructions.
- Disclaimer that ZIP lookup is not full address validation or legal jurisdiction advice.

## Release Criteria

Version `0.1.0` is ready when:

- Static Utah ZIP data is generated and committed.
- Public lookup API is implemented and typed.
- Core tests pass with `uv run pytest`.
- Ruff checks pass.
- Type checks pass with `uv run ty check` or the repo's agreed command.
- README documents usage and source attribution.
- The package can be built with `uv build`.

## Open Questions

- Should ZIP lookup return `None` for not found, or raise a custom exception?
- Should public county values include the `County` suffix, or should that be configurable?
- Should city names preserve source annotations such as `Holladay (SLC)` or normalize them to canonical city names?
- Should the package include only the Utah.gov source, or should it cross-check against USPS or another authoritative postal source?
- Should the first release include a CLI, or should it focus only on the Python API?
- How should the library handle ZIP codes that cross county boundaries if a future data source identifies them?
