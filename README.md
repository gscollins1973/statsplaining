# statsplaining

A Quarto website that catalogues the BMJ Statistics Notes. It needs **only Quarto** (version 1.5 or later). There is no Python, R, Node or JavaScript build step, and fonts are self-hosted.

```bash
quarto preview     # live preview while you edit
quarto render      # builds the site into _site/
```

## What is where

| Path | Purpose |
|---|---|
| `index.qmd` | Home page: headline, animated forest plot, new-series statement, topics, latest notes |
| `notes.qmd` | The catalogue: search, sort, topic filter |
| `notes/note-001.qmd` … | One page per note. 68 original notes are included |
| `current-authors.qmd`, `original-authors.qmd` | Author pages |
| `_templates/note.qmd` | Template for a new note (not rendered) |
| `new-note.sh` | Creates the next numbered note |
| `theme-light.scss`, `theme-dark.scss` | Colour tokens. Dark mode toggle is automatic |
| `assets/css/site.css`, `assets/css/fonts.css` | Layout and type. See `TYPOGRAPHY.md` |
| `assets/js/forest.js` | The forest plot (simulated data, pooled result computed in the script) |
| `_partials/title-block.html` | Layout of the top of each note page |

## Adding a new note

```bash
./new-note.sh "Title of the note" "Collins GS, Riley RD" "Missing data, Study design"
```

This creates the next `notes/note-0NN.qmd` with the right number and year. Write the note below the front matter in Markdown (LaTeX maths works with `$...$`). It appears in the catalogue, in the "Latest" list on the home page and in site search automatically. Without the script, copy `_templates/note.qmd` into `notes/`.

Front matter fields:

| Field | Meaning |
|---|---|
| `title`, `by`, `year` | Shown in the catalogue and on the note page |
| `no` | Series number. Must be unique; the script picks the next one |
| `categories` | Topics. Use existing names so filters stay tidy |
| `volume`, `page`, `doi` | Optional. When set, the page shows the BMJ citation and a "Read this note in The BMJ" button |
| `description` | Optional one- or two-sentence summary shown under the title |
| `series` | `original` or `restarted` (kept for future filtering) |

If you add a new topic, also add it to the "Browse by topic" list in `index.qmd` (that list is written by hand so it can be styled).

## Publishing

`.github/workflows/publish.yml` publishes to GitHub Pages on every push to `main`. Create the repository, push, then in Settings > Pages choose the `gh-pages` branch. Any static host works with the contents of `_site/`.

## Things to check before launch

1. **DOIs.** They come from your CSV. Notes 1 and 53 were marked "recalled" there, and their pages show a "not confirmed" message until you remove `doi-verify: true` from their front matter. The 50 marked "URL pattern" and 15 marked "article ID" are worth a spot check.
2. **Topics.** I assigned each note one or more topics from its title. Please have the editors review them in the `categories` field of each note.
3. **Permissions.** The site lists titles, authors and citations and links to the BMJ. Nothing from the notes' text is reproduced. Confirm with the BMJ whether you need a statement about the use of the series name or branding.
4. **NIHR wording and logos.** The front page uses the standard disclaimer for NIHR-supported work and the name "NIHR Birmingham Biomedical Research Centre". Add logos only with the centre's brand guidance.
5. **Forest plot.** It uses simulated data and says so in its caption. Replace the `data` array in `assets/js/forest.js` if you want a real meta-analysis.
6. **Dark mode.** The toggle follows the device setting by default and remembers a manual choice.
7. **Biographies** were checked against university and NIHR pages in December 2026. Original authors have no photographs; add them to `assets/img/` and replace the initials block in `original-authors.qmd`.
