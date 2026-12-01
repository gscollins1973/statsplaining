# statsplaining

A Quarto website cataloguing the BMJ Statistics Notes (68 archive notes, 1994 to 2018) and hosting new notes from Gary Collins and Richard Riley.

## Run it

```bash
pip install pyyaml        # used by the pre-render script
quarto preview            # live preview
quarto render             # builds _site/
```

Needs [Quarto](https://quarto.org) 1.4 or later and Python 3.

## Structure

| Path | What it is |
|---|---|
| `index.qmd`, `notes.qmd`, `about.qmd` | Home, catalogue (sortable, filterable table), About |
| `authors/current.qmd`, `authors/previous.qmd` | Collins and Riley; Altman and Bland (plus other contributors) |
| `notes/NNN-slug.qmd` | One page per note. **This folder is the catalogue.** |
| `notes/_template.qmd` | Front-matter template for a new note |
| `assets/` | Theme (`light.scss`, `dark.scss`, `site.scss`), logo, note header template |
| `_generated/` | Chart, topic list and "new notes" blocks. Rebuilt automatically; commit them |
| `scripts/` | Importer, new-note scaffold, DOI checker, pre-render step |
| `data/bmj_statistics_notes.csv` | The original dataset |

## Adding a new note

```bash
python scripts/new_note.py "Title of the note" --authors collins riley \
    --topics "Uncertainty and inference" --date 2027-01-15
```

This creates `notes/069-title-of-the-note.qmd` with the next number. Write the note in the body (Markdown, maths, figures, R or Python chunks all work), then `quarto preview`.

Or copy `notes/_template.qmd` by hand. Required front matter: `title`, `number`, `author`, `date`, `categories`, and `new-series: true`. When the note is published at the BMJ, add `doi` and `reference` and the "Read this note at the BMJ" button and citation appear.

Saving the file is enough: the catalogue, home page "Latest notes", topic counts, search index and the notes-per-year chart (new notes appear in amber) all update on the next render. A new topic appears as soon as one note uses it.

## Editing existing content

* A note's metadata: edit its front matter in `notes/`.
* Author biographies: `authors/current.qmd` and `authors/previous.qmd`.
* Relaunch year shown on the chart: `RELAUNCH_YEAR` in `scripts/build_site_data.py`.
* Colours and type: `assets/light.scss`, `assets/dark.scss`, `assets/site.scss`.

## Check the DOIs

The DOIs in the CSV came from three sources, recorded as `doi-status` in each note: `verified` (1 note), `pattern` or `article-id` (built from BMJ URL or article ID conventions) and `to-verify` (recalled; notes 1 and 53). Run once with internet access:

```bash
python scripts/check_dois.py
```

It compares each DOI's Crossref title with the note title and lists problems. The build also prints which notes are still `to-verify`.

## Publish

* **GitHub Pages:** push to `main`; `.github/workflows/publish.yml` builds and publishes to the `gh-pages` branch (enable Pages from that branch in repo settings).
* **Anywhere else (Netlify, Cloudflare Pages, your own server):** run `quarto render` and upload `_site/`.

Set `site-url` in `_quarto.yml` first.

## Rights

Archive pages carry citation details and a DOI link only; the BMJ articles are not reproduced. Check the BMJ's reuse terms and the authors' agreement before hosting any article text, and decide a licence for new notes written for this site.
