"""Command line entry point for the line counter."""

import argparse
import json
from pathlib import Path

from .classify import BLANK, CODE, COMMENT, classify, spec_for

DEFAULT_EXTS = ("py", "sh")
SKIP_DIRS = {
    ".git",
    ".hg",
    ".svn",
    "__pycache__",
    ".mypy_cache",
    ".venv",
    "venv",
    "node_modules",
    "build",
    "dist",
}


class FileStats:
    """Line counts for one file."""

    __slots__ = ("path", "code", "comment", "blank")

    def __init__(self, path):
        self.path = path
        self.code = 0
        self.comment = 0
        self.blank = 0

    @property
    def total(self):
        return self.code + self.comment + self.blank

    def as_dict(self):
        return {
            "path": str(self.path),
            "code": self.code,
            "comment": self.comment,
            "blank": self.blank,
            "total": self.total,
        }


def parse_exts(value):
    """Turn a value such as py,.sh, sh into a tuple of extensions."""
    parts = [part.strip().lstrip(".").lower() for part in value.split(",")]
    exts = [part for part in parts if part]
    if not exts:
        raise argparse.ArgumentTypeError("at least one extension is required")
    unknown = [ext for ext in exts if spec_for(ext) is None]
    if unknown:
        raise argparse.ArgumentTypeError("unsupported extension: " + ", ".join(unknown))
    return tuple(dict.fromkeys(exts))


def iter_files(root, exts, skip_dirs=SKIP_DIRS):
    """Yield files under root whose extension is selected."""
    root = Path(root)
    if root.is_file():
        if root.suffix.lstrip(".").lower() in exts:
            yield root
        return
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if any(part in skip_dirs for part in path.parts):
            continue
        if path.suffix.lstrip(".").lower() in exts:
            yield path


def count_file(path, spec):
    stats = FileStats(path)
    in_block = False
    with path.open("r", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            kind, in_block = classify(line, spec, in_block)
            if kind == CODE:
                stats.code += 1
            elif kind == COMMENT:
                stats.comment += 1
            else:
                stats.blank += 1
    return stats


def count_tree(root, exts):
    results = []
    for path in iter_files(root, exts):
        spec = spec_for(path.suffix.lstrip("."))
        if spec is None:
            continue
        results.append(count_file(path, spec))
    return results


def summarize(results):
    totals = {"files": len(results), "code": 0, "comment": 0, "blank": 0}
    for stats in results:
        totals["code"] += stats.code
        totals["comment"] += stats.comment
        totals["blank"] += stats.blank
    return totals


def format_table(results, totals, limit=None):
    rows = sorted(results, key=lambda stats: (-stats.code, str(stats.path)))
    if limit is not None:
        rows = rows[:limit]
    width = max([len(str(stats.path)) for stats in rows] + [4])
    header = f"{'file':<{width}}  {'code':>6}  {'comment':>7}  {'blank':>5}"
    lines = [header, "-" * len(header)]
    for stats in rows:
        lines.append(
            f"{str(stats.path):<{width}}  {stats.code:>6}  {stats.comment:>7}  {stats.blank:>5}"
        )
    lines.append(
        f"{'total':<{width}}  {totals['code']:>6}  {totals['comment']:>7}  {totals['blank']:>5}"
    )
    return "\n".join(lines)


def build_parser():
    parser = argparse.ArgumentParser(
        prog="linecount",
        description="Count code, comment and blank lines for selected extensions.",
    )
    parser.add_argument("path", nargs="?", default=".", help="file or directory to scan")
    parser.add_argument(
        "--ext",
        type=parse_exts,
        default=DEFAULT_EXTS,
        help="comma separated extensions, for example py,sh",
    )
    parser.add_argument("--json", action="store_true", help="print machine readable output")
    parser.add_argument(
        "--top",
        type=int,
        default=0,
        metavar="N",
        help="show only the N files with the most code",
    )
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    root = Path(args.path)
    if not root.exists():
        parser.error("path does not exist: " + str(root))
    results = count_tree(root, args.ext)
    totals = summarize(results)
    if args.json:
        payload = {
            "root": str(root),
            "extensions": list(args.ext),
            "totals": totals,
            "files": [stats.as_dict() for stats in sorted(results, key=lambda item: str(item.path))],
        }
        print(json.dumps(payload, indent=2))
    else:
        limit = args.top if args.top > 0 else None
        print(format_table(results, totals, limit))
    return 0 if results else 1
