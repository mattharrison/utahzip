# utahzip

`utahzip` is a small Python library for looking up Utah city, state, and county metadata from ZIP codes. It is designed for address-entry workflows where a user enters a ZIP code and an application fills in the Utah city, state, and county.

The initial use case is legal collections work where county lookup matters for routing, reporting, notices, and matter intake.

## Installation

```bash
uv add utahzip
```

For local development in this repository:

```bash
uv sync
```

## Python API

Look up a ZIP code:

```python
from utahzip import get_by_zip

record = get_by_zip("84101")
assert record is not None
assert record.city == "Salt Lake City"
assert record.state == "UT"
assert record.county == "Salt Lake County"
```

ZIP+4 values are normalized to the first five digits:

```python
from utahzip import get_by_zip

record = get_by_zip("84770-1234")
assert record is not None
assert record.city == "Saint George"
assert record.county == "Washington County"
```

Look up all ZIP records for a county:

```python
from utahzip import get_by_county

records = get_by_county("Salt Lake")
assert records
assert records[0].county == "Salt Lake County"
```

Look up all ZIP records for a city:

```python
from utahzip import get_by_city

records = get_by_city("Provo")
assert {record.zip_code for record in records} >= {"84601", "84602"}
```

Check whether a ZIP is in the Utah data set:

```python
from utahzip import is_utah_zip

assert is_utah_zip("84043")
assert is_utah_zip("84043-1234")
assert not is_utah_zip("99999")
```

## Not-Found Behavior

`get_by_zip` returns `None` when the input is a valid ZIP format but is not present in the Utah data set.

```python
from utahzip import get_by_zip

assert get_by_zip("99999") is None
```

Malformed ZIP values raise `ValueError`.

```python
from utahzip import get_by_zip

try:
    get_by_zip("abcde")
except ValueError as error:
    assert "Invalid ZIP code" in str(error)
```

County and city lookup functions return an empty tuple when there are no matches.

## Ambiguous ZIP Codes

If a ZIP code maps to multiple distinct source records, `get_by_zip` raises `AmbiguousZipCodeError`. Use `get_all_by_zip` when the caller needs every matching source record.

```python
from utahzip import get_all_by_zip

records = get_all_by_zip("84101")
assert len(records) == 1
```

## CLI

The package includes a JSON-output command-line interface:

```bash
utahzip lookup 84101
utahzip county "Salt Lake"
utahzip city Provo
```

Refresh the generated static data:

```bash
utahzip refresh-data --verbose
```

## Data Source

The generated package data is derived from the Utah.gov "Utah State Zip Codes By County" page:

<https://secure.utah.gov/datarequest/zipcodes.html>

Runtime lookups use committed static data and do not require network access.

## Development

Run tests:

```bash
uv run pytest
```

Run doctests:

```bash
uv run pytest --doctest-modules src/utahzip
```

Run quality checks:

```bash
uv run ruff check .
uv run ty check
uv build
```

Regenerate package data directly:

```bash
uv run python -m utahzip.ingest
```

## Disclaimer

`utahzip` provides ZIP-level metadata from the Utah.gov source page. It does not validate full street addresses, confirm USPS deliverability, geocode addresses, or provide legal jurisdiction advice.
