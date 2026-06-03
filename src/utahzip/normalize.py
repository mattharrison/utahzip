from __future__ import annotations

import re

ZIP_CODE_RE = re.compile(r"^\d{5}$")
ZIP_PLUS_FOUR_RE = re.compile(r"^(\d{5})-\d{4}$")


def normalize_zip_code(raw_zip: object) -> str:
    """Normalize a supported ZIP-code input to five digits.

    Parameters
    ----------
    raw_zip
        ZIP-code value supplied by a caller.

    Returns
    -------
    str
        Normalized five-digit ZIP code.

    Raises
    ------
    ValueError
        If the input is not a five-digit ZIP code or ZIP+4 value.

    Examples
    --------
    >>> normalize_zip_code(" 84101 ")
    '84101'
    >>> normalize_zip_code("84101-1234")
    '84101'
    >>> normalize_zip_code(84101)
    '84101'
    """

    if isinstance(raw_zip, bool):
        raise ValueError(f"Invalid ZIP code: {raw_zip!r}")

    if isinstance(raw_zip, int):
        candidate = str(raw_zip)
    elif isinstance(raw_zip, str):
        candidate = raw_zip.strip()
    else:
        raise ValueError(f"Invalid ZIP code: {raw_zip!r}")

    if ZIP_CODE_RE.fullmatch(candidate):
        return candidate

    zip_plus_four_match = ZIP_PLUS_FOUR_RE.fullmatch(candidate)
    if zip_plus_four_match is not None:
        return zip_plus_four_match.group(1)

    raise ValueError(f"Invalid ZIP code: {raw_zip!r}")


def normalize_county_key(county: str) -> str:
    """Normalize a county query for case-insensitive lookup.

    Parameters
    ----------
    county
        County name with or without the ``County`` suffix.

    Returns
    -------
    str
        Normalized county lookup key.

    Examples
    --------
    >>> normalize_county_key("Salt Lake County")
    'salt lake'
    >>> normalize_county_key(" salt lake ")
    'salt lake'
    """

    normalized = _normalize_text_key(county)
    suffix = " county"
    if normalized.endswith(suffix):
        return normalized[: -len(suffix)].strip()
    return normalized


def normalize_city_key(city: str) -> str:
    """Normalize a city query for case-insensitive lookup.

    Parameters
    ----------
    city
        City or source city text.

    Returns
    -------
    str
        Normalized city lookup key.

    Examples
    --------
    >>> normalize_city_key("Holladay (SLC)")
    'holladay (slc)'
    """

    return _normalize_text_key(city)


def _normalize_text_key(value: str) -> str:
    return " ".join(value.strip().casefold().split())
