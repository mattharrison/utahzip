from __future__ import annotations

import pytest

from utahzip.lookup import get_all_by_zip, get_by_zip, is_utah_zip
from utahzip.models import AmbiguousZipCodeError, ZipCodeRecord


def test_get_by_zip_returns_record_for_known_zip() -> None:
    record = get_by_zip("84101")

    assert record is not None
    assert record.zip_code == "84101"
    assert record.city == "Salt Lake City"
    assert record.state == "UT"
    assert record.county == "Salt Lake County"


@pytest.mark.parametrize(
    ("raw_zip", "expected_city", "expected_county"),
    [
        (" 84043 ", "Lehi", "Utah County"),
        ("84532", "Moab", "Grand County"),
        ("84010-2002", "Bountiful", "Davis County"),
        ("84770-1234", "Saint George", "Washington County"),
    ],
)
def test_get_by_zip_normalizes_supported_inputs(
    raw_zip: str,
    expected_city: str,
    expected_county: str,
) -> None:
    record = get_by_zip(raw_zip)

    assert record is not None
    assert record.city == expected_city
    assert record.county == expected_county


def test_get_by_zip_returns_none_for_unknown_valid_zip() -> None:
    assert get_by_zip("99999") is None


def test_get_by_zip_raises_for_invalid_zip() -> None:
    with pytest.raises(ValueError, match="Invalid ZIP code"):
        get_by_zip("abcde")


def test_get_all_by_zip_returns_all_matches() -> None:
    records = get_all_by_zip("84101")

    assert len(records) == 1
    assert records[0].city == "Salt Lake City"


def test_get_by_zip_raises_for_ambiguous_zip(monkeypatch: pytest.MonkeyPatch) -> None:
    import utahzip.lookup as lookup

    matches = (
        ZipCodeRecord("84020", "Draper", "UT", "Salt Lake County", "Draper"),
        ZipCodeRecord("84020", "Draper", "UT", "Utah County", "Draper"),
    )
    monkeypatch.setattr(lookup, "_ZIP_INDEX", {"84020": matches})

    with pytest.raises(AmbiguousZipCodeError, match="84020"):
        get_by_zip("84020")

    assert get_all_by_zip("84020") == matches


@pytest.mark.parametrize("raw_zip", ["84101", "84101-1234", 84101])
def test_is_utah_zip_returns_true_for_known_zip(raw_zip: object) -> None:
    assert is_utah_zip(raw_zip)


@pytest.mark.parametrize("raw_zip", ["99999", "abcde", "8410", "84101-123"])
def test_is_utah_zip_returns_false_for_unknown_or_invalid_zip(raw_zip: object) -> None:
    assert not is_utah_zip(raw_zip)
