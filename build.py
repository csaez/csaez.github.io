#!/usr/bin/env python3
"""Build cesarsaez.com: content/ + templates/ + static/ -> dist/.

Pages:
  /              home (templates/home.html)
  /resume/       printable resume, the source for the PDF (templates/resume.html)
  /notes/        notes index, plus /notes/<slug>/ and /notes/feed.xml
  /llms.txt      index for LLM agents (llmstxt.org), linking to Markdown copies
                 of each page: /index.md, /resume/index.md, /notes/index.md
                 and /notes/<slug>/index.md
  /sitemap.xml

Every HTML page also gets an og.png beside it: its link preview image (og.py).

Run with --drafts to include notes whose status is "draft".
"""

import re
import shutil
import sys
import tomllib
from collections.abc import Callable
from datetime import date, datetime
from pathlib import Path
from typing import NamedTuple
from xml.sax.saxutils import escape

import markdown
from jinja2 import Environment, FileSystemLoader, select_autoescape

import og

ROOT = Path(__file__).parent
CONTENT = ROOT / "content"
OUT = ROOT / "dist"

# Resume sections rendered as a flat list of entries (## heading each).
ENTRY_SECTIONS = {"experience": "Experience", "education": "Education"}
LIST_SECTIONS = {"impact": "Selected Impact", "skills": "Skills"}


class Entry(NamedTuple):
    title: str
    details: list[str]
    body: str


class Note(NamedTuple):
    slug: str
    title: str
    date: date
    summary: str
    tags: list[str]
    draft: bool
    body: str
    html: str
    words: int
    toc: list[tuple[str, str]]


def md(text: str) -> str:
    return markdown.markdown(text, extensions=["sane_lists", "smarty"])


# Notes with this many words, or sections, get a contents list.
TOC_MIN_WORDS = 1500
TOC_MIN_SECTIONS = 4


def render_note(body: str) -> tuple[str, list[tuple[str, str]]]:
    """Note HTML with linkable ``##`` sections, plus (id, title) per section."""
    converter = markdown.Markdown(
        extensions=["sane_lists", "smarty", "toc"],
        extension_configs={
            "toc": {
                "toc_depth": "2-2",
                "permalink": "#",
                "permalink_class": "anchor",
                "permalink_title": "Link to this section",
            }
        },
    )
    html = converter.convert(body)
    sections = [(s["id"], s["name"]) for s in getattr(converter, "toc_tokens", [])]
    return html, sections


def strip_anchors(html: str) -> str:
    """Drop section permalinks, which point nowhere outside the page (feed)."""
    return re.sub(r'<a class="anchor"[^>]*>#</a>', "", html)


def unwrap(html: str) -> str:
    """Drop the single wrapping paragraph so text can sit inside a heading or quote."""
    html = html.strip()
    if html.count("<p>") == 1 and html.startswith("<p>") and html.endswith("</p>"):
        return html[3:-4]
    return html


def read(name: str) -> str:
    return strip_comments(
        (CONTENT / "resume" / f"{name}.md").read_text(encoding="utf-8")
    )


def strip_comments(text: str) -> str:
    """Drop HTML comments, used for drafting notes to the author."""
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def read_site(name: str) -> str:
    """Site copy, minus HTML comments."""
    return strip_comments((CONTENT / "site" / f"{name}.md").read_text(encoding="utf-8"))


# Resume content ------------------------------------------------------------


def parse_entries(text: str, render: Callable[[str], str] = md) -> list[Entry]:
    """Split a document into entries: ``##`` title, ``###`` details, rest body."""
    entries: list[Entry] = []
    title: str | None = None
    details: list[str] = []
    body: list[str] = []

    def flush() -> None:
        if title is not None:
            entries.append(Entry(title, details, render("\n".join(body).strip())))

    for line in text.splitlines():
        if line.startswith("## "):
            flush()
            title, details, body = line[3:].strip(), [], []
        elif (
            line.startswith("### ") and title is not None and not "".join(body).strip()
        ):
            details.append(line[4:].strip())
        elif title is not None:
            body.append(line)
    flush()
    return entries


def group_by_title(entries: list[Entry]) -> list[tuple[str, list[Entry]]]:
    """Merge consecutive entries sharing a title (several roles at one company)."""
    groups: list[tuple[str, list[Entry]]] = []
    for e in entries:
        if groups and groups[-1][0] == e.title:
            groups[-1][1].append(e)
        else:
            groups.append((e.title, [e]))
    return groups


def list_items(text: str) -> list[str]:
    """Render each top-level bullet as inline HTML."""
    items = []
    for line in text.splitlines():
        if line.startswith("- "):
            items.append(md(line[2:]).removeprefix("<p>").removesuffix("</p>"))
        elif line.startswith("  ") and items:
            items[-1] += " " + line.strip()
    return items


def build_sections(names: list[str]) -> list[dict]:
    sections = []
    for name in names:
        text = read(name)
        if name in LIST_SECTIONS:
            sections.append(
                {
                    "id": name,
                    "kind": "list",
                    "title": LIST_SECTIONS[name],
                    "items": list_items(text),
                }
            )
        elif name in ENTRY_SECTIONS:
            entries = parse_entries(text)
            sections.append(
                {
                    "id": name,
                    "kind": name,
                    "title": ENTRY_SECTIONS[name],
                    "entries": entries,
                    "groups": group_by_title(entries),
                }
            )
        else:
            sys.exit(f"unknown section: {name}")
    return sections


def short_dates(dates: str) -> str:
    """``Jul 2025 - Present`` -> ``2025 - now``: the timeline shows years only."""
    years = re.sub(r"[A-Z][a-z]{2} (\d{4})", r"\1", dates)
    return years.replace("Present", "now")


def is_current(dates: str, today: date | None = None) -> bool:
    """Whether a role is ongoing: ends ``Present`` or in a month not yet over.

    A known end date (e.g. a notice period) still counts as current until
    that month ends.
    """
    end = dates.rsplit(" - ", 1)[-1].strip()
    if end == "Present":
        return True
    if " - " not in dates:
        return False
    try:
        ended = datetime.strptime(end, "%b %Y").date()
    except ValueError:
        return False
    today = today or date.today()
    return (ended.year, ended.month) >= (today.year, today.month)


def role_lead(body: str) -> str:
    """The bold lead of a role's first bullet (Markdown), as a sentence."""
    lead = re.search(r"^- \*\*(.*?)\*\*", body, re.S | re.M)
    text = " ".join(lead.group(1).split()).rstrip(";:,") if lead else ""
    return text if not text or text.endswith(".") else text + "."


def md_inline(text: str) -> str:
    return unwrap(md(text))


def build_timeline(
    render: Callable[[str], str] = md_inline,
) -> list[tuple[str, list[dict]]]:
    """Roles grouped by company, each with a one-line summary.

    Summaries come from content/site/timeline.md: ``##`` job title, an
    optional ``###`` company when the title alone is ambiguous, then one line.
    A role without one falls back to its first bullet's lead, so a new job
    shows up without touching site copy. ``render`` turns a summary's
    Markdown into the output format.
    """
    roles = parse_entries(read("experience"), render=str)
    summaries = {
        (e.title, e.details[0] if e.details else None): e.body
        for e in parse_entries(read_site("timeline"), render=str)
    }
    known = {(e.details[0], org) for e in roles for org in (e.title, None)}
    for key in summaries.keys() - known:
        sys.exit(f"content/site/timeline.md: no role matches {key}")
    groups = []
    for org, entries in group_by_title(roles):
        rows = []
        for e in entries:
            title, dates = e.details[0], e.details[1] if len(e.details) > 1 else ""
            summary = summaries.get((title, org)) or summaries.get((title, None))
            rows.append(
                {
                    "title": re.sub(r"\s*\(.*?\)", "", title),
                    "dates": short_dates(dates),
                    "current": is_current(dates),
                    "summary": render(summary or role_lead(e.body)),
                }
            )
        groups.append((org, rows))
    return groups


# Notes ---------------------------------------------------------------------


def first_sentences(body: str, limit: int = 180) -> str:
    """Plain-text opening of a note, for notes written without a summary."""
    para = next((p for p in body.strip().split("\n\n") if p.strip()), "")
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", para)
    text = " ".join(re.sub(r"[*_`>#]", "", text).split())
    if len(text) <= limit:
        return text
    return text[:limit].rsplit(" ", 1)[0].rstrip(",;:.") + "..."


def parse_note(path: Path) -> Note:
    """Read a note: TOML front matter between ``+++`` lines, then Markdown."""
    text = path.read_text(encoding="utf-8")
    m = re.match(r"\+\+\+\n(.*?)\n\+\+\+\n(.*)", text, re.S)
    if not m:
        sys.exit(f"{path}: missing +++ front matter")
    meta = tomllib.loads(m.group(1))
    for key in ("title", "date"):
        if key not in meta:
            sys.exit(f"{path}: front matter needs {key!r}")
    status = meta.get("status", "published")
    if status not in ("published", "draft"):
        sys.exit(f"{path}: status must be 'published' or 'draft'")
    body = strip_comments(m.group(2))
    html, sections = render_note(body)
    words = len(body.split())
    long_note = words >= TOC_MIN_WORDS or len(sections) >= TOC_MIN_SECTIONS
    return Note(
        slug=path.stem,
        title=meta["title"],
        date=meta["date"],
        summary=meta.get("summary") or first_sentences(body),
        tags=meta.get("tags", []),
        draft=status == "draft",
        body=body.strip(),
        html=html,
        words=words,
        toc=sections if long_note else [],
    )


def load_notes(drafts: bool) -> list[Note]:
    notes = [parse_note(p) for p in sorted((CONTENT / "notes").glob("*.md"))]
    notes = [n for n in notes if drafts or not n.draft]
    return sorted(notes, key=lambda n: n.date, reverse=True)


def related_notes(note: Note, notes: list[Note], limit: int = 2) -> list[Note]:
    """Other notes to read next: shared tags first, then the nearest in date."""
    others = [n for n in notes if n != note]
    return sorted(
        others,
        key=lambda n: (
            -len(set(n.tags) & set(note.tags)),
            abs((n.date - note.date).days),
        ),
    )[:limit]


def build_feed(site: dict, notes: list[Note]) -> str:
    base = site["url"]
    updated = notes[0].date.isoformat() if notes else date.today().isoformat()
    entries = "".join(
        f"""
  <entry>
    <title>{escape(n.title)}</title>
    <link href="{base}/notes/{n.slug}/"/>
    <id>{base}/notes/{n.slug}/</id>
    <updated>{n.date.isoformat()}T00:00:00Z</updated>
    <summary>{escape(n.summary)}</summary>
    <content type="html">{escape(strip_anchors(n.html))}</content>
  </entry>"""
        for n in notes
    )
    return f"""<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <title>{escape(site["name"])} - Notes</title>
  <link href="{base}/notes/"/>
  <link rel="self" href="{base}/notes/feed.xml"/>
  <id>{base}/notes/</id>
  <updated>{updated}T00:00:00Z</updated>
  <icon>{site["url"]}/apple-touch-icon.png</icon>
  <author><name>{escape(site["name"])}</name></author>{entries}
</feed>
"""


# Other outputs -------------------------------------------------------------


# Markdown copies of the pages, for LLM agents (llmstxt.org). Site-relative
# paths, resolved against the URL each file is served from.


def join(blocks: list[str]) -> str:
    return "\n\n".join(b.strip() for b in blocks if b.strip()) + "\n"


def bullets(items: list[str]) -> str:
    return "\n".join(f"- {i}" for i in items)


def note_line(n: Note, prefix: str = "") -> str:
    return f"[{n.title}]({prefix}{n.slug}/index.md) ({n.date.isoformat()}): {n.summary}"


def web_links(site: dict) -> list[str]:
    links = [f"[Email](mailto:{site['email']})"]
    links += [
        f"[{k['label']}]({k['url']})" for k in site["links"] if not k.get("print_only")
    ]
    return links


def home_md(site: dict, notes: list[Note]) -> str:
    """The home page as Markdown, in the same order."""
    home = site["home"]
    thesis = next((n for n in notes if n.slug == home.get("thesis_note")), None)
    out = [
        f"# {site['name']}",
        f"> {home['description']}",
        " / ".join(home["kicker"]),
        home.get("byline", ""),
        read_site("thesis"),
    ]
    if thesis:
        start = f"Start here: [{thesis.title}](notes/{thesis.slug}/index.md)"
        out.append(f"{start}. {home.get('thesis_teaser', thesis.summary)}")
    out += ["## Notes", home.get("notes_intro", "")]
    out.append(bullets([note_line(n, "notes/") for n in notes if n != thesis]))
    out += ["## About", read_site("about"), "### Where I've worked"]
    for org, rows in build_timeline(render=str):
        out += [f"#### {org}"]
        out.append(
            bullets([f"{r['dates']}: **{r['title']}.** {r['summary']}" for r in rows])
        )
    out.append("Full resume: [resume/index.md](resume/index.md)")
    recs = parse_entries(read("recommendations"), render=str)
    if recs:
        out.append("## In others' words")
        for q in recs:
            who = ", ".join([q.title, *q.details[:1]])
            rel = f" ({q.details[1]})" if len(q.details) > 1 else ""
            out += ["> " + " ".join(q.body.split()), f"-- {who}{rel}"]
        if home.get("recommendations_url"):
            out.append(
                f"All recommendations on LinkedIn: {home['recommendations_url']}"
            )
    out += ["## Say hello", read_site("contact"), bullets(web_links(site))]
    return join(out)


def resume_md(site: dict, names: list[str]) -> str:
    contact = [c for c in site["contact"] if isinstance(c, str) and c != site["email"]]
    out = [
        f"# {site['name']}",
        f"> {site['headline']}",
        bullets(contact + web_links(site)),
        read("intro"),
    ]
    for name in names:
        text = read(name)
        if name in LIST_SECTIONS:
            out += [f"## {LIST_SECTIONS[name]}", text]
            continue
        out.append(f"## {ENTRY_SECTIONS[name]}")
        for e in parse_entries(text, render=str):
            out.append(f"### {e.title}")
            if e.details:
                out.append("**" + " | ".join(e.details) + "**")
            out.append(e.body)
    return join(out)


def notes_md(site: dict, notes: list[Note]) -> str:
    out = ["# Notes", f"> {site['home']['masthead']}, by {site['name']}."]
    out.append(bullets([note_line(n) for n in notes]))
    return join(out)


def note_md(site: dict, n: Note) -> str:
    byline = f"By {site['name']}, {n.date.isoformat()}."
    if n.tags:
        byline += " Tags: " + ", ".join(n.tags) + "."
    # Links between notes point at the Markdown copies, so agents stay in Markdown.
    body = re.sub(r"\]\((/notes/[\w-]+/)\)", r"](\1index.md)", n.body)
    return join([f"# {n.title}", f"> {n.summary}", byline, body])


def build_llms(site: dict, notes: list[Note]) -> str:
    """The llms.txt index: who this is, then links to the Markdown pages."""
    home = site["home"]
    thesis = next((n for n in notes if n.slug == home.get("thesis_note")), None)
    ordered = ([thesis] if thesis else []) + [n for n in notes if n != thesis]
    out = [
        f"# {site['name']}",
        f"> {home['description']}",
        f"Base URL: {site['url']}/",
        read_site("thesis"),
        "Notes are dated and say what was true when written; the resume is "
        "the current source for roles, dates and figures.",
        "## Notes",
        home.get("notes_intro", ""),
        bullets(
            [
                ("Start here: " if n == thesis else "") + note_line(n, "notes/")
                for n in ordered
            ]
        ),
        "## About",
        bullets(
            [
                "[Home page](index.md): the thesis, about, a timeline of roles, "
                "recommendations and contact",
                f"[Resume](resume/index.md): {site['headline']}",
            ]
        ),
        "## Contact",
        read_site("contact"),
        bullets(web_links(site) + ["[Atom feed of the notes](notes/feed.xml)"]),
    ]
    return join(out)


def build_sitemap(site: dict, paths: list[str]) -> str:
    urls = "".join(f"\n  <url><loc>{site['url']}{p}</loc></url>" for p in paths)
    return f"""<?xml version="1.0" encoding="utf-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}
</urlset>
"""


def write_cards(site: dict, notes: list[Note]) -> None:
    """Link preview images: each page's headline, with a short folio."""
    who = ", ".join(site["home"]["kicker"][:2])
    cards = [
        ("", site["home"]["tagline"], who),
        ("resume/", "Resume", who),
        ("notes/", site["home"]["masthead"], f"{len(notes)} notes"),
    ]
    for n in notes:
        # Same reading time as note.html (Jinja rounds halves up).
        minutes = max(1, int(n.words / 220 + 0.5))
        folio = f"{n.date.strftime('%-d %B %Y')} / {minutes} min read"
        cards.append((f"notes/{n.slug}/", n.title, folio))
    for path, title, folio in cards:
        og.card(OUT / path / "og.png", title, folio, site["name"])


def write(path: str, text: str) -> None:
    target = OUT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def main() -> None:
    drafts = "--drafts" in sys.argv[1:]
    with (ROOT / "config.toml").open("rb") as f:
        site = tomllib.load(f)

    env = Environment(
        loader=FileSystemLoader(ROOT / "templates"),
        autoescape=select_autoescape(["html"]),
    )
    env.filters["unwrap"] = unwrap
    env.filters["md"] = md

    notes = load_notes(drafts)
    resume_sections = site["resume"]["sections"]

    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT)

    write(
        "index.html",
        env.get_template("home.html").render(
            site=site,
            page="home",
            thesis=md(read_site("thesis")),
            about=md(read_site("about")),
            contact=md(read_site("contact")),
            thesis_note=next(
                (n for n in notes if n.slug == site["home"].get("thesis_note")), None
            ),
            timeline=build_timeline(),
            recommendations=parse_entries(read("recommendations")),
            notes=notes,
        ),
    )
    write(
        "resume/index.html",
        env.get_template("resume.html").render(
            site=site, intro=md(read("intro")), sections=build_sections(resume_sections)
        ),
    )
    write(
        "notes/index.html",
        env.get_template("notes.html").render(site=site, page="notes", notes=notes),
    )
    write("notes/feed.xml", build_feed(site, notes))
    note_tpl = env.get_template("note.html")
    for n in notes:
        write(
            f"notes/{n.slug}/index.html",
            note_tpl.render(
                site=site, page="notes", note=n, related=related_notes(n, notes)
            ),
        )
    paths = ["/", "/resume/", "/notes/"]
    paths += [f"/notes/{n.slug}/" for n in notes if not n.draft]
    write("llms.txt", build_llms(site, notes))
    write("index.md", home_md(site, notes))
    write("resume/index.md", resume_md(site, resume_sections))
    write("notes/index.md", notes_md(site, notes))
    for n in notes:
        write(f"notes/{n.slug}/index.md", note_md(site, n))
    write("sitemap.xml", build_sitemap(site, paths))
    write_cards(site, notes)
    print(f"built {OUT} ({len(notes)} notes{', drafts included' if drafts else ''})")


if __name__ == "__main__":
    main()
