from __future__ import annotations

from dataclasses import FrozenInstanceError, asdict

import pytest

from utahzip.models import ZipCodeRecord


def test_zip_code_record_has_expected_fields(salt_lake_record: ZipCodeRecord) -> None:
    assert asdict(salt_lake_record) == {
        "zip_code": "84101",
        "city": "Salt Lake City",
        "state": "UT",
        "county": "Salt Lake County",
        "source_city": "Salt Lake City",
    }


def test_zip_code_record_is_immutable(salt_lake_record: ZipCodeRecord) -> None:
    with pytest.raises(FrozenInstanceError):
        setattr(salt_lake_record, "city", "Murray")


def test_zip_code_record_uses_slots(salt_lake_record: ZipCodeRecord) -> None:
    assert not hasattr(salt_lake_record, "__dict__")


def test_zip_code_record_is_json_friendly(salt_lake_record: ZipCodeRecord) -> None:
    assert all(isinstance(value, str) for value in asdict(salt_lake_record).values())
