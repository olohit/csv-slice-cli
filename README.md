# csv-slice-cli

CSV Column Slicer filters rows by repeated equality predicates and projects a chosen set of columns. It reads a header row, compares values as strings, and writes standard CSV to standard output.

## Quick start

Given `data.csv`:

```csv
id,name,status,team
1,Ada,active,core
2,Grace,active,core
3,Linus,paused,infra
```

Run:

```sh
python csvslice.py data.csv --where status=active --columns id,name
```

Output:

```csv
id,name
1,Ada
2,Grace
```

Predicates are combined with AND. Omit `--columns` to keep the original schema.

## Options

| Option | Meaning |
| --- | --- |
| `path` | Input CSV file. Required. |
| `--where KEY=VALUE` | Equality predicate. Repeat to require every predicate. |
| `--columns A,B` | Output columns in the requested order. Duplicates are removed. |
| `-h`, `--help` | Show usage and exit. |

Exit status is `0` on success and `2` for invalid arguments, unknown columns, unreadable input, or malformed CSV.

## Semantics

- Values are compared as strings after the CSV reader has parsed quoting and embedded delimiters.
- A missing predicate column is an error, not an empty match.
- Output order follows the input row order.
- The header is always written, even when no rows match.
- UTF-8 input with an optional byte-order mark is accepted.

## Project layout

```text
csvslice.py              command-line implementation
tests/test_csvslice.py   unit and CLI tests
docs/design.md           parsing and error-handling notes
pyproject.toml           project metadata
```

## Development and tests

The implementation uses only the Python standard library.

```sh
python -m unittest discover -s tests -v
python -m py_compile csvslice.py
```

To work from a clone:

```sh
git clone https://github.com/olohit/csv-slice-cli.git
cd csv-slice-cli
python csvslice.py data.csv --where team=core --columns id,status
```

## Limitations

The slicer does not evaluate expressions, compare numbers, or sort rows. It is intended for small and medium files that fit comfortably in memory during row streaming; the writer emits rows as they are read.

## License

MIT. See `LICENSE`.
