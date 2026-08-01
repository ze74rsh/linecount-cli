"""Line classification rules for the supported languages."""

from dataclasses import dataclass

BLANK = "blank"
COMMENT = "comment"
CODE = "code"


@dataclass(frozen=True)
class LangSpec:
    """Comment syntax for one file extension."""

    line_comment: str
    block_start: str = ""
    block_end: str = ""


SPECS = {
    "py": LangSpec("#", '"""', '"""'),
    "sh": LangSpec("#"),
    "bash": LangSpec("#"),
    "rb": LangSpec("#"),
    "js": LangSpec("//", "/*", "*/"),
    "ts": LangSpec("//", "/*", "*/"),
    "go": LangSpec("//", "/*", "*/"),
    "rs": LangSpec("//", "/*", "*/"),
    "c": LangSpec("//", "/*", "*/"),
    "css": LangSpec("", "/*", "*/"),
    "sql": LangSpec("--", "/*", "*/"),
}


def spec_for(ext):
    """Return the comment rules for an extension, or None when unsupported."""
    if not ext:
        return None
    return SPECS.get(ext.lower())


def classify(line, spec, in_block=False):
    """Return (kind, in_block) for a single source line."""
    text = line.strip()
    if in_block:
        if spec.block_end and spec.block_end in text:
            rest = text.split(spec.block_end, 1)[1].strip()
            return (CODE if rest else COMMENT), False
        return COMMENT, True
    if not text:
        return BLANK, False
    if spec.block_start and text.startswith(spec.block_start):
        body = text[len(spec.block_start):]
        if spec.block_end and spec.block_end in body:
            rest = body.split(spec.block_end, 1)[1].strip()
            return (CODE if rest else COMMENT), False
        return COMMENT, True
    if spec.line_comment and text.startswith(spec.line_comment):
        return COMMENT, False
    return CODE, False
