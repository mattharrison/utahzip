from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC, datetime
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.request import urlopen
import logging

from utahzip.models import ZipCodeRecord

LOGGER = logging.getLogger(__name__)
SOURCE_URL = "https://secure.utah.gov/datarequest/zipcodes.html"
UTAH_COUNTIES = frozenset(
    {
        "Beaver",
        "Box Elder",
        "Cache",
        "Carbon",
        "Daggett",
        "Davis",
        "Duchesne",
        "Emery",
        "Garfield",
        "Grand",
        "Iron",
        "Juab",
        "Kane",
        "Millard",
        "Morgan",
        "Piute",
        "Rich",
        "Salt Lake",
        "San Juan",
        "Sanpete",
        "Sevier",
        "Summit",
        "Tooele",
        "Uintah",
        "Utah",
        "Wasatch",
        "Washington",
        "Wayne",
        "Weber",
    }
)
ZIP_CITY_RE = re.compile(r"(?P<zip_code>\d{5})\s+(?P<city>.*?)(?=\s+\d{5}\s+|$)")


@dataclass(frozen=True, slots=True)
class SourceParseResult:
    """Parsed Utah.gov ZIP-code source data.

    Parameters
    ----------
    records
        Deduplicated records in source order.
    duplicate_records
        Exact duplicate records removed from ``records``.
    ambiguous_zip_codes
        ZIP codes that map to more than one distinct record.

    Examples
    --------
    >>> result = SourceParseResult(records=(), duplicate_records=(), ambiguous_zip_codes={})
    >>> result.records
    ()
    """

    records: tuple[ZipCodeRecord, ...]
    duplicate_records: tuple[ZipCodeRecord, ...]
    ambiguous_zip_codes: dict[str, tuple[ZipCodeRecord, ...]]


class _TextCollector(HTMLParser):
    """Collect stripped text nodes from simple HTML."""

    def __init__(self) -> None:
        super().__init__()
        self.text_nodes: list[str] = []

    def handle_data(self, data: str) -> None:
        text = " ".join(data.split())
        if text:
            self.text_nodes.append(text)


def parse_utah_zip_html(html: str) -> SourceParseResult:
    """Parse Utah.gov ZIP-code HTML into records.

    Parameters
    ----------
    html
        HTML source from the Utah.gov ZIP-code-by-county page.

    Returns
    -------
    SourceParseResult
        Deduplicated records plus duplicate and ambiguity metadata.

    Examples
    --------
    >>> result = parse_utah_zip_html("<p>Utah</p><p>84043 Lehi</p>")
    >>> result.records[0].county
    'Utah County'
    """

    collector = _TextCollector()
    collector.feed(html)

    current_county: str | None = None
    records: list[ZipCodeRecord] = []
    duplicate_records: list[ZipCodeRecord] = []
    seen_records: set[ZipCodeRecord] = set()

    for text_node in collector.text_nodes:
        if text_node in UTAH_COUNTIES:
            current_county = _format_county(text_node)
            continue

        if current_county is None or not any(char.isdigit() for char in text_node):
            continue

        for match in ZIP_CITY_RE.finditer(text_node):
            city = match.group("city").strip()
            if not city:
                continue
            record = ZipCodeRecord(
                zip_code=match.group("zip_code"),
                city=city,
                state="UT",
                county=current_county,
                source_city=city,
            )
            if record in seen_records:
                duplicate_records.append(record)
                continue
            seen_records.add(record)
            records.append(record)

    return SourceParseResult(
        records=tuple(records),
        duplicate_records=tuple(duplicate_records),
        ambiguous_zip_codes=_find_ambiguous_zip_codes(records),
    )


def fetch_source_html(source_url: str = SOURCE_URL) -> str:
    """Fetch the Utah.gov source HTML.

    Parameters
    ----------
    source_url
        URL to fetch.

    Returns
    -------
    str
        Decoded HTML text.

    Examples
    --------
    >>> SOURCE_URL.startswith("https://secure.utah.gov/")
    True
    """

    LOGGER.info("Fetching Utah ZIP source data from %s", source_url)
    try:
        with urlopen(source_url, timeout=30) as response:  # noqa: S310
            return response.read().decode("utf-8")
    except Exception:
        LOGGER.exception("Failed to fetch Utah ZIP source data from %s", source_url)
        raise


def render_data_module(
    result: SourceParseResult,
    *,
    generated_at: datetime,
    source_url: str = SOURCE_URL,
) -> str:
    """Render parsed source data as a deterministic Python module.

    Parameters
    ----------
    result
        Parsed source records.
    generated_at
        Timestamp to write into the generated module.
    source_url
        Source URL to record in generated metadata.

    Returns
    -------
    str
        Python module source.

    Examples
    --------
    >>> result = parse_utah_zip_html("<p>Utah</p><p>84043 Lehi</p>")
    >>> "84043" in render_data_module(
    ...     result,
    ...     generated_at=datetime(2026, 6, 3, tzinfo=UTC),
    ... )
    True
    """

    sorted_rows = sorted(
        (
            (
                record.zip_code,
                record.city,
                record.state,
                record.county,
                record.source_city,
            )
            for record in result.records
        ),
        key=lambda row: (row[0], row[3], row[1]),
    )
    lines = [
        "from __future__ import annotations",
        "",
        "# Generated by utahzip.ingest. Do not edit by hand.",
        f'DATA_SOURCE_URL = "{source_url}"',
        f'GENERATED_AT = "{generated_at.astimezone(UTC).isoformat()}"',
        "RAW_RECORDS = (",
    ]
    lines.extend(f"    {_format_row(row)}," for row in sorted_rows)
    lines.extend([")", ""])
    return "\n".join(lines)


def write_data_module(
    output_path: Path,
    *,
    source_url: str = SOURCE_URL,
    generated_at: datetime | None = None,
) -> None:
    """Fetch, parse, and write the generated static data module.

    Parameters
    ----------
    output_path
        Path where the generated Python module should be written.
    source_url
        Source URL to fetch.
    generated_at
        Optional timestamp for reproducible tests.
    """

    html = fetch_source_html(source_url)
    result = parse_utah_zip_html(html)
    timestamp = generated_at or datetime.now(UTC)
    rendered = render_data_module(
        result,
        generated_at=timestamp,
        source_url=source_url,
    )
    LOGGER.info("Writing %s Utah ZIP records to %s", len(result.records), output_path)
    output_path.write_text(rendered, encoding="utf-8")


def main() -> None:
    """Regenerate package data from the Utah.gov source page."""

    output_path = Path(__file__).with_name("_data.py")
    write_data_module(output_path)


def _format_county(county: str) -> str:
    return f"{county} County"


def _format_row(row: tuple[str, str, str, str, str]) -> str:
    quoted_values = ", ".join(_quote(value) for value in row)
    return f"({quoted_values})"


def _quote(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def _find_ambiguous_zip_codes(
    records: list[ZipCodeRecord],
) -> dict[str, tuple[ZipCodeRecord, ...]]:
    by_zip_code: defaultdict[str, list[ZipCodeRecord]] = defaultdict(list)
    for record in records:
        by_zip_code[record.zip_code].append(record)

    return {
        zip_code: tuple(matches)
        for zip_code, matches in by_zip_code.items()
        if len(matches) > 1
    }


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
