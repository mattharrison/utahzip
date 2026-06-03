from __future__ import annotations

from utahzip import get_all_by_zip, get_by_city, get_by_county, get_by_zip, is_utah_zip


def test_readme_zip_lookup_example() -> None:
    record = get_by_zip("84101")
    assert record is not None
    assert record.city == "Salt Lake City"
    assert record.state == "UT"
    assert record.county == "Salt Lake County"


def test_readme_zip_plus_four_example() -> None:
    record = get_by_zip("84770-1234")
    assert record is not None
    assert record.city == "Saint George"
    assert record.county == "Washington County"


def test_readme_county_city_and_boolean_examples() -> None:
    county_records = get_by_county("Salt Lake")
    assert county_records
    assert county_records[0].county == "Salt Lake County"

    city_records = get_by_city("Provo")
    assert {record.zip_code for record in city_records} >= {"84601", "84602"}

    assert is_utah_zip("84043")
    assert is_utah_zip("84043-1234")
    assert not is_utah_zip("99999")


def test_readme_not_found_and_ambiguity_examples() -> None:
    assert get_by_zip("99999") is None

    try:
        get_by_zip("abcde")
    except ValueError as error:
        assert "Invalid ZIP code" in str(error)

    records = get_all_by_zip("84101")
    assert len(records) == 1
