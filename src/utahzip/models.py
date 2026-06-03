from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ZipCodeRecord:
    """Utah ZIP-code metadata.

    Parameters
    ----------
    zip_code
        Five-digit ZIP code.
    city
        City or postal place name from the source data.
    state
        Two-letter state abbreviation. For this package, this is always
        ``"UT"``.
    county
        Utah county name including the ``County`` suffix.
    source_city
        Original city text from the source data.

    Examples
    --------
    >>> ZipCodeRecord(
    ...     zip_code="84101",
    ...     city="Salt Lake City",
    ...     state="UT",
    ...     county="Salt Lake County",
    ...     source_city="Salt Lake City",
    ... ).county
    'Salt Lake County'
    """

    zip_code: str
    city: str
    state: str
    county: str
    source_city: str


class AmbiguousZipCodeError(ValueError):
    """Raised when a single ZIP lookup has multiple distinct records."""
