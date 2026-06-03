from __future__ import annotations

from collections import defaultdict

from utahzip._data import RAW_RECORDS
from utahzip.models import AmbiguousZipCodeError, ZipCodeRecord
from utahzip.normalize import (
    normalize_city_key,
    normalize_county_key,
    normalize_zip_code,
)


def _build_records() -> tuple[ZipCodeRecord, ...]:
    return tuple(
        ZipCodeRecord(
            zip_code=zip_code,
            city=city,
            state=state,
            county=county,
            source_city=source_city,
        )
        for zip_code, city, state, county, source_city in RAW_RECORDS
    )


def _build_zip_index(
    records: tuple[ZipCodeRecord, ...],
) -> dict[str, tuple[ZipCodeRecord, ...]]:
    by_zip_code: defaultdict[str, list[ZipCodeRecord]] = defaultdict(list)
    for record in records:
        by_zip_code[record.zip_code].append(record)
    return {zip_code: tuple(matches) for zip_code, matches in by_zip_code.items()}


def _build_county_index(
    records: tuple[ZipCodeRecord, ...],
) -> dict[str, tuple[ZipCodeRecord, ...]]:
    by_county: defaultdict[str, list[ZipCodeRecord]] = defaultdict(list)
    for record in records:
        by_county[normalize_county_key(record.county)].append(record)
    return {
        county_key: tuple(
            sorted(matches, key=lambda record: (record.zip_code, record.city))
        )
        for county_key, matches in by_county.items()
    }


def _build_city_index(
    records: tuple[ZipCodeRecord, ...],
) -> dict[str, tuple[ZipCodeRecord, ...]]:
    by_city: defaultdict[str, list[ZipCodeRecord]] = defaultdict(list)
    for record in records:
        by_city[normalize_city_key(record.city)].append(record)
    return {
        city_key: tuple(
            sorted(matches, key=lambda record: (record.zip_code, record.county))
        )
        for city_key, matches in by_city.items()
    }


_RECORDS = _build_records()
_ZIP_INDEX = _build_zip_index(_RECORDS)
_COUNTY_INDEX = _build_county_index(_RECORDS)
_CITY_INDEX = _build_city_index(_RECORDS)


def get_by_zip(raw_zip: object) -> ZipCodeRecord | None:
    """Return one Utah ZIP-code record for a ZIP code.

    Parameters
    ----------
    raw_zip
        Five-digit ZIP code or ZIP+4 value.

    Returns
    -------
    ZipCodeRecord | None
        Matching record, or ``None`` when the ZIP code is valid but not in
        the Utah data set.

    Raises
    ------
    ValueError
        If ``raw_zip`` is malformed.
    AmbiguousZipCodeError
        If the ZIP code maps to multiple distinct records.

    Examples
    --------
    >>> get_by_zip("84101").county
    'Salt Lake County'
    >>> get_by_zip("99999") is None
    True
    """

    zip_code = normalize_zip_code(raw_zip)
    matches = _ZIP_INDEX.get(zip_code, ())
    if not matches:
        return None
    if len(matches) > 1:
        raise AmbiguousZipCodeError(
            f"ZIP code {zip_code} has {len(matches)} matching records"
        )
    return matches[0]


def get_all_by_zip(raw_zip: object) -> tuple[ZipCodeRecord, ...]:
    """Return all Utah ZIP-code records for a ZIP code.

    Parameters
    ----------
    raw_zip
        Five-digit ZIP code or ZIP+4 value.

    Returns
    -------
    tuple[ZipCodeRecord, ...]
        All matching records, or an empty tuple when the ZIP code is valid
        but not present.

    Examples
    --------
    >>> get_all_by_zip("84101")[0].city
    'Salt Lake City'
    """

    zip_code = normalize_zip_code(raw_zip)
    return _ZIP_INDEX.get(zip_code, ())


def is_utah_zip(raw_zip: object) -> bool:
    """Return whether a ZIP code is present in the Utah data set.

    Parameters
    ----------
    raw_zip
        ZIP-code value supplied by a caller.

    Returns
    -------
    bool
        ``True`` when the value normalizes to a known Utah ZIP code.

    Examples
    --------
    >>> is_utah_zip("84101")
    True
    >>> is_utah_zip("99999")
    False
    """

    try:
        zip_code = normalize_zip_code(raw_zip)
    except ValueError:
        return False
    return zip_code in _ZIP_INDEX


def list_counties() -> tuple[str, ...]:
    """Return supported Utah counties sorted by public county name.

    Returns
    -------
    tuple[str, ...]
        County names with the ``County`` suffix.

    Examples
    --------
    >>> "Salt Lake County" in list_counties()
    True
    """

    return tuple(sorted({record.county for record in _RECORDS}))


def get_by_county(county: str) -> tuple[ZipCodeRecord, ...]:
    """Return all ZIP-code records for a Utah county.

    Parameters
    ----------
    county
        County name with or without the ``County`` suffix.

    Returns
    -------
    tuple[ZipCodeRecord, ...]
        Matching records sorted by ZIP code and city.

    Examples
    --------
    >>> get_by_county("Salt Lake")[0].county
    'Salt Lake County'
    """

    return _COUNTY_INDEX.get(normalize_county_key(county), ())


def get_by_city(city: str) -> tuple[ZipCodeRecord, ...]:
    """Return all ZIP-code records for a city or postal place name.

    Parameters
    ----------
    city
        City query matched case-insensitively.

    Returns
    -------
    tuple[ZipCodeRecord, ...]
        Matching records sorted by ZIP code and county.

    Examples
    --------
    >>> get_by_city("provo")[0].city
    'Provo'
    """

    return _CITY_INDEX.get(normalize_city_key(city), ())
