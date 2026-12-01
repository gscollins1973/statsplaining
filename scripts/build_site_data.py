#!/usr/bin/env python3
"""Quarto pre-render step.

Reads the front matter of every page in notes/ and regenerates the small
include files in _generated/ that the home page and author pages embed:

  chart.md          notes-per-year chart (inline SVG) + caption
  topics.md         topic chips with note counts
  new-notes.md      list of new-series notes, or a "coming soon" message
  new-notes-sub.md  same, with links prefixed ../ for pages inside a subfolder

It also prints warnings about missing fields, duplicate numbers and DOIs that
still need checking. It never fails the build.
"""
import datetime as dt
import html
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import quote

try:
    import yaml
except ImportError:  # keep the committed _generated/ files rather than break the build
    print("[statsplaining] PyYAML not installed; skipping _generated/ refresh "
          "(pip install pyyaml)", file=sys.stderr)
    sys.exit(0)

ROOT = Path(__file__).resolve().parent.parent
NOTES = ROOT / "notes"
OUT = ROOT / "_generated"
RELAUNCH_YEAR = 2026  # year the series restarts under Gary Collins and Richard Riley
REQUIRED = ("title", "number", "author", "date", "categories")


def read_front_matter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---\s*(\n|$)", text, re.S)
    return (yaml.safe_load(m.group(1)) or {}) if m else {}


def year_of(value):
    if isinstance(value, (dt.date, dt.datetime)):
        return value.year
    m = re.match(r"(\d{4})", str(value))
    return int(m.group(1)) if m else None


def load_notes():
    notes = []
    for path in sorted(NOTES.glob("*.qmd")):
        if path.name.startswith("_"):
            continue
        fm = read_front_matter(path)
        missing = [k for k in REQUIRED if not fm.get(k)]
        if missing:
            print(f"[statsplaining] WARNING {path.name}: missing {', '.join(missing)}")
        authors = [a.get("name") if isinstance(a, dict) else str(a) for a in fm.get("author") or []]
        cats = fm.get("categories") or []
        if isinstance(cats, str):
            cats = [cats]
        notes.append({
            "file": path.name, "slug": path.stem, "title": str(fm.get("title", path.stem)),
            "number": fm.get("number"), "year": year_of(fm.get("date")), "authors": authors,
            "categories": [str(c) for c in cats], "new": bool(fm.get("new-series")),
            "doi_status": fm.get("doi-status"), "date": fm.get("date"),
        })
    return notes


def validate(notes):
    nums = Counter(n["number"] for n in notes if n["number"] is not None)
    for num, c in nums.items():
        if c > 1:
            print(f"[statsplaining] WARNING note number {num} is used {c} times")
    pending = [n for n in notes if n["doi_status"] == "to-verify"]
    if pending:
        print("[statsplaining] NOTE these DOIs are flagged 'to-verify': "
              + ", ".join(f"#{n['number']}" for n in pending))


def write(name, body):
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text("```{=html}\n" + body.strip() + "\n```\n", encoding="utf-8")


def chart(notes):
    counts = Counter(n["year"] for n in notes if n["year"])
    new_counts = Counter(n["year"] for n in notes if n["year"] and n["new"])
    first = min(archive_years_all) if (archive_years_all := [n['year'] for n in notes if n['year'] and not n['new']]) else RELAUNCH_YEAR
    last = max(max(counts, default=first), RELAUNCH_YEAR, dt.date.today().year)
    archive_years = [n["year"] for n in notes if n["year"] and not n["new"]]
    last_note_year = max(archive_years, default=first)
    ymax = max(counts.values(), default=5)
    step = 5 if ymax <= 20 else 10
    top_val = ((ymax + step - 1) // step) * step

    W, H, L, R, T, B = 640, 290, 30, 8, 40, 30
    pw, ph = W - L - R, H - T - B
    n = last - first + 1
    slot = pw / n
    bw = slot * 0.68
    xc = lambda y: L + (y - first + 0.5) * slot
    yv = lambda v: T + ph * (1 - v / top_val)

    s = [f'<svg class="notes-chart" viewBox="0 0 {W} {H}" role="img" aria-labelledby="chart-t chart-d">']
    arch = Counter(archive_years)
    total = sum(arch.values())
    peak_year = max(arch, key=lambda y: (arch[y], -y)) if arch else first
    gap_a, gap_b = last_note_year + 1, RELAUNCH_YEAR - 1
    desc = (f"Bar chart of Statistics Notes per year. {total} notes between {first} and {last_note_year}, "
            f"peaking at {arch[peak_year]} in {peak_year}.")
    if gap_b >= gap_a:
        desc += f" None were published from {gap_a} to {gap_b}."
    desc += f" A new series begins in {RELAUNCH_YEAR}."
    s.append('<title id="chart-t">Statistics Notes published each year</title>')
    s.append(f'<desc id="chart-d">{html.escape(desc)}</desc>')

    for v in range(0, top_val + 1, step):
        y = yv(v)
        if v:
            s.append(f'<line class="gridline" x1="{L}" x2="{W - R}" y1="{y:.1f}" y2="{y:.1f}"/>')
        s.append(f'<text x="{L - 8}" y="{y + 4:.1f}" text-anchor="end">{v}</text>')
    for yr in range(first, last + 1):
        c = counts.get(yr, 0)
        if c:
            nc = new_counts.get(yr, 0)
            arch_h = ph * (c - nc) / top_val
            new_h = ph * nc / top_val
            x = xc(yr) - bw / 2
            base = T + ph
            if c - nc:
                s.append(f'<rect class="bar" x="{x:.1f}" y="{base - arch_h:.1f}" width="{bw:.1f}" '
                         f'height="{arch_h:.1f}"><title>{yr}: {c - nc} notes</title></rect>')
            if nc:
                s.append(f'<rect class="bar bar-new" x="{x:.1f}" y="{base - arch_h - new_h:.1f}" width="{bw:.1f}" '
                         f'height="{new_h:.1f}"><title>{yr}: {nc} new-series notes</title></rect>')
        if (yr - first) % 4 == 0 or yr == last:
            s.append(f'<text x="{xc(yr):.1f}" y="{H - 8}" text-anchor="middle">{yr}</text>')
    s.append(f'<line class="baseline" x1="{L}" x2="{W - R}" y1="{T + ph}" y2="{T + ph}"/>')

    if gap_b >= gap_a and gap_b - gap_a >= 2:
        x1, x2 = xc(gap_a) - slot / 2 + 2, xc(gap_b) + slot / 2 - 2
        yy = T + ph - 14
        label_x, label_y = x2 - 6, yy - 34
        s.append(f'<line class="gap-line" x1="{x1:.1f}" x2="{x2:.1f}" y1="{yy}" y2="{yy}"/>')
        s.append(f'<text class="gap-label" x="{label_x:.1f}" y="{label_y}" text-anchor="end">'
                 f'No notes, {gap_a} to {gap_b}</text>')
    mx = xc(RELAUNCH_YEAR)
    s.append(f'<line class="marker" x1="{mx:.1f}" x2="{mx:.1f}" y1="{T - 14}" y2="{T + ph}"/>')
    s.append(f'<text class="marker-label" x="{mx - 8:.1f}" y="{T - 8}" text-anchor="end">'
             f'New series, {RELAUNCH_YEAR}</text>')
    s.append("</svg>")

    n_new = sum(1 for n in notes if n["new"])
    n_old = len(notes) - n_new
    cap = f"{n_old} notes were published between {first} and {last_note_year}."
    cap += (f" {n_new} new {'note has' if n_new == 1 else 'notes have'} appeared since the series restarted."
            if n_new else f" The series restarts in {RELAUNCH_YEAR}.")
    write("chart.md",
          '<p class="chart-title">Statistics Notes published each year</p>\n'
          f'<div class="chart-scroll">{"".join(s)}</div>\n<p class="chart-caption">{html.escape(cap)}</p>')


def topics(notes):
    c = Counter(cat for n in notes for cat in n["categories"])
    items = []
    for cat, k in sorted(c.items(), key=lambda kv: (-kv[1], kv[0])):
        href = "notes.html#category=" + quote(cat)
        items.append(f'<li><a class="chip" href="{href}">{html.escape(cat)}<span class="count">{k}</span></a></li>')
    write("topics.md", '<ul class="topic-list">' + "".join(items) + "</ul>")
    return len(c)


def new_notes(notes):
    new = sorted((n for n in notes if n["new"]), key=lambda n: (str(n["date"]), n["number"] or 0), reverse=True)
    for name, prefix in (("new-notes.md", ""), ("new-notes-sub.md", "../")):
        if new:
            lis = "".join(
                f'<li><a href="{prefix}notes/{n["slug"]}.html">{html.escape(n["title"])}</a>, '
                f'{html.escape(", ".join(n["authors"]))} ({n["year"]})</li>' for n in new)
            body = f'<div class="status-box"><p><strong>New notes</strong></p><ul>{lis}</ul></div>'
        else:
            body = ('<div class="status-box"><p>The first new notes will appear here, and in the '
                    'catalogue, as soon as they are published.</p></div>')
        write(name, body)


def main():
    notes = load_notes()
    validate(notes)
    chart(notes)
    n_topics = topics(notes)
    new_notes(notes)
    print(f"[statsplaining] {len(notes)} notes, {n_topics} topics, "
          f"{sum(1 for n in notes if n['new'])} new-series; _generated/ refreshed.")


if __name__ == "__main__":
    main()
