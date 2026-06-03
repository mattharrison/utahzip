from __future__ import annotations


def test_documented_public_imports_work() -> None:
    from utahzip import (
        AmbiguousZipCodeError,
        ZipCodeRecord,
        get_all_by_zip,
        get_by_city,
        get_by_county,
        get_by_zip,
        is_utah_zip,
        list_counties,
    )

    record = get_by_zip("84101")
    assert record is not None
    assert record.city == "Salt Lake City"
    assert get_all_by_zip("84101")[0].county == "Salt Lake County"
    assert get_by_county("Salt Lake")
    assert get_by_city("Provo")
    assert is_utah_zip("84043")
    assert "Utah County" in list_counties()
    assert ZipCodeRecord.__name__ == "ZipCodeRecord"
    assert issubclass(AmbiguousZipCodeError, ValueError)


def test_public_all_matches_documented_exports() -> None:
    import utahzip

    assert set(utahzip.__all__) == {
        "AmbiguousZipCodeError",
        "ZipCodeRecord",
        "get_all_by_zip",
        "get_by_city",
        "get_by_county",
        "get_by_zip",
        "is_utah_zip",
        "list_counties",
    }
