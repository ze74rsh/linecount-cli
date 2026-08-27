# linecount-cli

Counting lines in a mixed Python and shell repository is easy to get wrong: a
docstring is not a comment, a shebang is not code, and blank lines matter when
you are tracking how much of a file is actually doing something.

This tool walks a directory, classifies every line as code, comment or blank,
and prints a per-file table plus totals.

## Behaviour

- Extensions are selected with `--ext py,sh`; a leading dot is optional.
- Python docstrings, single or multi line, count as comments.
- Hash languages treat `#` at any indentation as a comment.
- C style `//` and `/* ... */` blocks are supported for js, ts, go, rs and c.
- Directories such as `.git`, `node_modules`, `.venv`, `build` and `__pycache__` are skipped.
- Undecodable bytes are read with replacement characters instead of raising.
- The command exits 1 when no matching files are found, which keeps scripts honest.

## Usage

```console
$ linecount linecount/ --ext py
file                    code  comment  blank
--------------------  ------  -------  -----
linecount/classify.py     20        6      4
linecount/cli.py          74       14     18
total                     94       20     22
```

Machine readable output for dashboards:

```console
$ linecount . --ext py --json | head -n 8
```

`--top N` limits the table to the N files with the most code while keeping the
totals honest.

## Caveats

- Classification is lexical: a `#` inside a string literal still counts as code
  because the line does not start with the marker.
- Files that mix languages, such as heredocs with embedded SQL, are classified
  with the rules of their extension only.
- Encoding detection is intentionally simple: UTF-8 with replacement.

## Tests

```console
$ python -m unittest discover -s tests
```
