from __future__ import annotations

from utahzip.lookup import get_by_city, get_by_county, list_counties


def test_list_counties_returns_supported_counties_sorted() -> None:
    counties = list_counties()

    assert counties == tuple(sorted(counties))
    assert len(counties) == 29
    assert "Salt Lake County" in counties
    assert "Utah County" in counties


def test_get_by_county_accepts_name_without_suffix() -> None:
    records = get_by_county("Salt Lake")

    assert records
    assert all(record.county == "Salt Lake County" for record in records)
    assert records == tuple(
        sorted(records, key=lambda record: (record.zip_code, record.city))
    )


def test_get_by_county_accepts_case_insensitive_county_suffix() -> None:
    records = get_by_county("utah county")

    assert records
    assert all(record.county == "Utah County" for record in records)
    assert any(record.city == "Lehi" for record in records)


def test_get_by_county_returns_empty_tuple_for_unknown_county() -> None:
    assert get_by_county("No Such County") == ()


def test_get_by_city_accepts_case_insensitive_city_name() -> None:
    records = get_by_city("provo")

    assert records
    assert {record.zip_code for record in records} >= {
        "84601",
        "84602",
        "84603",
        "84604",
        "84605",
        "84606",
    }
    assert all(record.city == "Provo" for record in records)


def test_get_by_city_preserves_source_city_annotations() -> None:
    records = get_by_city("holladay (slc)")

    assert records
    assert records[0].city == "Holladay (SLC)"
    assert records[0].source_city == "Holladay (SLC)"


def test_get_by_city_returns_empty_tuple_for_unknown_city() -> None:
    assert get_by_city("No Such City") == ()
