from __future__ import annotations

import argparse
from dataclasses import asdict
import json
import logging
from pathlib import Path
import sys
from typing import TextIO, Sequence

from utahzip.ingest import write_data_module
from utahzip.lookup import get_by_city, get_by_county, get_by_zip
from utahzip.models import ZipCodeRecord


def main(argv: Sequence[str] | None = None) -> int:
    """Run the Utah ZIP command-line interface.

    Parameters
    ----------
    argv
        Command arguments without the executable name.

    Returns
    -------
    int
        Process-style exit code.

    Examples
    --------
    >>> main(["lookup", "84101"])
    {"city": "Salt Lake City", "county": "Salt Lake County", "source_city": "Salt Lake City", "state": "UT", "zip_code": "84101"}
    0
    """

    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "lookup":
        return _lookup(args.zip_code)
    if args.command == "county":
        _write_json([asdict(record) for record in get_by_county(args.county)])
        return 0
    if args.command == "city":
        _write_json([asdict(record) for record in get_by_city(args.city)])
        return 0
    if args.command == "refresh-data":
        return _refresh_data(args.output, verbose=args.verbose)

    parser.error("missing command")
    return 2


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="utahzip")
    subparsers = parser.add_subparsers(dest="command")

    lookup_parser = subparsers.add_parser("lookup")
    lookup_parser.add_argument("zip_code")

    county_parser = subparsers.add_parser("county")
    county_parser.add_argument("county")

    city_parser = subparsers.add_parser("city")
    city_parser.add_argument("city")

    refresh_parser = subparsers.add_parser("refresh-data")
    refresh_parser.add_argument("--verbose", action="store_true")
    refresh_parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).with_name("_data.py"),
    )

    return parser


def _lookup(zip_code: str) -> int:
    try:
        record = get_by_zip(zip_code)
    except ValueError as error:
        _write_json({"error": str(error)}, stream=sys.stderr)
        return 2

    if record is None:
        _write_json(None)
        return 1
    _write_json_record(record)
    return 0


def _refresh_data(output_path: Path, *, verbose: bool) -> int:
    if verbose:
        logging.basicConfig(level=logging.INFO)
    write_data_module(output_path)
    _write_json({"output_path": str(output_path)})
    return 0


def _write_json_record(record: ZipCodeRecord) -> None:
    _write_json(asdict(record))


def _write_json(payload: object, *, stream: TextIO | None = None) -> None:
    output_stream = stream or sys.stdout
    print(json.dumps(payload, sort_keys=True), file=output_stream)


if __name__ == "__main__":
    raise SystemExit(main())
