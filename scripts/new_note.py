#!/usr/bin/env python3
"""Create a new Statistics Note page.

    python scripts/new_note.py "Why confidence intervals matter" --authors collins riley \\
        --topics "Uncertainty and inference" --date 2027-01-15

Authors may be aliases (collins, riley, altman, bland) or full names.
Topics are free text; reuse an existing topic name to keep the catalogue tidy.
The note number is the highest existing number plus one.
"""
import argparse, datetime as dt, json, re, unicodedata
from pathlib import Path

NOTES = Path(__file__).resolve().parent.parent / "notes"
ALIASES = {"collins": "Gary S Collins", "riley": "Richard D Riley",
           "altman": "Douglas G Altman", "bland": "J Martin Bland"}


def slugify(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:60].rstrip("-")


def next_number():
    nums = [int(m.group(1)) for p in NOTES.glob("*.qmd") if (m := re.match(r"(\d+)-", p.name))]
    return max(nums, default=0) + 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("title")
    ap.add_argument("--authors", nargs="+", default=["collins", "riley"])
    ap.add_argument("--topics", nargs="+", default=["Uncertainty and inference"])
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--description", default="")
    a = ap.parse_args()
    n = next_number()
    path = NOTES / f"{n:03d}-{slugify(a.title)}.qmd"
    if path.exists():
        raise SystemExit(f"{path} already exists")
    authors = [ALIASES.get(x.lower(), x) for x in a.authors]
    fm = ["---", f"title: {json.dumps(a.title)}", f"number: {n}", "author:",
          *[f"  - name: {json.dumps(x)}" for x in authors],
          f"date: {a.date}", f"description: {json.dumps(a.description)}",
          f"categories: [{', '.join(json.dumps(t) for t in a.topics)}]",
          "new-series: true",
          "# doi: \"10.1136/...\"   # add when published at the BMJ",
          "# reference: \"Collins GS, Riley RD. Title. BMJ 2027;xxx:xxx. doi:...\"",
          "---", "", "Write the note here in Markdown.", ""]
    path.write_text("\n".join(fm), encoding="utf-8")
    print(f"Created {path.relative_to(path.parent.parent)}")
    print("Now edit it, then run: quarto preview")


if __name__ == "__main__":
    main()
