#!/usr/bin/env python3
"""Extract cs/anag.pdf into one Markdown file per chapter in cs/.

Needs `pdftohtml` (Poppler). Page ranges and thresholds are specific to this
edition of the PDF.

This was used to bootstrap cs/*.md. Those files are now the source of truth and
include hand fixes (cover, dedication, colophon) that a re-run would lose, so
the script refuses to overwrite them unless you pass --force.
"""
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PDF = ROOT / "cs" / "anag.pdf"

# (file name, first PDF page, last PDF page). PDF page = printed page + 1.
SECTIONS = [
    ("00a-obalka", 1, 3),
    ("00b-venovani-a-podekovani", 4, 10),
    ("00c-predmluva", 16, 17),
    ("01-svoboda", 20, 25),
    ("02-skolstvi", 26, 31),
    ("03-indoktrinace", 32, 37),
    ("04-poslusnost", 38, 43),
    ("05-adultismus", 44, 49),
    ("06-vedeni", 50, 55),
    ("07-autorita", 56, 61),
    ("08-stat", 62, 67),
    ("09-demokracie", 68, 73),
    ("10-etatismus", 74, 79),
    ("11-zlocin", 80, 85),
    ("12-anarchie", 86, 91),
    ("13-revoluce", 92, 97),
    ("14-politika", 98, 103),
    ("15-osvobozeni", 104, 109),
    ("16-neposlusnost", 110, 115),
    ("17-seberozvoj", 116, 121),
    ("18-sdileni", 122, 127),
    ("19-praxe", 128, 147),
    ("20-participace", 148, 159),
    ("21-budoucnost", 160, 165),
    ("22-laska", 166, 171),
    ("23-doslov", 172, 173),
    ("24-amen", 174, 218),
    ("25-podporovatele", 223, 250),
    ("26-zaver", 252, 253),
]

BODY_LEFT = 83
FULL_LINE_RIGHT = 500   # a justified line reaches this; a last line does not
SHORT_LINE_RIGHT = 470
PARAGRAPH_GAP = 30      # line pitch is ~19.5
HEADING_SIZE = 22


def read_pages():
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "book.xml"
        subprocess.run(["pdftohtml", "-xml", "-i", "-q", str(PDF), str(out)], check=True)
        root = ET.parse(out).getroot()
    sizes = {f.get("id"): int(f.get("size")) for f in root.iter("fontspec")}
    return {int(p.get("number")): page_lines(p, sizes) for p in root.findall("page")}


def runs_of(el, italic=False, bold=False):
    """Yield (text, italic, bold) for an element and its inline children."""
    italic = italic or el.tag == "i"
    bold = bold or el.tag == "b"
    if el.text:
        yield el.text, italic, bold
    for child in el:
        yield from runs_of(child, italic, bold)
        if child.tail:
            yield child.tail, italic, bold


def page_lines(page, sizes):
    """Group the text boxes of a page into visual lines, top to bottom."""
    boxes = []
    for t in page.findall("text"):
        text = "".join(t.itertext())
        top = int(t.get("top"))
        if not text.strip() or (top > 750 and text.strip().isdigit()):
            continue  # blank or page number
        if re.fullmatch(r"[.\s]{20,}", text) or text.strip() == "Vaše poznámky":
            continue  # ruled "your notes" pages
        boxes.append((top, int(t.get("left")), int(t.get("width")), sizes[t.get("font")], list(runs_of(t))))
    lines = []
    for top, left, width, size, runs in sorted(boxes, key=lambda b: (b[0], b[1])):
        if lines and abs(top - lines[-1]["top"]) <= 5:
            line = lines[-1]
        else:
            line = {"top": top, "parts": []}
            lines.append(line)
        line["parts"].append((left, width, size, runs))
    for line in lines:
        parts = sorted(line["parts"], key=lambda p: p[0])
        line["left"] = parts[0][0]
        line["right"] = max(p[0] + p[1] for p in parts)
        line["size"] = max(p[2] for p in parts)
        line["runs"] = [r for p in parts for r in p[3]]
        line["text"] = "".join(r[0] for r in line["runs"]).strip()
    return lines


def join(runs, new_runs, log):
    """Append a continuation line to a block, undoing end-of-line hyphenation."""
    if not runs:
        return list(new_runs)
    runs = list(runs)
    new_runs = list(new_runs)
    while runs and not runs[-1][0].rstrip():
        runs.pop()
    last, italic, bold = runs[-1]
    last = last.rstrip()
    first = new_runs[0][0].lstrip()
    new_runs[0] = (first, new_runs[0][1], new_runs[0][2])
    if last.endswith("-") and len(last) > 1 and not last[-2].isspace():
        if first.startswith("-"):
            # Czech repeats a real hyphen at the start of the next line.
            new_runs[0] = (first[1:], new_runs[0][1], new_runs[0][2])
        elif re.match(r"li\b", first):
            pass  # "uznáme-li"
        else:
            head = re.search(r"\S*$", last[:-1]).group()
            tail = re.match(r"\w*", first).group()
            log.append(f"{head}|{tail}")
            last = last[:-1]
        runs[-1] = (last, italic, bold)
    else:
        runs[-1] = (last + " ", italic, bold)
    return runs + new_runs


def render(runs):
    """Turn styled runs into Markdown inline text."""
    merged = []
    for text, italic, bold in runs:
        text = re.sub(r"[ \s]+", " ", text.replace("­", ""))
        text = re.sub(r"([\\*_`<>\[\]])", r"\\\1", text)
        if not text.strip() and merged:
            merged[-1][0] += text
        elif merged and merged[-1][1:] == [italic, bold]:
            merged[-1][0] += text
        else:
            merged.append([text, italic, bold])
    out = ""
    for text, italic, bold in merged:
        mark = ("**" if bold else "") + ("*" if italic else "")
        core = text.strip()
        if mark and core:
            lead = text[: len(text) - len(text.lstrip())]
            trail = text[len(text.rstrip()):]
            text = f"{lead}{mark}{core}{mark[::-1]}{trail}"
        out += text
    return re.sub(r" {2,}", " ", out).strip()


def blocks_of(pages, first, last, log, warnings):
    """Return [kind, runs] blocks for a page range."""
    blocks = []
    prev = None  # previous line, kept across pages
    for number in range(first, last + 1):
        new_page = True
        for line in pages.get(number, []):
            text = line["text"]
            if line["size"] >= HEADING_SIZE:
                kind = "heading"
            elif text.startswith("•"):
                kind = "item"
            elif re.match(r"–\s", text) and line["left"] > BODY_LEFT + 60:
                kind = "attribution"
            else:
                kind = "para"

            current = blocks[-1][0] if blocks else None
            gap = None if new_page or prev is None else line["top"] - prev["top"]
            wraps = prev is not None and prev["right"] >= FULL_LINE_RIGHT
            if prev is None:
                cont = False
            elif kind == "heading":
                cont = current == "heading" and gap is not None and gap < 40
            elif kind in ("item", "attribution") or current in ("heading", "attribution"):
                cont = False
            elif current == "item":
                cont = line["left"] > BODY_LEFT + 8  # hanging indent
            elif new_page:
                cont = wraps
                if cont and re.search(r"[.!?…“]$", prev["text"]):
                    warnings.append(f"p.{number}: joined across page break: …{prev['text'][-40:]} / {text[:40]}…")
            else:
                # A short line followed directly by another one ends a paragraph.
                cont = gap < PARAGRAPH_GAP and prev["right"] >= SHORT_LINE_RIGHT

            runs = line["runs"]
            if kind == "item" and not cont:
                joined = "".join(r[0] for r in runs)
                strip = len(joined) - len(joined.lstrip("•  "))
                trimmed = []
                for t, i, b in runs:
                    cut = min(strip, len(t))
                    strip -= cut
                    if t[cut:]:
                        trimmed.append((t[cut:], i, b))
                runs = trimmed
            if cont:
                blocks[-1][1] = join(blocks[-1][1], runs, log)
            else:
                blocks.append([kind, list(runs)])
            prev, new_page = line, False
    return blocks


def to_markdown(blocks):
    out = []
    seen_heading = False
    previous = None
    for kind, runs in blocks:
        if kind == "heading":
            # Headings carry their own style in the PDF; drop the markup.
            text = render([(t, False, False) for t, _, _ in runs])
            out.append(("## " if seen_heading else "# ") + text)
            seen_heading = True
        elif kind == "item":
            item = "- " + render(runs)
            if previous == "item":
                out[-1] += "\n" + item
            else:
                out.append(item)
        else:
            text = render(runs)
            text = re.sub(r"^(\d+)([.)]) ", r"\1\\\2 ", text)
            text = re.sub(r"^([#+-]) ", r"\\\1 ", text)
            out.append(text)
        previous = kind
    return "\n\n".join(out) + "\n"


def main():
    force = "--force" in sys.argv
    existing = [n for n, _, _ in SECTIONS if (ROOT / "cs" / f"{n}.md").exists()]
    if existing and not force:
        sys.exit(f"{len(existing)} files already exist in cs/. Pass --force to overwrite them.")
    pages = read_pages()
    log, warnings = [], []
    for name, first, last in SECTIONS:
        md = to_markdown(blocks_of(pages, first, last, log, warnings))
        (ROOT / "cs" / f"{name}.md").write_text(md, encoding="utf-8")
    print(f"wrote {len(SECTIONS)} files; removed {len(log)} line-break hyphens")
    if "--report" in sys.argv:
        print("\n".join(warnings))
        print("\n".join(sorted(set(log))))


if __name__ == "__main__":
    main()
