from __future__ import annotations

from datetime import UTC, datetime

from utahzip.ingest import (
    SOURCE_URL,
    parse_utah_zip_html,
    render_data_module,
)


def test_render_data_module_is_deterministic(sample_source_html: str) -> None:
    result = parse_utah_zip_html(sample_source_html)
    generated_at = datetime(2026, 6, 3, 12, 0, tzinfo=UTC)

    rendered_once = render_data_module(result, generated_at=generated_at)
    rendered_twice = render_data_module(result, generated_at=generated_at)

    assert rendered_once == rendered_twice
    assert (
        'DATA_SOURCE_URL = "https://secure.utah.gov/datarequest/zipcodes.html"'
        in rendered_once
    )
    assert 'GENERATED_AT = "2026-06-03T12:00:00+00:00"' in rendered_once
    assert (
        '("84101", "Salt Lake City", "UT", "Salt Lake County", "Salt Lake City")'
        in rendered_once
    )


def test_static_data_invariants() -> None:
    from utahzip._data import DATA_SOURCE_URL, GENERATED_AT, RAW_RECORDS

    assert DATA_SOURCE_URL == SOURCE_URL
    assert GENERATED_AT
    assert RAW_RECORDS == tuple(
        sorted(RAW_RECORDS, key=lambda row: (row[0], row[3], row[1]))
    )
    assert len(RAW_RECORDS) > 200

    for row in RAW_RECORDS:
        zip_code, city, state, county, source_city = row
        assert len(row) == 5
        assert zip_code.isdigit()
        assert len(zip_code) == 5
        assert city
        assert state == "UT"
        assert county.endswith(" County")
        assert source_city
