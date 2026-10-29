#!/usr/bin/env python3
"""Generate index.html from template.html and the JSON files in data/.

Edit data/content.json and data/publications.json, then run:  python3 build.py
No third-party packages are required.
"""
import html
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OWNER = "Yue Guan"

FILTERS = [
    ("selected", "Selected"),
    ("all", "All"),
    ("systems", "Systems"),
    ("compilers", "Compilers"),
    ("agents", "Agents"),
    ("compression", "Compression"),
    ("accelerators", "Accelerators"),
]
LINK_LABELS = [("pdf", "PDF"), ("paper", "Paper"), ("arxiv", "arXiv"), ("code", "Code"), ("slides", "Slides"), ("blog", "Blog"),
               ("project", "Project"), ("video", "Video")]


def esc(s):
    return html.escape(s, quote=True)


def load(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


def render_authors(authors):
    parts = []
    for a in authors:
        name = a.rstrip("*")
        star = "*" if a.endswith("*") else ""
        text = esc(name) + star
        parts.append("<strong>" + text + "</strong>" if name == OWNER else text)
    return ", ".join(parts)


def bib_name(a):
    name = a.rstrip("*").strip()
    first, _, last = name.rpartition(" ")
    return f"{last}, {first}" if first else last


def bibtex(p):
    last = p["authors"][0].rstrip("*").split()[-1].lower()
    last = re.sub(r"[^a-z]", "", last)
    word = re.sub(r"[^a-z]", "", p["title"].split(":")[0].split()[0].lower())
    key = f"{last}{p['year']}{word}"
    authors = " and ".join(bib_name(a) for a in p["authors"])
    if p["kind"] == "journal":
        kind, venue_field = "article", f"  journal   = {{{p['venue']}}},\n"
    elif p["kind"] == "conference":
        kind, venue_field = "inproceedings", f"  booktitle = {{{p['venue']} {p['year']}}},\n"
    else:
        kind, venue_field = "misc", f"  note      = {{{p['venue']}}},\n"
    return (f"@{kind}{{{key},\n  title     = {{{p['title']}}},\n  author    = {{{authors}}},\n"
            f"{venue_field}  year      = {{{p['year']}}}\n}}")


def render_pub(p):
    short = p.get("short", p["venue"])
    if p["kind"] == "preprint" and p["venue"] != "arXiv":
        badge = esc(p["venue"])
    else:
        badge = f"{esc(short)} {p['year']}"
    award = f'<span class="award">&#127942; {esc(p["award"])}</span>' if p.get("award") else ""
    tags = " ".join(p["tags"] + (["selected"] if p.get("selected") else []))
    links = []
    for key, label in LINK_LABELS:
        url = p.get("links", {}).get(key)
        if url:
            links.append(f'<a href="{esc(url)}">{label}</a>')
    links.append(f'<details class="bib"><summary>BibTeX</summary><pre>{esc(bibtex(p))}</pre></details>')
    return (
        f'<li class="pub" id="pub-{esc(p["id"])}" data-tags="{esc(tags)}">'
        f'<div class="t">{esc(p["title"])}</div>'
        f'<div class="a">{render_authors(p["authors"])}</div>'
        f'<div class="meta"><span class="venue">{badge}</span>{award}{"".join(links)}</div></li>'
    )


def render_pubs(pubs):
    # One list, newest first. Within a year, preprints come first; otherwise CV order is kept.
    ordered = sorted(pubs, key=lambda p: (-p["year"], p["kind"] != "preprint"))
    items = "".join(render_pub(p) for p in ordered)
    return f'<div class="group"><ol class="pubs">{items}</ol></div>'


def render_dl(items):
    def cell(t):  # a list means one role per line
        return "<br>".join(esc(x) for x in t) if isinstance(t, list) else esc(t)
    rows = "".join(f"<dt>{esc(i['date'])}</dt><dd>{cell(i['text'])}</dd>" for i in items)
    return f'<dl class="list">{rows}</dl>'


def render_talks(items):
    rows = "".join(
        f'<tr><td class="d">{esc(t["date"])}</td><td class="v">{esc(t["venue"])}</td>'
        f'<td class="t">{esc(t["title"]) if t.get("title") else "&mdash;"}</td></tr>'
        for t in items)
    return ('<div class="talks-scroll" tabindex="0" role="region" aria-label="Talks, scrollable">'
            '<table class="talks"><thead><tr><th scope="col">Date</th><th scope="col">Event</th>'
            f'<th scope="col">Title</th></tr></thead><tbody>{rows}</tbody></table></div>')


def render_news(c):
    items = c.get("news", []) + c.get("past_news", [])
    return ('<div class="news-scroll" tabindex="0" role="region" aria-label="News, scrollable">'
            + render_dl(items) + "</div>")


def render_themes(themes, by_id):
    out = []
    for t in themes:
        rel = ", ".join(f'<a href="#pub-{pid}">{esc(by_id[pid]["title"].split(":")[0])}</a>'
                        for pid in t["papers"] if pid in by_id)
        out.append(f'<div class="theme"><h3>{esc(t["title"])}</h3><p>{esc(t["text"])}</p>'
                   f'<p class="related">{rel}</p></div>')
    return "\n".join(out)


def main():
    c = load("content.json")
    pubs = load("publications.json")
    by_id = {p["id"]: p for p in pubs}
    ids = [p["id"] for p in pubs]
    assert len(ids) == len(set(ids)), "duplicate publication ids"
    for t in c["themes"]:
        for pid in t["papers"]:
            assert pid in by_id, f"theme references unknown paper id: {pid}"

    links = [f'<a href="mailto:{esc(c["email"])}">Email</a>', f'<a href="{esc(c["github"])}">GitHub</a>']
    if c.get("scholar"):
        links.append(f'<a href="{esc(c["scholar"])}">Google Scholar</a>')
    for key, label in (("dblp", "DBLP"), ("orcid", "ORCID")):
        if c.get(key):
            links.append(f'<a href="{esc(c[key])}">{label}</a>')
    if c.get("cv"):
        links.append(f'<a href="{esc(c["cv"])}">CV (PDF)</a>')

    photo = ""
    if (ROOT / c["photo"]).exists():
        photo = f'<img class="photo" src="{esc(c["photo"])}" alt="Portrait of {esc(c["name"])}" width="128" height="128">'

    desc = (f'{c["name"]} ({c["nickname"]}), postdoctoral researcher at UC San Diego. Compilers and systems '
            "for efficient deep learning and agentic program optimization.")
    jsonld = json.dumps({
        "@context": "https://schema.org", "@type": "Person", "name": c["name"],
        "alternateName": c["nickname"], "jobTitle": "Postdoctoral Researcher",
        "affiliation": {"@type": "CollegeOrUniversity", "name": "University of California San Diego"},
        "url": c["site_url"], "sameAs": [c["github"]] + [c[k] for k in ("scholar", "dblp", "orcid") if c.get(k)],
    })

    filters = "".join(
        f'<button type="button" data-filter="{k}" aria-pressed="{"true" if k == "selected" else "false"}">{v}</button>'
        for k, v in FILTERS)

    repl = {
        "NAME": esc(c["name"]),
        "NICK": f' <span class="nick">({esc(c["nickname"])})</span>' if c.get("nickname") else "",
        "DESC": esc(desc), "URL": esc(c["site_url"]), "JSONLD": jsonld,
        "PHOTO": photo, "POSITION": esc(c["position"]), "HEADER_LINKS": " ".join(links),
        "ABOUT": "\n".join(f"<p>{p}</p>" for p in c["about"]),
        "THEMES": render_themes(c["themes"], by_id),
        "FILTERS": filters, "PUBS": render_pubs(pubs),
        "NEWS": render_news(c), "PERSONAL": f'<p>{c["personal"]}</p>' if c.get("personal") else "",
        "TALKS": render_talks(c["talks"]), "SERVICE": render_dl(c["service"]),
        "TEACHING": render_dl(c["teaching"]), "AWARDS": render_dl(c["awards"]),
        "EXPERIENCE": render_dl(c["experience"]), "EDUCATION": render_dl(c["education"]),
        "YEAR": str(date.today().year),
    }
    page = (ROOT / "template.html").read_text(encoding="utf-8")
    for k, v in repl.items():
        page = page.replace("{{" + k + "}}", v)
    leftover = re.findall(r"\{\{[A-Z_]+\}\}", page)
    assert not leftover, f"unfilled placeholders: {leftover}"
    (ROOT / "index.html").write_text(page, encoding="utf-8")
    print(f"Wrote index.html ({len(pubs)} publications)")


if __name__ == "__main__":
    main()
