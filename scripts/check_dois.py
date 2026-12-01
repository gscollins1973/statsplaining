#!/usr/bin/env python3
"""Check every note's DOI against Crossref and flag title mismatches or unknown DOIs.

    python scripts/check_dois.py            # needs internet access and PyYAML

Run it once after importing. Notes whose DOI was built from a URL pattern, or
recalled from memory (doi-status: pattern / to-verify), are the ones most likely
to fail. Fix the doi (and reference) in the note's front matter, then set
doi-status: verified.
"""
import difflib, json, re, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
import yaml

NOTES = Path(__file__).resolve().parent.parent / "notes"


def norm(s):
    return re.sub(r"[^a-z0-9 ]", "", s.lower()).strip()


bad = 0
for path in sorted(NOTES.glob("[0-9]*.qmd")):
    fm = yaml.safe_load(re.match(r"^---\n(.*?)\n---", path.read_text(encoding="utf-8"), re.S).group(1))
    doi = fm.get("doi")
    if not doi:
        continue
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi)
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "statsplaining-doi-check"}), timeout=20) as r:
            title = (json.load(r)["message"].get("title") or [""])[0]
        ratio = difflib.SequenceMatcher(None, norm(title), norm(fm["title"])).ratio()
        if ratio < 0.8:
            bad += 1
            print(f"MISMATCH #{fm['number']} {doi}\n   ours:     {fm['title']}\n   crossref: {title}")
    except urllib.error.HTTPError as e:
        bad += 1
        print(f"NOT FOUND (HTTP {e.code}) #{fm['number']} {doi}  {fm['title']}")
    except Exception as e:
        print(f"ERROR #{fm['number']} {doi}: {e}", file=sys.stderr)
    time.sleep(0.2)
print(f"Done. {bad} problem(s).")
