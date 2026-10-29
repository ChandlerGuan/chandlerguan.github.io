# Personal website (static)

Plain HTML/CSS/JS, no frameworks. `index.html` is generated, so edit the data files and rebuild.

## Update content

| To change | Edit |
|---|---|
| Bio, research themes, talks, service, teaching, awards, background, email, links | `data/content.json` |
| Publications (add a paper, add PDF/code/slides links, mark as selected) | `data/publications.json` |
| Look and feel | `assets/style.css` |
| Page structure | `template.html` |

Then rebuild:

```
python3 build.py
```

Open `index.html` in a browser to preview. Add a headshot at `assets/photo.jpg` (square, about 400x400) and it appears automatically.

### Publication entry

```json
{
  "id": "short-unique-id",
  "title": "Paper title",
  "authors": ["Yue Guan*", "Co Author*", "Another Author"],
  "venue": "OSDI", "year": 2026, "kind": "conference",
  "tags": ["systems", "compilers"],
  "selected": true,
  "links": {"pdf": "https://...", "code": "https://github.com/...", "slides": "files/slides.pdf"}
}
```

`kind` is `conference`, `journal`, or `preprint`. Tags: `systems`, `compilers`, `agents`, `compression`. A trailing `*` on a name marks equal contribution. BibTeX is generated automatically.

## Publish (GitHub Pages)

The repository must be named `<username>.github.io`. Push these files to its `main` branch, then in GitHub: Settings, Pages, Deploy from a branch, `main` and `/ (root)`. The `.nojekyll` file stops GitHub from re-processing the site.

## Notes

- To add a CV link later, put the PDF in `files/` and set `"cv"` in `data/content.json` (for example `"files/Yue_Guan_CV.pdf"`). It is empty now, so no CV link is shown.
- Do not add private documents to this folder; everything here is public once pushed.
