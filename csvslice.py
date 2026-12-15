#!/usr/bin/env python3
'''Filter CSV rows with equality predicates and project selected columns.'''

import argparse
import csv
import sys
from pathlib import Path
from typing import Iterable, Sequence


class SliceError(ValueError):
    '''Raised when arguments or CSV structure are invalid.'''


def parse_where(values: Sequence[str]) -> list[tuple[str, str]]:
    predicates: list[tuple[str, str]] = []
    for raw in values:
        if '=' not in raw:
            raise SliceError(f'predicate must be key=value: {raw!r}')
        key, value = raw.split('=', 1)
        key = key.strip()
        if not key:
            raise SliceError('predicate key must not be empty')
        predicates.append((key, value.strip()))
    return predicates


def parse_columns(raw: str | None) -> list[str] | None:
    if raw is None:
        return None
    columns: list[str] = []
    for part in raw.split(','):
        name = part.strip()
        if name and name not in columns:
            columns.append(name)
    if not columns:
        raise SliceError('--columns must name at least one column')
    return columns


def resolve_columns(fieldnames: Sequence[str], requested: list[str] | None) -> list[str]:
    if requested is None:
        return list(fieldnames)
    missing = [name for name in requested if name not in fieldnames]
    if missing:
        raise SliceError('unknown column(s): ' + ', '.join(missing))
    return requested


def validate_predicates(fieldnames: Sequence[str], predicates: Iterable[tuple[str, str]]) -> None:
    missing = [key for key, _ in predicates if key not in fieldnames]
    if missing:
        raise SliceError('unknown predicate column(s): ' + ', '.join(sorted(set(missing))))


def row_matches(row: dict[str, str], predicates: Iterable[tuple[str, str]]) -> bool:
    return all(row.get(key) == value for key, value in predicates)


def run(path: Path, predicates: list[tuple[str, str]], requested: list[str] | None, out) -> int:
    with path.open('r', encoding='utf-8-sig', newline='') as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise SliceError('input CSV has no header row')
        fieldnames = list(reader.fieldnames)
        columns = resolve_columns(fieldnames, requested)
        validate_predicates(fieldnames, predicates)
        writer = csv.DictWriter(out, fieldnames=columns, extrasaction='ignore', lineterminator='\n')
        writer.writeheader()
        count = 0
        for row in reader:
            if row_matches(row, predicates):
                writer.writerow({name: row.get(name, '') for name in columns})
                count += 1
    return count


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog='csvslice', description='Filter CSV rows and project columns.')
    parser.add_argument('path', type=Path, help='input CSV file')
    parser.add_argument('--where', action='append', default=[], metavar='KEY=VALUE', help='equality predicate; repeat for AND')
    parser.add_argument('--columns', metavar='A,B', help='comma-separated output columns')
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        predicates = parse_where(args.where)
        columns = parse_columns(args.columns)
        run(args.path, predicates, columns, sys.stdout)
    except (OSError, SliceError, csv.Error) as exc:
        print(f'csvslice: {exc}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
