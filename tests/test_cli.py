from __future__ import annotations

import json
from pathlib import Path

from utahzip.cli import main


def test_cli_lookup_outputs_json(capsys) -> None:
    exit_code = main(["lookup", "84101"])

    assert exit_code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["zip_code"] == "84101"
    assert payload["city"] == "Salt Lake City"
    assert payload["county"] == "Salt Lake County"


def test_cli_county_outputs_records(capsys) -> None:
    exit_code = main(["county", "Salt Lake"])

    assert exit_code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload[0]["county"] == "Salt Lake County"


def test_cli_city_outputs_records(capsys) -> None:
    exit_code = main(["city", "Provo"])

    assert exit_code == 0
    payload = json.loads(capsys.readouterr().out)
    assert {record["zip_code"] for record in payload} >= {"84601", "84602"}


def test_cli_lookup_invalid_input_outputs_error(capsys) -> None:
    exit_code = main(["lookup", "abcde"])

    assert exit_code == 2
    payload = json.loads(capsys.readouterr().err)
    assert payload["error"] == "Invalid ZIP code: 'abcde'"


def test_cli_refresh_data_uses_verbose_logging(
    monkeypatch,
    capsys,
    tmp_path: Path,
) -> None:
    calls: list[Path] = []

    def fake_write_data_module(output_path: Path) -> None:
        calls.append(output_path)

    monkeypatch.setattr("utahzip.cli.write_data_module", fake_write_data_module)

    exit_code = main(
        ["refresh-data", "--verbose", "--output", str(tmp_path / "_data.py")]
    )

    assert exit_code == 0
    assert calls == [tmp_path / "_data.py"]
    payload = json.loads(capsys.readouterr().out)
    assert payload["output_path"] == str(tmp_path / "_data.py")
