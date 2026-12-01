#!/usr/bin/env python3
"""One-off importer: turn data/bmj_statistics_notes.csv into one .qmd page per note.

    python scripts/import_legacy_csv.py            # create missing pages only
    python scripts/import_legacy_csv.py --force    # overwrite existing pages

After the first import the .qmd files are the source of truth. Edit them directly
(or add new ones with scripts/new_note.py); you do not need to run this again.
"""
import argparse, csv, json, re, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "data" / "bmj_statistics_notes.csv"
OUT = ROOT / "notes"

# Citation-style name -> full name (used for the byline).
FULL_NAMES = {
    "Bland JM": "J Martin Bland", "Altman DG": "Douglas G Altman",
    "Matthews JNS": "John NS Matthews", "Kerry SM": "Sally M Kerry",
    "Day SJ": "Simon J Day", "Schulz KF": "Kenneth F Schulz",
    "Vickers AJ": "Andrew J Vickers", "Deeks JJ": "Jonathan J Deeks",
    "Royston P": "Patrick Royston", "Mansournia MA": "Mohammad Ali Mansournia",
    "Cole TJ": "Tim J Cole",
}

# How each DOI in the CSV was obtained -> status kept in each note's front matter.
DOI_STATUS = {
    "confirmed (PubMed)": "verified",
    "URL pattern": "pattern",
    "article ID": "article-id",
}  # anything else ("recalled ...") becomes "to-verify"

# Editorial topic assignments (statsplaining's own classification, not the BMJ's).
T = {
    "fnd": "Foundations and description", "hyp": "Hypothesis tests and P values",
    "trn": "Transformations", "cor": "Correlation and regression",
    "mea": "Measurement and agreement", "dx": "Diagnostic tests",
    "rct": "Randomised trials", "clu": "Cluster trials", "sur": "Survival analysis",
    "int": "Interaction and subgroups", "mis": "Missing data",
    "unc": "Uncertainty and inference", "eff": "Effect measures and causal inference",
    "des": "Study design",
}
TOPICS = {
    1: "cor", 2: "cor", 3: "dx", 4: "dx", 5: "dx", 6: "hyp", 7: "cor", 8: "fnd",
    9: "des", 10: "fnd", 11: "cor", 12: "cor", 13: "hyp", 14: "hyp", 15: "fnd",
    16: "trn", 17: "trn", 18: "trn", 19: "trn hyp", 20: "hyp", 21: "mea",
    22: "mea cor", 23: "mea trn", 24: "int", 25: "int", 26: "int", 27: "fnd",
    28: "mea", 29: "des", 30: "clu", 31: "clu", 32: "clu", 33: "clu", 34: "clu",
    35: "des unc", 36: "sur", 37: "unc", 38: "sur", 39: "rct", 40: "fnd", 41: "rct",
    42: "eff", 43: "rct", 44: "rct", 45: "rct", 46: "mea", 47: "int", 48: "sur",
    49: "dx", 50: "rct", 51: "fnd unc", 52: "cor fnd", 53: "mis", 54: "hyp",
    55: "hyp", 56: "cor", 57: "rct hyp", 58: "unc hyp", 59: "unc hyp", 60: "fnd",
    61: "mis rct", 62: "unc", 63: "unc", 64: "unc", 65: "eff", 66: "eff",
    67: "eff trn", 68: "eff",
}


def slugify(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return text[:60].rstrip("-")


def q(s):
    return json.dumps(str(s), ensure_ascii=False)  # JSON strings are valid YAML


def build(row):
    n, year = int(row["no"]), int(row["year"])
    topics = [T[c] for c in TOPICS[n].split()]
    names = [a.strip() for a in row["authors"].split(",")]
    full = [FULL_NAMES.get(a, a) for a in names]
    page, vol, doi = str(row["page"]), int(row["volume"]), row["doi"]
    title = row["title"].strip()
    end = "" if title[-1] in "?!" else "."
    ref = f"{row['authors']}. {title}{end} BMJ {year};{vol}:{page}. doi:{doi}"
    status = DOI_STATUS.get(row["doi_basis"], "to-verify")
    lines = [
        "---",
        f"title: {q(title)}",
        f"number: {n}",
        "author:", *[f"  - name: {q(a)}" for a in full],
        f"date: {year}-01-01",
        f"description: {q(f'BMJ {year};{vol}:{page}')}",
        f"categories: [{', '.join(q(t) for t in topics)}]",
        f"bmj-volume: {vol}",
        f"bmj-page: {q(page)}",
        f"doi: {q(doi)}",
        f"doi-status: {status}",
        f"reference: {q(ref)}",
        "---",
        "",
    ]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    made = skipped = 0
    with open(CSV, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            path = OUT / f"{int(row['no']):03d}-{slugify(row['title'])}.qmd"
            if path.exists() and not args.force:
                skipped += 1
                continue
            path.write_text(build(row), encoding="utf-8")
            made += 1
    print(f"Created {made} note pages, skipped {skipped} that already exist.")


if __name__ == "__main__":
    main()
