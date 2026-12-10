#!/usr/bin/env python3
"""Check that each file in en/ has the same block structure as its cs/ source."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def shape(path):
    """Return one entry per block: heading level, list size, or paragraph."""
    result = []
    for block in re.split(r"\n\s*\n", path.read_text(encoding="utf-8").strip()):
        if re.match(r"\[\^[^\]]+\]:", block):
            continue  # translator's footnotes have no counterpart
        if block.startswith("#"):
            result.append("heading " + block.split()[0])
        elif block.startswith("- "):
            result.append(f"list of {len(re.findall(r'^- ', block, re.M))}")
        else:
            result.append("paragraph")
    return result


def main():
    sources = {p.name: p for p in (ROOT / "cs").glob("*.md")}
    translations = sorted((ROOT / "en").glob("*.md"))
    failed = False
    for en in translations:
        if en.name not in sources:
            print(f"en/{en.name}: no matching file in cs/")
            failed = True
            continue
        a, b = shape(sources[en.name]), shape(en)
        if a != b:
            failed = True
            at = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
            print(f"en/{en.name}: structure differs at block {at + 1} (cs has {len(a)} blocks, en has {len(b)})")
    print(f"checked {len(translations)} of {len(sources)} files")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
