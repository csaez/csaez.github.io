#!/usr/bin/env python3
"""Build cesarsaez.com: content/ + templates/ + static/ -> dist/.

Pages:
  /              home (templates/home.html)
  /resume/       printable resume, the source for the PDF (templates/resume.html)
  /notes/        notes index, plus /notes/<slug>/ and /notes/feed.xml
  /llms.txt      plain Markdown resume and notes list for LLM crawlers
  /sitemap.xml

Run with --drafts to include notes whose status is "draft".
"""

import re
import shutil
import sys
import tomllib
from collections.abc import Callable
from datetime import date
from pathlib import Path
from typing import NamedTuple
from xml.sax.saxutils import escape

import markdown
from jinja2 import Environment, FileSystemLoader, select_autoescape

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
    return (CONTENT / "resume" / f"{name}.md").read_text(encoding="utf-8")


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


def role_lead(body_html: str) -> str:
    """The bold lead of a role's first bullet, as a sentence."""
    lead = re.search(r"<li><strong>(.*?)</strong>", body_html, re.S)
    text = lead.group(1).strip().rstrip(";:,") if lead else ""
    return text if not text or text.endswith(".") else text + "."


def build_timeline() -> list[tuple[str, list[dict]]]:
    """Roles grouped by company, each with a one-line summary.

    Summaries come from content/site/timeline.md: ``##`` job title, an
    optional ``###`` company when the title alone is ambiguous, then one line.
    A role without one falls back to its first bullet's lead, so a new job
    shows up without touching site copy.
    """
    roles = parse_entries(read("experience"))
    summaries = {
        (e.title, e.details[0] if e.details else None): unwrap(e.body)
        for e in parse_entries(read_site("timeline"))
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
                    "current": dates.endswith("Present"),
                    "summary": summary or role_lead(e.body),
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
  <author><name>{escape(site["name"])}</name></author>{entries}
</feed>
"""


# Other outputs -------------------------------------------------------------


def build_llms(site: dict, names: list[str], notes: list[Note]) -> str:
    """Plain Markdown version of the resume for LLM crawlers (llms.txt)."""
    out = [f"# {site['name']}", "", f"> {site['headline']}", ""]
    out += [read("intro").strip(), ""]
    contact = [c for c in site["contact"] if isinstance(c, str)]
    out += [f"- Website: {site['url']}", "- Contact: " + ", ".join(contact)]
    out += [
        f"- {k['label']}: {k['url']}" for k in site["links"] if not k.get("print_only")
    ]
    out += [f"- Resume: {site['url']}/resume/", ""]
    for name in names:
        text = read(name)
        if name in LIST_SECTIONS:
            out += [f"## {LIST_SECTIONS[name]}", "", text.strip(), ""]
        else:
            out += [f"## {ENTRY_SECTIONS[name]}", ""]
            for e in parse_entries(text, render=str):
                out += [f"### {e.title}"]
                if e.details:
                    out += ["", "**" + " | ".join(e.details) + "**"]
                out += ["", e.body, ""]
    if notes:
        out += ["## Notes", ""]
        out += [
            f"- [{n.title}]({site['url']}/notes/{n.slug}/) ({n.date.isoformat()}): {n.summary}"
            for n in notes
        ]
    return "\n".join(out).rstrip() + "\n"


def build_sitemap(site: dict, paths: list[str]) -> str:
    urls = "".join(f"\n  <url><loc>{site['url']}{p}</loc></url>" for p in paths)
    return f"""<?xml version="1.0" encoding="utf-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}
</urlset>
"""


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
    write("llms.txt", build_llms(site, resume_sections, notes))
    write("sitemap.xml", build_sitemap(site, paths))
    print(f"built {OUT} ({len(notes)} notes{', drafts included' if drafts else ''})")


if __name__ == "__main__":
    main()
