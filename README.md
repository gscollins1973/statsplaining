# statsplaining
# Site created and maintained by Gary Collins

A Quarto website (no Python, R or Node needed) cataloguing the BMJ Statistics Notes (being restarted in 2027 by Gary Collins and Richard Riley).

Render: `quarto render` (output in `docs/`). Preview: `quarto preview`.

## Adding a new note
1. Copy `_new-note-template.qmd` to `notes/new/` and rename it, e.g. `note-69-missing-data.qmd`.
2. Fill in the front matter (title, author, date, no, citation, categories) and write the note.
3. Render. It appears in the Notes catalogue automatically and gets its own page.

## Adding a historic entry
Append an item to `notes/notes.yml` (title, author, date, no, citation, path, categories).

## Structure
- `_quarto.yml` site config; `theme-light.scss` / `theme-dark.scss` colour schemes
- `styles.css` shared layout using the CSS variables from the themes
- `_forest.html` the animated forest plot (plain SVG)
