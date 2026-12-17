# Design notes

The slicer is intentionally a streaming filter. `csv.DictReader` maps each record to the header names, then `row_matches` compares string values. Every `--where` predicate is required, so the combination is a conjunction.

## Parsing rules

- The first row is always treated as the header.
- `--columns` preserves the requested order and removes duplicates.
- Unknown output or predicate columns stop the run before any data rows are written.
- A UTF-8 byte-order mark is accepted through `utf-8-sig`.

## Error model

`SliceError` covers argument and schema problems. `main` catches `OSError`, `SliceError`, and `csv.Error`, writes a short diagnostic to standard error, and returns `2`. Successful runs return `0`, including the no-match case.

## Output

`csv.DictWriter` emits only projected columns and uses `\n` line endings. The header is written even when no record satisfies the predicates.
