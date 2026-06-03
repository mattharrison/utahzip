from __future__ import annotations

import pytest

from utahzip.models import ZipCodeRecord


@pytest.fixture
def salt_lake_record() -> ZipCodeRecord:
    return ZipCodeRecord(
        zip_code="84101",
        city="Salt Lake City",
        state="UT",
        county="Salt Lake County",
        source_city="Salt Lake City",
    )


@pytest.fixture
def sample_source_html() -> str:
    return """
    <html>
      <body>
        <h2>Utah State Zip Codes By County</h2>
        <p>Salt Lake</p>
        <p>84101 Salt Lake City</p>
        <p>84117 Holladay (SLC)</p>
        <p>Utah</p>
        <p>84043 Lehi</p>
        <p>84601 Provo</p>
      </body>
    </html>
    """
