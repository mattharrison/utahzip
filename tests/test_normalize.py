from __future__ import annotations

import pytest

from utahzip.normalize import normalize_zip_code


@pytest.mark.parametrize(
    ("raw_zip", "expected"),
    [
        ("84043", "84043"),
        (" 84043 ", "84043"),
        ("84043-1234", "84043"),
        (84043, "84043"),
    ],
)
def test_normalize_zip_code_accepts_supported_values(
    raw_zip: object, expected: str
) -> None:
    assert normalize_zip_code(raw_zip) == expected


@pytest.mark.parametrize(
    "raw_zip",
    [
        "",
        " ",
        "8404",
        "840430",
        "84043-123",
        "84043-12345",
        "84043 1234",
        "abcde",
        object(),
    ],
)
def test_normalize_zip_code_rejects_invalid_values(raw_zip: object) -> None:
    with pytest.raises(ValueError, match="Invalid ZIP code"):
        normalize_zip_code(raw_zip)
