#!/usr/bin/env python3
"""Validate the Splunk spec review note (data/splunk-109/spec-review.md).

Checks:
  * Every citation `file:LINE` (current tree) or `file@REF:LINE` (git ref,
    for example a version tag) names an existing file and an in-range line.
  * In every markdown table row whose first cell starts with a backticked
    setting name, each citation in the last cell must point inside that
    setting's block: the nearest setting or stanza line at or above the cited
    line must define that setting (a mention elsewhere does not count).
  * The six required sections are present.
  * Prose (outside code spans) has no em or en dashes, no Oxford commas and
    no common American spellings.

Usage: check_note.py [--strict] NOTE [REPO_ROOT]
Exit status 0 when clean, 1 when any error is found.
Without --strict, citations to a git ref that is not available locally are
reported as warnings instead of errors.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

CITE_RE = re.compile(
    r"`(?P<file>[A-Za-z0-9_.\-]+\.(?:conf|spec|xml|cfg))"
    r"(?:@(?P<ref>[A-Za-z0-9_.\-]+))?:(?P<line>\d+)`"
)
CODE_RE = re.compile(r"`[^`]*`")
REQUIRED_SECTIONS = [
    r"^## 1\. New \.conf files and new settings",
    r"^## 2\. Removed or deprecated settings",
    r"^## 3\. Changed defaults and behaviour",
    r"^## 4\. Security-relevant changes",
    r"^## 5\. The 10 most interesting changes for app developers",
    r"^## 6\. Re-test checklist",
]
AMERICAN = [
    "behavior", "behaviors", "color", "favor", "honor", "center",
    "authorization",
]
IZE_RE = re.compile(r"\b[A-Za-z]+iz(?:e|es|ed|ing|ation|ations)\b")
IZE_OK = {"size", "sizes", "sized", "resize", "resized", "oversized", "seize",
          "prize", "authorize"}  # authorize: Splunk file name


class Repo:
    """Reads files from the working tree or from a git ref, with caching."""

    def __init__(self, root: Path):
        self.root = root
        self._cache: dict[tuple[str | None, str], list[str] | None] = {}

    def lines(self, ref: str | None, name: str) -> list[str] | None:
        key = (ref, name)
        if key not in self._cache:
            self._cache[key] = self._load(ref, name)
        return self._cache[key]

    def _load(self, ref: str | None, name: str) -> list[str] | None:
        if ref is None:
            path = self.root / name
            if not path.is_file():
                return None
            return path.read_text(encoding="utf-8", errors="replace").splitlines()
        try:
            out = subprocess.run(
                ["git", "-C", str(self.root), "show", f"{ref}:{name}"],
                check=True, capture_output=True,
            ).stdout
        except (subprocess.CalledProcessError, FileNotFoundError):
            return None
        return out.decode("utf-8", errors="replace").splitlines()

    def ref_exists(self, ref: str) -> bool:
        r = subprocess.run(
            ["git", "-C", str(self.root), "rev-parse", "--verify", "--quiet",
             f"{ref}^{{commit}}"],
            capture_output=True,
        )
        return r.returncode == 0


def needle_for(cell: str) -> str | None:
    """Setting name from a table's first cell, or None if not backticked."""
    m = re.match(r"\s*`([^`]+)`", cell)
    if not m:
        return None
    token = m.group(1).strip()
    if token.startswith("["):
        return token  # stanza header, match literally
    return re.split(r"\s*=", token, maxsplit=1)[0].strip()


def owning_line(lines: list[str], idx: int) -> str:
    """Nearest line at or above idx that starts a setting or stanza."""
    for i in range(idx, -1, -1):
        text = lines[i]
        if text.strip() and not text[0].isspace() and not text.startswith(("*", "#")):
            return text
    return ""


def owns(owner: str, needle: str) -> bool:
    """True if the block header line `owner` defines `needle`.

    A mere mention of the setting elsewhere in the block does not count.
    """
    o = owner.strip()
    if needle.startswith("["):
        return o.startswith(needle)
    if o == f"[{needle}]":
        return True
    key = re.split(r"\s*=", o, maxsplit=1)[0].strip()
    return key == needle


def split_row(line: str) -> list[str]:
    # Split on pipes that are not escaped and not inside code spans.
    cells, buf, in_code, i = [], "", False, 0
    while i < len(line):
        ch = line[i]
        if ch == "`":
            in_code = not in_code
        if ch == "\\" and i + 1 < len(line) and line[i + 1] == "|":
            buf += "|"
            i += 2
            continue
        if ch == "|" and not in_code:
            cells.append(buf)
            buf = ""
        else:
            buf += ch
        i += 1
    cells.append(buf)
    return [c.strip() for c in cells[1:-1]]


def check_style(lineno: int, line: str, errors: list[str]) -> None:
    prose = CODE_RE.sub("CODE", line)
    if "—" in prose:
        errors.append(f"note:{lineno}: em dash")
    if "–" in prose:
        errors.append(f"note:{lineno}: en dash")
    for seg in re.split(r"[.;:!?|()]", prose):
        m = re.search(r",\s+(?:and|or)\s", seg)
        if m and "," in seg[: m.start()]:
            errors.append(f"note:{lineno}: possible Oxford comma: {seg.strip()!r}")
    low = prose.lower()
    for word in AMERICAN:
        if re.search(rf"\b{word}\b", low):
            errors.append(f"note:{lineno}: American spelling {word!r}")
    for m in IZE_RE.finditer(prose):
        if m.group(0).lower() not in IZE_OK:
            errors.append(f"note:{lineno}: American -ize spelling {m.group(0)!r}")


def check(note_text: str, repo: Repo, strict: bool = False):
    errors: list[str] = []
    warnings: list[str] = []
    count = 0
    in_fence = False
    for n, line in enumerate(note_text.splitlines(), start=1):
        if line.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        check_style(n, line, errors)

        row_needle, last_cell = None, None
        if line.lstrip().startswith("|") and not re.match(r"^\|[-| ]+\|$", line):
            cells = split_row(line)
            if len(cells) >= 2:
                row_needle = needle_for(cells[0])
                last_cell = cells[-1]

        for m in CITE_RE.finditer(line):
            count += 1
            name, ref, ln = m.group("file"), m.group("ref"), int(m.group("line"))
            where = f"{name}@{ref}" if ref else name
            lines = repo.lines(ref, name)
            if lines is None:
                if ref and not repo.ref_exists(ref) and not strict:
                    warnings.append(f"note:{n}: ref {ref!r} not available, skipped {where}:{ln}")
                    continue
                errors.append(f"note:{n}: cited file not found: {where}")
                continue
            if not 1 <= ln <= len(lines):
                errors.append(f"note:{n}: {where}:{ln} out of range (1..{len(lines)})")
                continue
            if row_needle and last_cell is not None and m.group(0) in last_cell:
                cited = lines[ln - 1]
                owner = owning_line(lines, ln - 1)
                if not owns(owner, row_needle):
                    errors.append(
                        f"note:{n}: {where}:{ln} does not belong to {row_needle!r} "
                        f"(line reads {cited.strip()[:60]!r}, block {owner.strip()[:60]!r})"
                    )
    for pat in REQUIRED_SECTIONS:
        if not re.search(pat, note_text, re.M):
            errors.append(f"note: missing section matching {pat!r}")
    if count == 0:
        errors.append("note: no citations found")
    return errors, warnings, count


def main(argv: list[str]) -> int:
    strict = "--strict" in argv
    args = [a for a in argv if a != "--strict"]
    if not args:
        print(__doc__)
        return 2
    note = Path(args[0])
    root = Path(args[1]) if len(args) > 1 else Path(__file__).resolve().parents[2]
    errors, warnings, count = check(note.read_text(encoding="utf-8"), Repo(root), strict)
    for w in warnings:
        print("WARN ", w)
    for e in errors:
        print("ERROR", e)
    print(f"{count} citations checked, {len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
