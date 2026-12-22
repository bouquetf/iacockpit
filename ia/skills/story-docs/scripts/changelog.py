"""Maintain one pending functional changelog entry per story."""

import argparse
import re
from pathlib import Path


def update(text: str, story: str, summary: str) -> str:
    if not re.fullmatch(r"[0-9]{3}", story) or not summary.strip() or len(summary.splitlines()) != 1:
        raise ValueError("Expected a three-digit story ID and a single nonempty line.")
    newline = "\r\n" if "\r\n" in text else "\n"
    lines = text.splitlines(keepends=True)
    if not lines:
        lines = ["# Nouveautés" + newline, newline, "## À paraître" + newline, newline]
    headers = [i for i, line in enumerate(lines) if line.strip() == "## À paraître"]
    if len(headers) != 1:
        raise ValueError("Expected exactly one pending section (## À paraître).")
    start = headers[0] + 1
    end = next((i for i in range(start, len(lines)) if lines[i].startswith("## ")), len(lines))
    link = f"[Story {story}](docs/functional/{story}.md)"
    entry = f"- {link} — {summary.strip()}{newline}"
    matches = [i for i, line in enumerate(lines) if f"[Story {story}]" in line]
    if matches:
        index = matches[0]
        if len(matches) != 1 or not start <= index < end or not lines[index].startswith(f"- {link} — "):
            raise ValueError("Duplicate, released or nonstandard entry. Review it before editing.")
        lines[index] = entry
    else:
        if not lines[start - 1].endswith("\n"):
            lines[start - 1] += newline
        if start == end or lines[start].strip():
            lines.insert(start, newline)
        lines.insert(start + 1, entry)
        if start + 2 < len(lines) and lines[start + 2].startswith("## "):
            lines.insert(start + 2, newline)
    return "".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("story")
    parser.add_argument("summary")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = Path("CHANGELOG.md")
    try:
        original = path.read_bytes().decode("utf-8") if path.exists() else ""
        result = update(original, args.story, args.summary)
        guide = Path("docs/functional") / f"{args.story}.md"
        if "../../CHANGELOG.md" not in guide.read_text(encoding="utf-8"):
            parser.error("The guide must link back to ../../CHANGELOG.md.")
        if result != original:
            if args.check:
                parser.error("Missing or outdated pending entry.")
            path.write_bytes(result.encode("utf-8"))
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
