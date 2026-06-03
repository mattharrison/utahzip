from __future__ import annotations

from utahzip.ingest import parse_utah_zip_html


def test_parse_utah_zip_html_extracts_county_zip_and_city(
    sample_source_html: str,
) -> None:
    result = parse_utah_zip_html(sample_source_html)

    assert [record.zip_code for record in result.records] == [
        "84101",
        "84117",
        "84043",
        "84601",
    ]
    assert result.records[0].city == "Salt Lake City"
    assert result.records[0].county == "Salt Lake County"
    assert result.records[0].state == "UT"
    assert result.records[1].city == "Holladay (SLC)"
    assert result.records[2].county == "Utah County"


def test_parse_utah_zip_html_handles_multiple_rows_in_one_text_node() -> None:
    html = """
    <html>
      <body>
        <p>Cache</p>
        <p>84319 Hyrum 84320 Lewiston</p>
      </body>
    </html>
    """

    result = parse_utah_zip_html(html)

    assert [(record.zip_code, record.city) for record in result.records] == [
        ("84319", "Hyrum"),
        ("84320", "Lewiston"),
    ]


def test_parse_utah_zip_html_deduplicates_identical_records() -> None:
    html = """
    <html>
      <body>
        <p>Uintah</p>
        <p>84078 Vernal</p>
        <p>84078 Vernal</p>
      </body>
    </html>
    """

    result = parse_utah_zip_html(html)

    assert [(record.zip_code, record.city) for record in result.records] == [
        ("84078", "Vernal"),
    ]
    assert [(record.zip_code, record.city) for record in result.duplicate_records] == [
        ("84078", "Vernal"),
    ]


def test_parse_utah_zip_html_reports_ambiguous_zip_codes() -> None:
    html = """
    <html>
      <body>
        <p>Salt Lake</p>
        <p>84020 Draper</p>
        <p>Utah</p>
        <p>84020 Draper</p>
      </body>
    </html>
    """

    result = parse_utah_zip_html(html)

    assert result.ambiguous_zip_codes == {
        "84020": (
            result.records[0],
            result.records[1],
        )
    }
